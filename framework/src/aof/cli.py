import argparse
import hashlib
import json
import shlex
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from . import agent, archive, attribution, checkpoint_archive, optchain, optchain_verify, patching, roundtrip, smoke, triton_archive
from .checkpoints import CheckpointStore, Transaction

COMPILE_TIMEOUT_S = 600
RUN_TIMEOUT_S = 1800
CAPTURE_POINT = (
    "complete compilation input of the captured bishengir-compile invocation "
    "(kernel.ttadapter.mlir, the triton-to-linalg output consumed by the Ascend backend)"
)
BEHAVIOR_CONTRACT = (
    "the fixture that launches this kernel compares its outputs against a reference "
    "implementation and exits nonzero on any mismatch"
)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="aof",
        description="Round-trip a Triton kernel through the captured Ascend compiler command.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p):
        p.add_argument("user_file", type=Path)
        p.add_argument("--kernel", help="name of the triton kernel (prompted if omitted)")
        p.add_argument("--work-dir", type=Path, default=None)
        p.add_argument("--force", action="store_true")
        p.add_argument("--fixture-env", metavar="NAME=VALUE", action="append", default=[],
                       help="record a fixture parameter and use it on every run (repeatable)")
        p.add_argument("--stages", default="ttadapter", metavar="STAGES",
                       help="comma-separated editing-stage pipeline, in order: "
                            "ttadapter, hivm (default: ttadapter)")

    common(sub.add_parser("roundtrip", help="prepare + evaluate without agent editing"))
    p_prepare = sub.add_parser("prepare", help="baseline run + capture only")
    common(p_prepare)

    p_edit = sub.add_parser("edit", help="run the editing-agent session on a prepared work dir")
    p_edit.add_argument("work_dir", type=Path)
    p_edit.add_argument("--opencode-config", type=Path, default=Path.home() / ".config/opencode/opencode.json")
    p_edit.add_argument("--provider", default="csi-provider")
    p_edit.add_argument("--model", default="GLM-5.3-Flash")
    p_edit.add_argument("--max-turns", type=int, default=12)
    p_edit.add_argument("--per-call-timeout-s", type=int, default=300)
    p_edit.add_argument("--session-budget-s", type=int, default=1800)
    p_edit.add_argument("--max-output-tokens", type=int, default=8192)
    p_edit.add_argument("--smoke-compiler", type=Path, default=None,
                        help="bishengir-compile/hivmc on this host; enables compile feedback rounds")
    p_edit.add_argument("--smoke-libdevice", type=Path, default=None,
                        help="libdevice .bc used by the smoke compile (path substituted into --append-bisheng-options)")
    p_edit.add_argument("--smoke-host", default=None,
                        help="run the smoke compile on this ssh host with the verbatim captured command")

    p_eval = sub.add_parser("evaluate", help="compile chosen candidate, inject, run and validate")
    p_eval.add_argument("work_dir", type=Path)
    p_eval.add_argument("--candidate-from-agent", action="store_true")
    p_eval.add_argument("--candidate-from-optchain", action="store_true",
                        help="evaluate the optchain lineage's final snapshot: compile it with the "
                             "recorded hivmc command, inject, run and validate (device runs follow "
                             "the verbatim-only policy unless this is an authorized candidate)")
    p_eval.add_argument("--no-run", action="store_true",
                        help="compile-only: record the candidate binary but never launch the "
                             "fixture (device runs are restricted to verbatim binaries)")
    p_eval.add_argument("--bench-n", type=int, default=None,
                        help="after a PASS validation, also benchmark stock vs candidate at this "
                             "element count (a large-N regime; the recorded-size bench always runs)")
    p_eval.add_argument("--force", action="store_true")

    p_pack = sub.add_parser("pack", help="export the latest checkpoint as a portable .aof ZIP")
    p_pack.add_argument("work_dir", type=Path)
    p_pack.add_argument("archive", type=Path)
    p_pack.add_argument("--fixture-root", type=Path, help="include this fixture tree and its local dependencies")
    p_unpack = sub.add_parser("unpack", help="restore an .aof experiment into a new or empty directory")
    p_unpack.add_argument("archive", type=Path)
    p_unpack.add_argument("work_dir", type=Path)
    p_unpack.add_argument("--checkpoint", type=int, default=None,
                          help="materialize this checkpoint instead of the latest")
    p_unpack.add_argument("--all", action="store_true",
                          help="materialize every checkpoint into checkpoints/<id>-<label>/")

    p_inspect = sub.add_parser("inspect", help="show checkpoint history and changes against a parent")
    p_inspect.add_argument("work_dir", type=Path)
    p_inspect.add_argument("--checkpoint", type=int, help="inspect a specific checkpoint (default: latest)")

    p_stage = sub.add_parser("stage", help="show or advance the editing-stage pipeline")
    p_stage.add_argument("work_dir", type=Path)
    p_stage.add_argument("--finish", action="store_true",
                         help="finish the active stage and advance to the next declared stage")

    p_accept = sub.add_parser("accept", help="promote the agent candidate to the working base for the next round")
    p_accept.add_argument("work_dir", type=Path)

    p_fork = sub.add_parser("fork", help="branch a work dir or archive at a checkpoint into a new .aof")
    p_fork.add_argument("source", type=Path, help="work directory or .aof archive")
    p_fork.add_argument("dest", type=Path, help="the trimmed .aof archive to create")
    p_fork.add_argument("--checkpoint", type=int, default=None, help="checkpoint id to fork at")
    p_fork.add_argument("--at", default=None, help="fork at the last checkpoint with this label")
    p_fork.add_argument("--fixture-root", type=Path,
                        help="fixture tree for packing a work-dir source (not needed for restored dirs)")

    p_oc_cap = sub.add_parser("optchain-capture",
                              help="capture the per-pass bishengir-opt chain as checkpoints")
    p_oc_cap.add_argument("work_dir", type=Path)
    p_oc_cap.add_argument("--opt-binary", default=None,
                          help="bishengir-opt binary to replay with (default: next to "
                               "the captured compiler)")
    p_oc_cap.add_argument("--target", default=None,
                          help="pass --target=VALUE to every bishengir-opt invocation "
                               "so IR-level verifiers see the driver's target")

    p_oc_status = sub.add_parser("optchain-status",
                                 help="show the captured pass chain, scores and statuses")
    p_oc_status.add_argument("work_dir", type=Path)

    p_oc_val = sub.add_parser("optchain-validate",
                              help="validate checkpoints by finishing the compilation "
                                   "(replay the remaining passes, compile the hivmc-entry "
                                   "snapshot with hivmc, compare against the stock npubin)")
    p_oc_val.add_argument("work_dir", type=Path)
    p_oc_val.add_argument("--step", type=int, default=None,
                          help="validate this step only (default: step 0, the full chain)")
    p_oc_val.add_argument("--all", action="store_true",
                          help="validate every step (one continuation each; slow)")

    p_oc_edit = sub.add_parser("optchain-edit",
                               help="install an agent-edited IR as a chain step's state, "
                                    "validate it by finishing the compilation, and roll it "
                                    "back to the genuine state when the finish fails")
    p_oc_edit.add_argument("work_dir", type=Path)
    p_oc_edit.add_argument("--step", type=int, required=True)
    p_oc_edit.add_argument("--file", type=Path, required=True)

    p_oc_reset = sub.add_parser("optchain-reset",
                                 help="clear the sequential-lineage state (lineage, ledger, "
                                      "final verdict) so a new sequence starts from step 0; "
                                      "deletions are tombstones, history stays inspectable")
    p_oc_reset.add_argument("work_dir", type=Path)

    p_oc_seq = sub.add_parser("optchain-sequence",
                              help="run the agent sequentially over pass boundaries: advance the "
                                   "verified lineage to each boundary, collect an agent edit, "
                                   "accept it only when it finishes the whole compilation "
                                   "(feedback rounds on failure), then store the final snapshot")
    p_oc_seq.add_argument("work_dir", type=Path)
    p_oc_seq.add_argument("--boundaries", required=True, metavar="STEPS",
                          help="comma-separated chain step indices to edit at, in order")
    p_oc_seq.add_argument("--avoid", default=None,
                          help="hard constraint text passed to every agent session "
                               "(e.g. forbid a transformation class known to regress)")
    p_oc_seq.add_argument("--bench-regimes", default="",
                          help="comma-separated element counts to bench every candidate "
                               "against stock on the toolchain host (requires --host); "
                               "a candidate regressing any regime beyond --regress-tol "
                               "is rejected with the measured ratios fed back to the agent")
    p_oc_seq.add_argument("--bench-rounds", type=int, default=3,
                          help="interleaved stock/candidate bench rounds per regime")
    p_oc_seq.add_argument("--regress-tol", type=float, default=0.02,
                          help="allowed stock-relative slowdown per protected regime")
    p_oc_seq.add_argument("--bench-env-cmd", default=None,
                          help="command sourced before the remote bench (e.g. the CANN "
                               "set_env.sh on the toolchain host)")
    p_oc_seq.add_argument("--bench-env-key", default="AOF_BENCH_N",
                          help="fixture env variable carrying the regime size "
                               "(default AOF_BENCH_N; e.g. AOF_M for a GEMM fixture)")
    p_oc_seq.add_argument("--target", default=None,
                          help="pass --target=VALUE to every bishengir-opt replay "
                               "invocation (advance/finish/bench), matching the "
                               "captured compiler's target")
    p_oc_seq.add_argument("--opt-binary", default=None,
                          help="bishengir-opt binary for the replay (a path on the "
                               "--host when hosting remotely; default: next to the "
                               "captured compiler)")
    p_oc_seq.add_argument("--host", default=None,
                          help="run the compile verification on this ssh host (the toolchain host); "
                               "without it the verification runs locally next to the captured command")
    p_oc_seq.add_argument("--remote-python", default="python3",
                          help="python interpreter for the remote verification runner")
    p_oc_seq.add_argument("--remote-src", default="~/aof/src",
                          help="framework source path on the verification host")
    p_oc_seq.add_argument("--opencode-config", type=Path, default=Path.home() / ".config/opencode/opencode.json")
    p_oc_seq.add_argument("--provider", default="csi-provider")
    p_oc_seq.add_argument("--model", default="GLM-5.3-Flash")
    p_oc_seq.add_argument("--max-turns", type=int, default=10)
    p_oc_seq.add_argument("--per-call-timeout-s", type=int, default=600)
    p_oc_seq.add_argument("--session-budget-s", type=int, default=600)
    p_oc_seq.add_argument("--max-output-tokens", type=int, default=32768)
    p_oc_seq.add_argument("--max-compile-rounds", type=int, default=2)

    p_oc_accept = sub.add_parser("optchain-accept",
                                 help="mark a chain step accepted as-is (restores the genuine "
                                      "state) or flag it for agent review (--review)")
    p_oc_accept.add_argument("work_dir", type=Path)
    p_oc_accept.add_argument("--step", type=int, required=True)
    p_oc_accept.add_argument("--review", action="store_true",
                             help="flag the step for agent review instead of accepting it")

    p_oc_attr = sub.add_parser("optchain-attribute",
                               help="attribute the accepted sequence edits: finish every "
                                    "lineage prefix (stock + each accepted edit advanced to "
                                    "the hivmc entry), bench all prefix objects N-way "
                                    "against each other on the device and store "
                                    "optchain/attribute.json")
    p_oc_attr.add_argument("work_dir", type=Path)
    p_oc_attr.add_argument("--rounds", type=int, default=5,
                           help="interleaved bench rounds per prefix (default 5)")
    p_oc_attr.add_argument("--aof-m", type=int, default=32,
                           help="fixture regime value for the device bench "
                                "(AOF_M env, default 32)")
    p_oc_attr.add_argument("--npu", default=None,
                           help="pin the bench to this NPU id (sets ASCEND_RT_VISIBLE_DEVICES)")
    p_oc_attr.add_argument("--bench-env-cmd", default=None,
                           help="command sourced before the device bench (e.g. the CANN "
                                "set_env.sh on the --host)")
    p_oc_attr.add_argument("--target", default=None,
                           help="pass --target=VALUE to every bishengir-opt replay "
                                "invocation (advance/finish), matching the captured "
                                "compiler's target")
    p_oc_attr.add_argument("--opt-binary", default=None,
                           help="bishengir-opt binary for the replay (a path on the "
                                "--host when hosting remotely; default: next to the "
                                "captured compiler)")
    p_oc_attr.add_argument("--host", default=None,
                           help="run the verification and the device bench on this ssh "
                                "host (the toolchain host); without it both run locally "
                                "next to the captured command")
    p_oc_attr.add_argument("--remote-python", default="python3",
                           help="python interpreter for the remote verification runner")
    p_oc_attr.add_argument("--remote-src", default="~/aof/src",
                           help="framework source path on the verification host")

    args = parser.parse_args(argv)
    if args.command in ("roundtrip", "prepare"):
        stages = [s.strip() for s in args.stages.split(",") if s.strip()]
        if not stages or set(stages) - {"ttadapter", "hivm", "optchain"}:
            parser.error("--stages accepts a comma list over: ttadapter, hivm, optchain")
        if "optchain" in stages and (stages[-1] != "optchain" or "hivm" in stages):
            parser.error("--stages: optchain must be the final stage and excludes hivm "
                         "(the pass chain subsumes the handoff editing)")
        if len(stages) != len(set(stages)):
            parser.error("--stages must not repeat a stage")
        if set(stages) == {"ttadapter", "hivm"}:
            stages = ["ttadapter", "hivm"]  # toolchain order is fixed
        args.stages = stages
        fixture_env = {}
        for assignment in args.fixture_env:
            name, sep, value = assignment.partition("=")
            if not name or not sep:
                parser.error("--fixture-env requires NAME=VALUE")
            fixture_env[name] = value
        args.fixture_env = fixture_env
        args.user_file = args.user_file.resolve()
        if not args.user_file.is_file():
            parser.error(f"no such file: {args.user_file}")
        if not args.kernel:
            if sys.stdin.isatty():
                args.kernel = input("Name of the kernel to investigate: ").strip()
            else:
                parser.error("--kernel is required when running non-interactively")
    return args


def resolve_work_dir(args) -> Path:
    if getattr(args, "work_dir", None) is None:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        args.work_dir = Path.cwd() / "aof-work" / f"{args.user_file.stem}-{stamp}"
    work_dir = args.work_dir.resolve()
    if work_dir.exists() and any(work_dir.iterdir()) and not getattr(args, "force", False):
        raise SystemExit(f"work directory not empty: {work_dir} (use --force to reuse)")
    work_dir.mkdir(parents=True, exist_ok=True)
    return work_dir


def default_limits() -> agent.Limits:
    return agent.Limits(compile_timeout_s=COMPILE_TIMEOUT_S, run_timeout_s=RUN_TIMEOUT_S)


def toolchain_versions():
    probe = (
        "import triton, torch;"
        "import torch_npu;"
        "print(triton.__version__);"
        "print(torch.__version__);"
        "print(torch_npu.__version__)"
    )
    try:
        proc = subprocess.run(
            [sys.executable, "-c", probe],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=120,
        )
        lines = proc.stdout.split()
    except Exception:
        lines = []
    names = ["triton", "torch", "torch_npu"]
    return dict(zip(names, lines)) if lines else {}


def do_prepare(args, work_dir: Path, tx: Transaction) -> int:
    print(f"[aof] work dir: {work_dir}")
    print(f"[aof] kernel: {args.kernel}")
    print(f"[aof] stages: {args.stages}")
    print("[aof] phase 1/2: baseline run (captures TRITON_DEBUG output)")
    baseline = roundtrip.run_user_file(args.user_file, work_dir, "baseline", fixture_env=args.fixture_env)
    print(f"[aof]   exit={baseline.returncode} duration={baseline.duration_s:.1f}s")
    print("[aof] phase 2/2: capture dump dir, compiler command, cache npubin")
    capture_ = roundtrip.capture(work_dir, baseline.stdout, args.kernel)
    print(f"[aof]   dump dir: {capture_.dump_dir}")
    print(f"[aof]   npubin: {capture_.npubin}")

    inputs_dir = work_dir / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    prepare_dir = work_dir / "prepare"
    prepare_dir.mkdir(parents=True, exist_ok=True)
    saved_temp = inputs_dir / "kernel.ttadapter.mlir"
    shutil.copy2(capture_.ttadapter, saved_temp)
    shutil.copy2(saved_temp, prepare_dir / "kernel.ttadapter.mlir")
    print(f"[aof]   saved temp: {saved_temp}")

    def hivm_failure(reason: str, log: str | None = None) -> int:
        entry = {"reason": reason}
        if log:
            entry["log"] = log[-4000:]
        tx.put("prepare/hivm-capture-failed", entry)
        case_meta["prepare_failed"] = reason
        tx.put("case", case_meta)
        (work_dir / "case.json").write_text(json.dumps(case_meta, indent=1))
        print(f"[aof] hivm capture FAILED: {reason}")
        return 1

    target = next(
        (a[len("--target="):] for a in capture_.compiler_cmd if a.startswith("--target=")), "unknown"
    )
    compiler_version = "unknown"
    try:
        proc = subprocess.run(
            [capture_.compiler_cmd[0], "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=60,
        )
        compiler_version = proc.stdout.splitlines()[0].strip() if proc.stdout else "unknown"
    except Exception:
        pass
    case_meta = {
        "kernel_name": args.kernel,
        "user_file": str(args.user_file),
        "work_root": str(work_dir),
        "fixture_env": args.fixture_env,
        "stages": args.stages,
        "stage": args.stages[0],
        "stage_done": [],
        "capture_point": CAPTURE_POINT,
        "compiler_path": capture_.compiler_cmd[0],
        "compiler_version": compiler_version,
        "compile_route": "the verbatim compiler command captured from TRITON_DEBUG output, patched only in input/output/save-temps paths",
        "target": target,
        "behavior_contract": BEHAVIOR_CONTRACT,
        "case_facts": {
            "num_warps": None,
            "note": "argument types, shapes and folded specialization constants are visible in the func.func signature of the module",
        },
    }
    (work_dir / "case.json").write_text(json.dumps(case_meta, indent=1))
    (work_dir / "continuation.json").unlink(missing_ok=True)
    tx.put("case", case_meta)
    tx.put("prepare/work_root", str(work_dir))
    tx.put("prepare/command", capture_.compiler_cmd)
    tx.put("prepare/exit", baseline.returncode)
    tx.file("prepare/fixture.py", args.user_file)
    tx.file("inputs/kernel.ttadapter.mlir", saved_temp)
    tx.file("prepare/kernel.ttadapter.mlir", saved_temp)
    tx.file("prepare/kernel.npubin", capture_.npubin)
    for name in ("stdout.txt", "stderr.txt", "exit.txt"):
        tx.file(f"run-baseline/{name}", work_dir / "run-baseline" / name)

    if "hivm" not in args.stages and "optchain" not in args.stages:
        hivm_modules = sorted((work_dir / "dump").glob("*/bishengir-*/module.hivm.opt.mlir"))
        if hivm_modules:
            tx.file("prepare/module.hivm.opt.mlir", hivm_modules[-1])
        return 0

    print("[aof] phase 3/3: HIVM handoff capture")
    modules = roundtrip.find_hivm_modules(work_dir / "dump")
    if len(modules) != 1:
        listed = "".join(f"\n  - {m} (mtime {datetime.fromtimestamp(m.stat().st_mtime):%Y-%m-%d %H:%M:%S})"
                         for m in modules)
        return hivm_failure(
            f"expected exactly one save-temps handoff module, found {len(modules)}:{listed or ' none'}")
    module = modules[0]
    module_text = module.read_text(errors="replace")
    problem = roundtrip.hivm_module_problem(module_text)
    if problem:
        return hivm_failure(problem)
    hivm_input = inputs_dir / roundtrip.HIVM_MODULE_NAME
    shutil.copy2(module, hivm_input)
    shutil.copy2(module, prepare_dir / roundtrip.HIVM_MODULE_NAME)
    print(f"[aof]   handoff module: {hivm_input}")
    tx.file("prepare/module.hivm.opt.mlir", module)
    tx.file("inputs/module.hivm.opt.mlir", hivm_input)

    if capture_.npubin is None:
        return hivm_failure("stock npubin was not captured; cannot run the hivmc identity gate")
    hivmc_cmd = roundtrip.build_hivmc_command(
        capture_.compiler_cmd, hivm_input, work_dir / "artifacts" / "hivm-identity" / "identity.o")
    tx.put("prepare/hivmc-command", hivmc_cmd)
    print("[aof]   hivmc identity gate (hivmc on the unedited handoff module vs stock npubin)")
    stock_sha = roundtrip.sha256_of(capture_.npubin)
    gate_status, error, log, hivmc_sha = roundtrip.hivmc_identity_check(
        hivmc_cmd, module.read_bytes(), stock_sha,
        work_dir / "artifacts" / "hivm-identity", timeout_s=COMPILE_TIMEOUT_S,
    )
    if gate_status == "failed":
        return hivm_failure(f"hivmc identity gate failed: {error}", log=log)
    identity = {
        "status": gate_status,
        "sha256": stock_sha,
        "hivmc_stock_sha256": hivmc_sha,
        "command": hivmc_cmd,
    }
    if gate_status == "mismatch":
        identity["log"] = log[-4000:]
        print(f"[aof]   hivmc identity: back-end divergence — hivmc sha {hivmc_sha[:16]} "
              f"vs fixture npubin {stock_sha[:16]}; proceeding with the hivmc sha as "
              "the regime's hivmc-stock reference")
    tx.put("prepare/hivmc-identity", identity)
    print(f"[aof]   hivm-identity: {identity['status']} {hivmc_sha[:16]}…")
    return 0


def agent_summary(work_dir: Path) -> dict | None:
    path = work_dir / "agent" / "agent-report.json"
    if path.is_file():
        return json.loads(path.read_text())
    return None


def do_edit(args, tx: Transaction, store: CheckpointStore) -> int:
    work_dir = args.work_dir.resolve()
    case_meta = json.loads((work_dir / "case.json").read_text())
    if case_meta.get("prepare_failed"):
        raise SystemExit(f"prepare failed ({case_meta['prepare_failed']}); this work dir must not be edited")
    stage = case_meta["stage"] if "stage" in case_meta else "ttadapter"
    if stage is None:
        raise SystemExit("the stage pipeline is finished; no further editing")
    input_name = agent.STAGE_INPUTS.get(stage)
    if input_name is None:
        raise SystemExit(f"unknown stage {stage!r}")
    if stage == "optchain" and not (work_dir / "inputs" / input_name).is_file():
        # base the session on the current verified lineage (step 0 when fresh)
        try:
            lineage = store.read_any("optchain/lineage.mlir")
        except KeyError:
            lineage = store.read_any("optchain/step-000.mlir")
        (work_dir / "inputs" / input_name).write_bytes(lineage)
    if not (work_dir / "inputs" / input_name).is_file():
        raise SystemExit(f"missing inputs/{input_name} for stage {stage!r}")
    limits = agent.Limits(
        max_turns=args.max_turns,
        per_call_timeout_s=args.per_call_timeout_s,
        session_budget_s=args.session_budget_s,
        max_output_tokens=args.max_output_tokens,
        compile_timeout_s=COMPILE_TIMEOUT_S,
        run_timeout_s=RUN_TIMEOUT_S,
    )
    cfg = agent.load_provider_config(args.opencode_config, args.provider)
    client = agent.ChatClient(cfg["base_url"], cfg["api_key"], args.model, limits)
    if stage == "optchain":
        advance, finish, _chain, _stock, _stage, _bench = _optchain_runners(
            work_dir, store, args.smoke_host, remote_python="python3", remote_src="~/aof/src")
        lineage_step = _optchain_lineage_step(store)
        def compile_check(candidate_path: Path):
            verdict = finish(lineage_step, candidate_path.read_text())
            ok = verdict["verdict"] in ("identity", "divergent")
            error = (f"compiles; object {verdict.get('sha256', '')[:16]}" if ok
                     else verdict.get("error") or verdict.get("log") or "compilation failed")
            print(f"  [verify] lineage step {lineage_step}: {'OK' if ok else 'FAIL'} — {error[:150]}")
            return ok, error
        print(f"[aof] compile feedback: optchain finish verification from lineage step "
              f"{lineage_step} via {args.smoke_host or 'the local toolchain'}")
    else:
        compile_check = smoke.make_smoke_check(
            work_dir,
            compiler=args.smoke_compiler,
            libdevice=args.smoke_libdevice,
            host=args.smoke_host,
            timeout_s=limits.compile_timeout_s,
        )
        if compile_check is not None:
            print(f"[aof] compile feedback enabled via {args.smoke_host or args.smoke_compiler}")
    print(f"[aof] agent model: {args.model} (provider {args.provider})")
    print(f"[aof] limits: {json.dumps(limits.as_dict())}")
    record = agent.run_edit_session(work_dir, client, limits, case_meta, compile_check, stage=stage)
    print(f"[aof] stage: {stage}")
    print(f"[aof] turns={record.turns_used} tool_calls={record.tool_calls} "
          f"tokens(in/out)={record.input_tokens}/{record.output_tokens} wall={record.wall_s:.1f}s")
    print(f"[aof] proposal={record.proposal} file_changed={record.file_changed}")
    if record.inconsistencies:
        print(f"[aof] INCONSISTENCIES: {record.inconsistencies}")
    if record.failure:
        print(f"[aof] FAILURE: {record.failure}")
    tx.put("case", case_meta)
    tx.file(f"inputs/{input_name}", work_dir / "inputs" / input_name)
    for name in ("agent-report.json", "candidate.mlir", "changes.diff", "transcript.jsonl",
                 "references.md", "case.json"):
        tx.file(f"agent/{name}", work_dir / "agent" / name)
    return 1 if record.failure or record.inconsistencies else 0


def do_evaluate(args, tx: Transaction, store: CheckpointStore) -> int:
    work_dir = args.work_dir.resolve()
    case_meta = json.loads((work_dir / "case.json").read_text())
    kernel_name = case_meta["kernel_name"]
    if args.candidate_from_agent and args.candidate_from_optchain:
        raise SystemExit("--candidate-from-agent and --candidate-from-optchain are mutually exclusive")

    baseline_path = work_dir / "run-baseline" / "stdout.txt"
    if baseline_path.is_file():
        baseline_stdout = baseline_path.read_text()
    else:
        baseline_stdout = store.read_any("run-baseline/stdout.txt").decode()
    binding_file = work_dir / "continuation.json"
    binding = json.loads(binding_file.read_text()) if binding_file.exists() else {}
    recorded_root = Path(binding.get("recorded_root") or case_meta.get("work_root") or work_dir)
    capture_ = roundtrip.capture(work_dir, baseline_stdout, kernel_name, recorded_root=recorded_root,
                                 saved_temp=true_original(work_dir, "ttadapter"))

    stage = case_meta["stage"] if "stage" in case_meta else "ttadapter"
    summary = None
    optchain_route = args.candidate_from_optchain
    variant = "candidate" if (args.candidate_from_agent or optchain_route) else "baseline"
    if args.candidate_from_agent:
        summary = agent_summary(work_dir)
        if summary is None:
            raise SystemExit("no agent session in this work dir; run `aof edit` first")
        if not summary.get("has_candidate"):
            raise SystemExit(
                "agent produced no usable candidate "
                f"(proposal={summary.get('proposal')}, file_changed={summary.get('file_changed')}, "
                f"reason={summary.get('no_proposal_reason') or summary.get('failure')})"
            )
        if not summary.get("candidate_sha256"):
            raise SystemExit("agent report lacks the submitted IR hash; run `aof edit` again")
        stage = summary.get("stage") or stage
        input_name = agent.STAGE_INPUTS[stage]
        original = true_original(work_dir, stage)
        source = work_dir / "agent" / "candidate.mlir"
    elif optchain_route:
        # the verified optchain lineage's final snapshot, compiled through the
        # recorded hivmc command (the same route the sequence's finish used)
        stage = "hivm"
        final_verdict = store.read_any("optchain/final-verdict")
        if final_verdict.get("verdict") not in ("identity", "divergent"):
            raise SystemExit("the optchain sequence has no verified final snapshot; "
                             "run `aof optchain-sequence` first")
        snapshot_path = work_dir / "inputs" / "optchain-final-snapshot.mlir"
        snapshot_path.write_bytes(store.read_any("optchain/final-snapshot.mlir"))
        original = true_original(work_dir, "ttadapter")
        source = snapshot_path
    else:
        # the baseline binary always comes from the captured bishengir-compile route
        # on the true original IR, never on an accepted/promoted working base
        original = true_original(work_dir, "ttadapter")
        source = original

    ir = source.read_bytes()
    ir_sha256 = hashlib.sha256(ir).hexdigest()
    if summary is not None and ir_sha256 != summary["candidate_sha256"]:
        raise SystemExit("candidate.mlir differs from the submitted IR hash; restore the submitted file or run `aof edit` again")
    diff = agent.ir_diff(original.read_bytes(), ir, input_name=original.name) if summary is not None else ""

    limits = default_limits()
    hivm_route = (args.candidate_from_agent and stage == "hivm") or optchain_route
    if hivm_route:
        command = store.read_any("prepare/hivmc-command")
        input_name = roundtrip.HIVM_MODULE_NAME if not optchain_route else source.name
        extra_path = Path(command[0]).parent
        captured_command = command
    else:
        command = capture_.compiler_cmd
        input_name = source.name
        extra_path = None
        captured_command = capture_.compiler_cmd
    if binding:
        command = triton_archive.relocate_command(command, recorded_root, work_dir)
        if not Path(command[0]).is_file():
            command[0] = shutil.which(Path(command[0]).name) or command[0]
    compilation = roundtrip.compile_ir(
        command, ir, work_dir / "artifacts", input_name=input_name,
        timeout_s=limits.compile_timeout_s, prefix=f"{variant}-",
        captured_command=captured_command, extra_path=extra_path,
    )
    compile_input = compilation.input_mlir
    artifacts_dir = compile_input.parent
    compile_duration = compilation.duration_s
    patched = compilation.patched_cmd
    binary = compilation.binary
    prefix = f"evaluate/{variant}"
    report_path = work_dir / f"report-{variant}.md"
    stage_info = None
    if hivm_route:
        try:
            identity = store.read_any("prepare/hivmc-identity")
        except KeyError:
            identity = None
        if optchain_route:
            stage_info = {"stage": "optchain", "command": captured_command,
                          "identity": identity,
                          "final_verdict": store.read_any("optchain/final-verdict")}
        else:
            stage_info = {"stage": "hivm", "command": captured_command, "identity": identity}
    tx.file(f"{prefix}/input.mlir", compile_input)
    for log in ("compile.stderr.txt", "compile.stdout.txt"):
        tx.file(f"{prefix}/{log}", artifacts_dir / log)
    if binary is None:
        tx.put(f"{prefix}/result", {
            "verdict": "COMPILE_FAIL",
            "error": compilation.error,
            "report": f"{prefix}/report.md",
            "input_sha256": ir_sha256,
            "command": patched,
            "capture_command": captured_command,
            "agent": summary,
        })
        for artifact in ("kernel.o", "stock.npubin", "stock-run", "validation"):
            tx.delete(f"{prefix}/{artifact}")
        failure_report = [
            f"# Round-trip report ({variant})",
            "",
            f"- kernel: `{kernel_name}`",
            f"- generated: {datetime.now().isoformat(timespec='seconds')}",
            f"- compile input: `{compile_input}`",
            f"- IR SHA-256: `{ir_sha256}`",
            "",
            "## Compilation failed",
            "",
            compilation.error or "",
            "",
            "```",
            (compilation.stderr or compilation.stdout)[-2000:],
            "```",
        ]
        if diff:
            failure_report += ["", "## Evaluated IR diff", "", "```diff", diff.rstrip("\n"), "```"]
        draft = artifacts_dir / "report.tmp"
        draft.write_text("\n".join(failure_report) + "\n")
        draft.replace(report_path)
        tx.file(f"{prefix}/report.md", report_path)
        print("[aof] verdict: COMPILE_FAIL")
        print(f"[aof] report: {report_path}")
        return 1
    print(f"[aof] compiled {compile_input.name} -> {binary} ({binary.stat().st_size} bytes, "
          f"duration={compile_duration:.1f}s)")

    if args.no_run:
        binary_sha = roundtrip.sha256_of(binary)
        try:
            stock_sha = hashlib.sha256(store.read_any("prepare/kernel.npubin")).hexdigest()
        except KeyError:
            stock_sha = None
        details = {
            "executed": False,
            "policy": "device runs are restricted to verbatim binaries; candidate not launched",
            "binary_sha256": binary_sha,
            "stock_npubin_sha256": stock_sha,
            "binary_matches_stock": binary_sha == stock_sha if stock_sha else None,
        }
        validation = roundtrip.Validation("COMPILED", details)
        versions = toolchain_versions()
        write_report(
            report_path, variant, case_meta, versions, compile_input, ir_sha256, binary,
            compile_duration, None, validation, None, None, summary, diff, captured_command,
            stage_info=stage_info,
        )
        print("[aof] verdict: COMPILED (not executed; verbatim-only device policy)")
        print(f"[aof] report: {report_path}")
        tx.put("case", case_meta)
        tx.put(f"{prefix}/result", {
            "verdict": "COMPILED", "checks": details, "toolchain": versions,
            "input_sha256": ir_sha256, "command": patched, "capture_command": captured_command,
            "npubin_path": None, "agent": summary,
        })
        tx.file(f"{prefix}/kernel.o", binary)
        tx.file(f"{prefix}/report.md", report_path)
        return 0

    runtime_dir = artifacts_dir / "triton"
    fixture = work_dir / binding["fixture"] if binding else Path(case_meta["user_file"])
    fixture_env = case_meta.get("fixture_env", {})
    print("[aof] stock run (fresh cache for this evaluation)")
    stock_run = roundtrip.run_user_file(
        fixture, work_dir, f"stock-{variant}", timeout_s=limits.run_timeout_s,
        fixture_env=fixture_env, runtime_dir=runtime_dir,
    )
    injection = None
    validation_run = None
    try:
        if stock_run.returncode != 0:
            raise RuntimeError(f"stock fixture exited with status {stock_run.returncode}")
        npubin = roundtrip.find_npubin(runtime_dir / "cache", kernel_name)
        if npubin is None:
            raise RuntimeError(f"stock fixture produced no cache entry for kernel {kernel_name!r}")
    except RuntimeError as error:
        print(f"[aof] {error}")
        validation = roundtrip.Validation("FAIL", {"reason": str(error)})
    else:
        injection = roundtrip.inject(npubin, binary)
        print(f"[aof] injected sha256 {injection.injected_sha256[:16]}… into {npubin}")

        print("[aof] validation run")
        validation_run = roundtrip.run_user_file(
            fixture, work_dir, f"injected-{variant}", timeout_s=limits.run_timeout_s,
            fixture_env=fixture_env, runtime_dir=runtime_dir,
        )
        validation = roundtrip.validate(stock_run, validation_run, npubin, injection.injected_sha256)
        # the comparison baseline must be the genuine stock: the binary the stock
        # run produced has to equal the prepare-time npubin byte for byte
        prepare_path = work_dir / "prepare" / "kernel.npubin"
        try:
            prepare_bytes = (prepare_path.read_bytes() if prepare_path.is_file()
                             else store.read_any("prepare/kernel.npubin"))
            prepare_sha = hashlib.sha256(prepare_bytes).hexdigest()
            validation.details["stock_matches_prepare"] = injection.baseline_sha256 == prepare_sha
            if injection.baseline_sha256 != prepare_sha:
                validation = roundtrip.Validation("FAIL", {
                    **validation.details,
                    "reason": "stock-run binary differs from the prepare-time stock; "
                              "the evaluation baseline is not genuine stock",
                })
        except (KeyError, ValueError):
            pass  # legacy work dirs without the protected prepare entry

    bench = None
    if injection is not None and validation.verdict == "PASS" and (
            args.candidate_from_agent or optchain_route):
        bench = []
        for label, bench_n in [("recorded", None)] + ([("large", args.bench_n)] if args.bench_n else []):
            env_extra = dict(fixture_env)
            env_extra["AOF_BENCH"] = "1"
            if bench_n:
                env_extra["AOF_BENCH_N"] = str(bench_n)
            shutil.copy2(injection.backup, injection.npubin)  # restore the stock binary
            stock_b = roundtrip.run_user_file(
                fixture, work_dir, f"bench-stock-{label}", timeout_s=limits.run_timeout_s,
                fixture_env=env_extra, runtime_dir=runtime_dir,
            )
            stock_ms = roundtrip.parse_bench_ms(stock_b.stdout)
            roundtrip.inject(npubin, binary)  # candidate back in place
            cand_b = roundtrip.run_user_file(
                fixture, work_dir, f"bench-candidate-{label}", timeout_s=limits.run_timeout_s,
                fixture_env=env_extra, runtime_dir=runtime_dir,
            )
            cand_ms = roundtrip.parse_bench_ms(cand_b.stdout)
            speedup = round(stock_ms / cand_ms, 4) if stock_ms and cand_ms else None
            bench.append({
                "label": label, "n": bench_n,
                "stock_ms": stock_ms, "candidate_ms": cand_ms, "speedup": speedup,
                "stock_exit": stock_b.returncode, "candidate_exit": cand_b.returncode,
            })
            for phase_name, tag in ((f"bench-stock-{label}", "stock"),
                                    (f"bench-candidate-{label}", "candidate")):
                stdout_path = work_dir / f"run-{phase_name}" / "stdout.txt"
                if stdout_path.is_file():
                    tx.file(f"{prefix}/bench-{label}-{tag}.txt", stdout_path)
            if speedup is not None:
                print(f"[aof] bench[{label}]: stock {stock_ms} ms vs candidate {cand_ms} ms "
                      f"(x{speedup})")
            else:
                print(f"[aof] bench[{label}]: no AOF_BENCH timing captured")
    versions = toolchain_versions()
    write_report(
        report_path, variant, case_meta, versions, compile_input, ir_sha256, binary,
        compile_duration, injection, validation, stock_run, validation_run, summary, diff, captured_command,
        stage_info=stage_info, bench=bench,
    )
    print(f"[aof] verdict: {validation.verdict}")
    print(f"[aof] report: {report_path}")
    tx.put("case", case_meta)
    tx.put(f"{prefix}/result", {
        "verdict": validation.verdict, "checks": validation.details, "toolchain": versions,
        "input_sha256": ir_sha256, "command": patched, "capture_command": captured_command,
        "npubin_path": str(injection.npubin) if injection else None, "agent": summary,
        "bench": bench,
    })
    tx.file(f"{prefix}/kernel.o", binary)
    tx.file(f"{prefix}/report.md", report_path)
    tx.put(f"{prefix}/stock-run", {
        "stdout": stock_run.stdout, "stderr": stock_run.stderr, "exit": stock_run.returncode,
        "duration_s": stock_run.duration_s,
    })
    if injection is None:
        tx.delete(f"{prefix}/stock.npubin")
        tx.delete(f"{prefix}/validation")
    else:
        tx.file(f"{prefix}/stock.npubin", injection.backup)
        tx.put(f"{prefix}/validation", {
            "stdout": validation_run.stdout, "stderr": validation_run.stderr, "exit": validation_run.returncode,
        })
    return 0 if validation.verdict == "PASS" else 1


def do_stage(args, store: CheckpointStore) -> int:
    work_dir = args.work_dir.resolve()
    case_path = work_dir / "case.json"
    case_meta = json.loads(case_path.read_text())
    stages = case_meta.get("stages") or ["ttadapter"]
    stage = case_meta["stage"] if "stage" in case_meta else "ttadapter"
    if not args.finish:
        print(f"[aof] declared stages: {' -> '.join(stages)}")
        print(f"[aof] active stage: {stage or 'pipeline finished'}")
        print(f"[aof] finished stages: {case_meta.get('stage_done') or []}")
        return 0
    if stage is None:
        raise SystemExit("the stage pipeline is already finished")
    if case_meta.get("prepare_failed"):
        raise SystemExit(f"prepare failed ({case_meta['prepare_failed']}); stage pipeline unavailable")
    index = stages.index(stage)
    nxt = stages[index + 1] if index + 1 < len(stages) else None
    captured_command = store.read_any("prepare/command")
    with store.transaction(f"stage/{nxt or 'done'}", carry=CARRY_EDIT) as tx:
        if stage == "ttadapter" and nxt == "hivm":
            _refresh_hivm_module(work_dir, store, tx, captured_command)
        elif stage == "ttadapter" and nxt == "optchain":
            _refresh_optchain_chain(work_dir, store, tx, captured_command)
        case_meta["stage_done"] = case_meta.get("stage_done", []) + [stage]
        case_meta["stage"] = nxt
        tx.put("case", case_meta)
        case_path.write_text(json.dumps(case_meta, indent=1))
    print(f"[aof] stage/{nxt or 'done'} checkpoint: {tx.checkpoint.id}")
    if nxt:
        print(f"[aof] stage {stage!r} finished; active stage is now {nxt!r} "
              f"(editing {agent.STAGE_INPUTS[nxt]} only)")
    else:
        print(f"[aof] stage {stage!r} finished; the pipeline is complete (editing closed)")
    cleanup_work_dir(work_dir)
    return 0


def _refresh_hivm_module(work_dir: Path, store: CheckpointStore, tx: Transaction,
                         captured_command: list[str]):
    """Lower the finished ttadapter-stage IR to the HIVM handoff module."""
    summary = agent_summary(work_dir)
    if summary is not None and summary.get("has_candidate"):
        source = work_dir / "agent" / "candidate.mlir"
        provenance = f"agent candidate {summary['candidate_sha256'][:16]}…"
    else:
        source = work_dir / "inputs" / "kernel.ttadapter.mlir"
        provenance = "unedited ttadapter input"
    command = list(captured_command)
    if (work_dir / "continuation.json").is_file():
        binding = json.loads((work_dir / "continuation.json").read_text())
        command = triton_archive.relocate_command(command, Path(binding["recorded_root"]), work_dir)
        if not Path(command[0]).is_file():
            command[0] = shutil.which(Path(command[0]).name) or command[0]
    print(f"[aof]   lowering {provenance} to the HIVM handoff module")
    result = roundtrip.compile_ir(
        command, source.read_bytes(), work_dir / "artifacts",
        input_name="kernel.ttadapter.mlir", prefix="hivm-refresh-",
        timeout_s=COMPILE_TIMEOUT_S, captured_command=captured_command,
    )
    if result.error:
        raise SystemExit(f"hivm refresh compile failed: {result.error}; "
                         f"see {result.input_mlir.parent / 'compile.stderr.txt'}")
    # the captured --save-temps value is the bishengir-<rand> dir itself, so the
    # refreshed module may sit directly in the patched save-temps dir or a subdir
    modules = list((result.input_mlir.parent / "save-temps").rglob(roundtrip.HIVM_MODULE_NAME))
    if len(modules) != 1:
        raise SystemExit(f"refresh produced {len(modules)} handoff modules; expected exactly one")
    problem = roundtrip.hivm_module_problem(modules[0].read_text(errors="replace"))
    if problem:
        raise SystemExit(f"refreshed handoff module rejected: {problem}")
    hivm_input = work_dir / "inputs" / roundtrip.HIVM_MODULE_NAME
    shutil.copy2(modules[0], hivm_input)
    module_sha = hashlib.sha256(hivm_input.read_bytes()).hexdigest()
    tx.file("inputs/module.hivm.opt.mlir", hivm_input)
    tx.put("stage/hivm-refresh", {
        "provenance": provenance,
        "module_sha256": module_sha,
        "command": result.patched_cmd,
        "captured_command": captured_command,
    })
    print(f"[aof]   handoff module: {hivm_input} (sha {module_sha[:16]}…)")


def _refresh_optchain_chain(work_dir: Path, store: CheckpointStore, tx: Transaction,
                            captured_command: list[str], args=None):
    """Re-capture the per-pass chain from the finished ttadapter-stage IR."""
    summary = agent_summary(work_dir)
    if summary is not None and summary.get("has_candidate"):
        source = work_dir / "agent" / "candidate.mlir"
        provenance = f"agent candidate {summary['candidate_sha256'][:16]}…"
    else:
        source = work_dir / "inputs" / "kernel.ttadapter.mlir"
        provenance = "unedited ttadapter input"
    opt_bin = Path(captured_command[0]).parent / "bishengir-opt"
    if args is not None and getattr(args, "opt_binary", None):
        opt_bin = Path(args.opt_binary).expanduser()
    if not opt_bin.is_file():
        raise SystemExit(f"bishengir-opt not found next to the captured compiler ({opt_bin}); "
                         "run the stage transition on the toolchain host")
    print(f"[aof]   re-capturing the pass chain from {provenance}")
    input_bytes = source.read_bytes()
    chain = optchain.capture_chain(work_dir, captured_command, input_bytes, opt_bin,
                                   target=getattr(args, "target", None) if args else None)
    _store_optchain_chain(tx, work_dir, chain, input_bytes)
    tx.put("stage/optchain-refresh", {
        "provenance": provenance,
        "steps": len(chain["steps"]),
        "snapshot_step": chain["snapshot_step"],
        "options_source": chain.get("options_source"),
        "command": captured_command,
    })
    print(f"[aof]   chain: {len(chain['steps'])} pass checkpoints "
          f"(hivmc entry at step {chain['snapshot_step']})")


def _store_optchain_chain(tx: Transaction, work_dir: Path, chain: dict, input_bytes: bytes):
    build_dir = work_dir / "optchain-build"
    states = [build_dir / "step-000-state.mlir"]
    states[0].write_bytes(input_bytes)
    for meta in chain["steps"]:
        states.append(build_dir / "steps" / f"{meta['index']:03d}-state.mlir")
    tx.put("optchain/chain", chain)
    for i, state_path in enumerate(states):
        tx.file(f"optchain/step-{i:03d}.mlir", state_path)
        tx.file(f"optchain/step-{i:03d}.genuine.mlir", state_path)


def true_original(work_dir: Path, stage: str) -> Path:
    """The unedited IR of a stage: promoted candidates never overwrite it."""
    name = "module.hivm.opt.mlir" if stage == "hivm" else "kernel.ttadapter.mlir"
    protected = work_dir / "prepare" / name
    if protected.is_file():
        return protected
    return work_dir / "inputs" / name


def do_accept(args, store: CheckpointStore) -> int:
    work_dir = args.work_dir.resolve()
    case_path = work_dir / "case.json"
    case_meta = json.loads(case_path.read_text())
    if case_meta.get("prepare_failed"):
        raise SystemExit(f"prepare failed ({case_meta['prepare_failed']}); nothing to accept")
    stage = case_meta["stage"] if "stage" in case_meta else "ttadapter"
    if stage is None:
        raise SystemExit("the stage pipeline is finished; nothing to accept")
    summary = agent_summary(work_dir)
    if summary is None or not summary.get("has_candidate"):
        raise SystemExit("no accepted candidate in this work dir; run `aof edit` first")
    input_name = agent.STAGE_INPUTS[stage]
    candidate = work_dir / "agent" / "candidate.mlir"
    if not candidate.is_file():
        raise SystemExit(f"missing {candidate}; restore it from the checkpoint history")
    candidate_sha = hashlib.sha256(candidate.read_bytes()).hexdigest()
    if candidate_sha != summary["candidate_sha256"]:
        raise SystemExit("candidate.mlir differs from the submitted IR hash; restore it or re-run `aof edit`")
    rounds = 1 + sum(1 for c in store.history() if c.label == "accept")
    optchain_accept = stage == "optchain"
    if optchain_accept:
        # the acceptance criterion: the candidate must finish the whole compilation
        advance, finish, _chain, _stock, _stage, _bench = _optchain_runners(
            work_dir, store, None, remote_python="python3", remote_src="~/aof/src")
        lineage_step = _optchain_lineage_step(store)
        verdict = finish(lineage_step, candidate.read_text())
        if verdict["verdict"] not in ("identity", "divergent"):
            raise SystemExit(f"accept refused: the candidate fails the finish verification "
                             f"({verdict.get('error') or verdict.get('verdict')})")
    with store.transaction("accept", carry=CARRY_EVAL) as tx:
        promoted = work_dir / "inputs" / input_name
        shutil.copy2(candidate, promoted)
        tx.file(f"inputs/{input_name}", promoted)
        if optchain_accept:
            _store_bytes(tx, "optchain/lineage.mlir", candidate.read_bytes(), work_dir)
        tx.put("accept/info", {
            "stage": stage,
            "round": rounds,
            "candidate_sha256": candidate_sha,
            "input": f"inputs/{input_name}",
            **({"finish_verdict": {"verdict": verdict["verdict"],
                                    "sha256": verdict.get("sha256")}} if optchain_accept else {}),
        })
    print(f"[aof] accept checkpoint: {tx.checkpoint.id}")
    print(f"[aof] round {rounds} ({stage}) accepted as the working base: inputs/{input_name}")
    print(f"[aof] the next `aof edit` starts from this IR; the original stays at prepare/")
    cleanup_work_dir(work_dir)
    return 0


def do_fork(args) -> int:
    if (args.checkpoint is None) == (args.at is None):
        raise SystemExit("fork requires exactly one of --checkpoint or --at")
    source = args.source
    packed_here = None
    if source.is_dir():
        args.dest.resolve().parent.mkdir(parents=True, exist_ok=True)
        packed_here = args.dest.resolve().parent / f".{args.dest.name}.pack.aof"
        archive.pack(source.resolve(), packed_here, args.fixture_root)
        source = packed_here
    elif not (source.is_file() and source.suffix == ".aof"):
        raise SystemExit(f"source must be a work directory or an .aof archive: {source}")
    try:
        revision = checkpoint_archive.fork(source, args.dest, checkpoint=args.checkpoint,
                                           at_label=args.at)
    except ValueError as error:
        raise SystemExit(str(error))
    finally:
        if packed_here is not None:
            packed_here.unlink(missing_ok=True)
    print(f"[aof] fork archive: {args.dest} (truncated at checkpoint {revision})")
    return 0


def _optchain_context(work_dir: Path, store: CheckpointStore):
    """Shared resolution for the optchain commands: relocated captured command,
    the chain input, the bishengir-opt sibling, the recorded hivmc command and
    the verdict reference sha (the prepare's hivmc-path stock sha when its
    identity gate recorded one, else the fixture npubin's sha)."""
    case_meta = json.loads((work_dir / "case.json").read_text())
    if case_meta.get("prepare_failed"):
        raise SystemExit(f"prepare failed ({case_meta['prepare_failed']}); optchain unavailable")
    command = store.read_any("prepare/command")
    if (work_dir / "continuation.json").is_file():
        binding = json.loads((work_dir / "continuation.json").read_text())
        command = triton_archive.relocate_command(command, Path(binding["recorded_root"]), work_dir)
        if not Path(command[0]).is_file():
            command[0] = shutil.which(Path(command[0]).name) or command[0]
    hivmc_cmd = store.read_any("prepare/hivmc-command")
    if (work_dir / "continuation.json").is_file():
        binding = json.loads((work_dir / "continuation.json").read_text())
        hivmc_cmd = triton_archive.relocate_command(hivmc_cmd, Path(binding["recorded_root"]), work_dir)
        if not Path(hivmc_cmd[0]).is_file():
            hivmc_cmd[0] = shutil.which(Path(hivmc_cmd[0]).name) or hivmc_cmd[0]
    input_path = true_original(work_dir, "ttadapter")
    if not input_path.is_file():
        input_path = work_dir / "inputs" / "kernel.ttadapter.mlir"
    if not input_path.is_file():
        raise SystemExit("missing the captured ttadapter input; re-run prepare")
    verdict_sha = optchain_verify.verdict_reference_sha(store)
    opt_bin = Path(command[0]).parent / "bishengir-opt"
    if not opt_bin.is_file():
        raise SystemExit(f"bishengir-opt not found next to the captured compiler: {opt_bin}")
    return command, input_path, opt_bin, hivmc_cmd, verdict_sha


def do_optchain_capture(args, store: CheckpointStore) -> int:
    work_dir = args.work_dir.resolve()
    case_meta = json.loads((work_dir / "case.json").read_text())
    command, input_path, opt_bin, _, _ = _optchain_context(work_dir, store)
    if getattr(args, "opt_binary", None):
        opt_bin = Path(args.opt_binary).expanduser()
        if not opt_bin.is_file():
            raise SystemExit(f"--opt-binary not found: {opt_bin}")
    input_bytes = input_path.read_bytes()
    print(f"[aof] optchain capture: re-running the captured compiler with IR-print flags "
          f"({len(optchain.OPT_PRINT_FLAGS)} flags added)")
    chain = optchain.capture_chain(work_dir, command, input_bytes, opt_bin,
                                   target=getattr(args, "target", None))
    with store.transaction("optchain", fresh=True, carry=OPTCHAIN_CARRY) as tx:
        tx.put("case", case_meta)
        _store_optchain_chain(tx, work_dir, chain, input_bytes)
    scored = sum(1 for meta in chain["steps"] if meta["score"] == 0)
    print(f"[aof] chain: {len(chain['steps'])} pass checkpoints, "
          f"{scored} canonically faithful to the genuine dumps, "
          f"hivmc entry at step {chain['snapshot_step']}")
    print(f"[aof] optchain checkpoint: {tx.checkpoint.id}")
    cleanup_work_dir(work_dir)
    return 0


def _optchain_runners(work_dir: Path, store: CheckpointStore, host: str | None,
                      remote_python: str, remote_src: str, bench: dict | None = None,
                      target: str | None = None, opt_binary: str | None = None):
    """Verification runners for the sequence: advance a lineage across
    boundaries and finish a candidate (the acceptance criterion).  Local mode
    runs the toolchain next to the captured command; --host mode drives the
    deployed framework on the toolchain host over ssh."""
    command = store.read_any("prepare/command")
    hivmc_cmd = store.read_any("prepare/hivmc-command")
    chain = store.read_any("optchain/chain")
    stock_sha = hashlib.sha256(store.read_any("prepare/kernel.npubin")).hexdigest()
    verdict_sha = optchain_verify.verdict_reference_sha(store)
    if host is None:
        opt_bin = Path(command[0]).parent / "bishengir-opt"
        if not opt_bin.is_file():
            raise SystemExit(f"bishengir-opt not found next to the captured compiler: {opt_bin}")
        seq_dir = work_dir / "optchain-sequence"

        def advance(prev, step, lineage_text, reanchor=True):
            state, failed = optchain.advance_chain(chain["steps"], lineage_text, prev, step,
                                                   opt_bin, seq_dir / f"adv-{step:03d}",
                                                   target, reanchor)
            return (None, failed) if failed else (state, None)

        def finish(step, candidate_text):
            return optchain.finish_chain(chain["steps"], candidate_text, step,
                                         chain.get("module_attrs"), opt_bin, hivmc_cmd,
                                         verdict_sha, seq_dir / f"fin-{step:03d}",
                                         target=target)

        return advance, finish, chain, verdict_sha, None, None

    stage = f"$HOME/aof-sequence/{work_dir.name}"
    stage_rsync = f"aof-sequence/{work_dir.name}"  # rsync expands no $HOME
    remote_opt = (str(Path(opt_binary).expanduser()) if opt_binary
                  else str(Path(command[0]).parent / "bishengir-opt"))
    remote_task = {
        "steps": chain["steps"],
        "module_attrs": chain.get("module_attrs"),
        "opt": remote_opt,
        "hivmc_cmd": hivmc_cmd,
        "stock_sha256": stock_sha,
        "hivmc_stock_sha256": verdict_sha,
        "target": target,
    }
    if bench:
        case_meta = json.loads((work_dir / "case.json").read_text())
        fixture = work_dir / "fixture" / Path(case_meta["user_file"]).name
        if not fixture.is_file():
            raise SystemExit(f"bench gating needs the fixture in the work dir: {fixture}")
        remote_task["bench"] = {"fixture": f"{stage}/{fixture.name}",
                                "kernel": case_meta["kernel_name"],
                                "env_key": bench.get("env_key", "AOF_BENCH_N")}
    subprocess.run(["ssh", host, f"mkdir -p {stage}"], check=True, timeout=60)
    task_local = work_dir / "optchain-sequence-task.json"
    task_local.write_text(json.dumps(remote_task))
    subprocess.run(["rsync", "-qz", str(task_local), f"{host}:{stage_rsync}/task.json"], check=True,
                   timeout=1800)
    if bench:
        subprocess.run(["rsync", "-qz", str(fixture), f"{host}:{stage_rsync}/{fixture.name}"],
                       check=True, timeout=1800)
        stock_local = work_dir / "optchain-sequence-stock.mlir"
        stock_local.write_text(store.read_any("optchain/step-000.mlir").decode(errors="replace"))
        subprocess.run(["rsync", "-qz", str(stock_local), f"{host}:{stage_rsync}/stock.mlir"],
                       check=True, timeout=1800)
    verify_timeout = 5400

    def advance(prev, step, lineage_text, reanchor=True):
        local = work_dir / "optchain-sequence" / f"lineage-{step:03d}.mlir"
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(lineage_text)
        subprocess.run(["rsync", "-qz", str(local), f"{host}:{stage_rsync}/lineage.mlir"],
                       check=True, timeout=1800)
        reanchor_arg = "" if reanchor else " --reanchor 0"
        remote_cmd = (f"bash -ic 'export PYTHONPATH={remote_src}; {remote_python} -m "
                      f"aof.optchain_verify {stage}/task.json advance --from {prev} "
                      f"--to {step} --state {stage}/lineage.mlir{reanchor_arg}'")
        proc = subprocess.run(["ssh", host, remote_cmd],
                              capture_output=True, text=True, timeout=verify_timeout)
        out = proc.stdout.strip().splitlines()
        if not out or not json.loads(out[-1]).get("ok"):
            report = json.loads(out[-1]) if out else {"error": proc.stderr[-300:]}
            return None, {"failed_at": report.get("failed_at"), "arg": report.get("arg"),
                          "error": report.get("error", "remote advance failed")}
        fetch = subprocess.run(["scp", "-q", f"{host}:{stage_rsync}/lineage.mlir.advanced", str(local)],
                               check=True, capture_output=True, timeout=120)
        return local.read_text(), None

    def finish(step, candidate_text):
        local = work_dir / "optchain-sequence" / f"cand-{step:03d}.mlir"
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(candidate_text)
        subprocess.run(["rsync", "-qz", str(local), f"{host}:{stage_rsync}/candidate.mlir"],
                       check=True, timeout=1800)
        remote_cmd = (f"bash -ic 'export PYTHONPATH={remote_src}; {remote_python} -m "
                      f"aof.optchain_verify {stage}/task.json finish --from {step} "
                      f"--candidate {stage}/candidate.mlir'")
        proc = subprocess.run(["ssh", host, remote_cmd],
                              capture_output=True, text=True, timeout=verify_timeout)
        out = proc.stdout.strip().splitlines()
        verdict = json.loads(out[-1]) if out else {"verdict": "failed", "error": proc.stderr[-300:]}
        if verdict["verdict"] in ("identity", "divergent"):
            snap_local = work_dir / "optchain-sequence" / f"snap-{step:03d}.mlir"
            subprocess.run(["scp", "-q", f"{host}:" + verdict["snapshot"], str(snap_local)],
                           check=True, capture_output=True, timeout=1800)
            verdict["snapshot"] = str(snap_local)
        return verdict

    bench_runner = None
    if bench:
        env_cmd = bench.get("env_cmd")
        env_prefix = (f"source {env_cmd} >/dev/null 2>&1; " if env_cmd else "")
        bench_timeout = 1800

        def bench(step, candidate_text):
            local = work_dir / "optchain-sequence" / f"bcand-{step:03d}.mlir"
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_text(candidate_text)
            subprocess.run(["rsync", "-qz", str(local), f"{host}:{stage_rsync}/bcandidate.mlir"],
                           check=True, timeout=1800)
            regimes = ",".join(str(n) for n in bench["regimes"])
            remote_cmd = (f"bash -ic '{env_prefix}export PYTHONPATH={remote_src}; "
                          f"{remote_python} -m aof.optchain_verify {stage}/task.json bench "
                          f"--from {step} --candidate {stage}/bcandidate.mlir "
                          f"--stock {stage}/stock.mlir --regimes {regimes} "
                          f"--rounds {bench.get('rounds', 3)}'")
            proc = subprocess.run(["ssh", host, remote_cmd],
                                  capture_output=True, text=True, timeout=bench_timeout)
            out = proc.stdout.strip().splitlines()
            return json.loads(out[-1]) if out else {"ok": False, "error": proc.stderr[-300:]}

        bench_runner = bench

    return advance, finish, chain, verdict_sha, stage, bench_runner


def _ratios_text(ratios: dict) -> str:
    return ", ".join(f"{n}: {r:.3f}x" for n, r in sorted(ratios.items(), key=lambda kv: int(kv[0])))


def do_optchain_sequence(args, store: CheckpointStore) -> int:
    work_dir = args.work_dir.resolve()
    case_meta = json.loads((work_dir / "case.json").read_text())
    if case_meta.get("prepare_failed"):
        raise SystemExit(f"prepare failed ({case_meta['prepare_failed']}); optchain unavailable")
    if not _optchain_chain_present(store):
        raise SystemExit("no captured chain in this work dir; run optchain-capture first")
    boundaries = sorted({int(b) for b in args.boundaries.split(",") if b.strip()})
    if not boundaries:
        raise SystemExit("--boundaries requires at least one step index")
    bench_cfg = None
    if getattr(args, "bench_regimes", ""):
        if not args.host:
            raise SystemExit("--bench-regimes requires --host: device benching runs on "
                             "the toolchain host")
        bench_cfg = {"regimes": sorted({int(x) for x in args.bench_regimes.split(",")
                                        if x.strip()}),
                     "rounds": args.bench_rounds, "tol": args.regress_tol,
                     "env_cmd": args.bench_env_cmd,
                     "env_key": args.bench_env_key}
        if not bench_cfg["regimes"]:
            raise SystemExit("--bench-regimes requires at least one element count")
    advance, finish, chain, verdict_sha, _stage, bench_runner = _optchain_runners(
        work_dir, store, args.host, args.remote_python, args.remote_src, bench_cfg,
        getattr(args, "target", None), getattr(args, "opt_binary", None))
    bench_check = None
    if bench_cfg:
        def bench_check(step, candidate_text):
            meas = bench_runner(step, candidate_text)
            if not meas.get("ok"):
                return {"verdict": "error", "error": meas.get("error", "bench failed")}
            ratios = {n: meas["regimes"][n]["cand"]["median"] /
                         meas["regimes"][n]["stock"]["median"]
                      for n in meas["regimes"]}
            verdict = ("hold" if all(r >= 1.0 - bench_cfg["tol"] for r in ratios.values())
                       else "regress")
            return {"verdict": verdict, "ratios": ratios,
                    "regimes": meas["regimes"], "tol": bench_cfg["tol"]}
    total = len(chain["steps"])
    if boundaries[0] < 1 or boundaries[-1] > total:
        raise SystemExit(f"boundaries must be within 1..{total}")
    unreplayable = [m["index"] for m in chain["steps"] if m.get("unreplayable")]
    if unreplayable and boundaries[0] <= max(unreplayable):
        raise SystemExit(
            f"edit boundaries must lie after unreplayable pass step "
            f"{max(unreplayable)} ({next(m['arg'] for m in chain['steps'] if m['index'] == max(unreplayable))}); "
            f"candidates cannot be verified across it")

    try:
        lineage = store.read_any("optchain/lineage.mlir").decode(errors="replace")
        prev = store.read_any("optchain/lineage-step")
    except KeyError:
        lineage = store.read_any("optchain/step-000.mlir").decode(errors="replace")
        prev = 0
    inputs = work_dir / "inputs"
    inputs.mkdir(exist_ok=True)

    limits = agent.Limits(max_turns=args.max_turns, per_call_timeout_s=args.per_call_timeout_s,
                          session_budget_s=args.session_budget_s,
                          max_output_tokens=args.max_output_tokens,
                          compile_timeout_s=COMPILE_TIMEOUT_S, run_timeout_s=RUN_TIMEOUT_S,
                          max_compile_rounds=args.max_compile_rounds)
    cfg = agent.load_provider_config(args.opencode_config, args.provider)
    client = agent.ChatClient(cfg["base_url"], cfg["api_key"], args.model, limits)

    gss_idx = next((m["index"] for m in chain["steps"]
                    if "gss" in m["arg"] or "graph-sync" in m["arg"]), None)
    accepted_edits = []
    bench_ledger = []
    bench_by_step = {}
    for step in boundaries:
        advanced, failed = advance(prev, step, lineage, reanchor=not accepted_edits)
        if failed is not None:
            print(f"[aof] step {step}: lineage advance FAILED at {failed.get('failed_at')} "
                  f"({failed.get('arg')}): {str(failed.get('error'))[:160]}")
            return 1
        (inputs / "optchain-candidate.mlir").write_text(advanced)
        pass_name = next(m["arg"] for m in chain["steps"] if m["index"] == step)
        session_case = {**case_meta, "stage": "optchain", "pass_boundary": pass_name,
                        "chain_step": step, "sequential": True,
                        "note": "verified accumulated edits: "
                                + (", ".join(accepted_edits) or "none")}
        if bench_cfg:
            session_case["protected_regimes"] = bench_cfg["regimes"]
            session_case["bench_ledger"] = list(bench_ledger)  # snapshot per session
        if getattr(args, "avoid", None):
            session_case["avoid"] = args.avoid
        # the patch the current candidate came from, when the agent submitted
        # a candidate.patch instead of editing candidate.mlir ("materialized"
        # tracks our own last apply so a revised patch still wins over the
        # stale materialization)
        patch_state = {"text": None, "materialized": None}
        def compile_check(candidate_path: Path, step=step, base=advanced):
            patch_path = candidate_path.parent / "candidate.patch"
            current = candidate_path.read_text()
            if patch_path.is_file() and current in (base, patch_state["materialized"]):
                # candidate.mlir was left as supplied: apply the agent's diff
                # to the boundary's advanced state; a directly edited
                # candidate.mlir wins over a patch when both are submitted
                patch_text = patch_path.read_text()
                result, apply_error = patching.apply_unified_diff(base, patch_text)
                if result is None:
                    patch_state["text"] = None
                    patch_state["materialized"] = None
                    error = f"the patch did not apply: {apply_error}"
                    print(f"  [verify] step {step}: FAIL — {error[:150]}")
                    return False, error
                candidate_path.write_text(result)
                patch_state["text"] = patch_text
                patch_state["materialized"] = result
            else:
                patch_state["text"] = None
                patch_state["materialized"] = None
            verdict = finish(step, candidate_path.read_text())
            ok = verdict["verdict"] in ("identity", "divergent")
            if ok:
                error = f"compiles; object {verdict.get('sha256', '')[:16]} (stock {verdict_sha[:16]})"
                if gss_idx is not None and step >= gss_idx:
                    sg = optchain.sync_gate(advanced, candidate_path.read_text())
                    bench_by_step.setdefault(step, {})["sync_gate"] = sg
                    if sg["verdict"] == "stall":
                        ok = False
                        error = ("SYNCHRONIZATION GATE: the edit can stall the device "
                                 "(orphaned wait: " + str(sg["orphans"][:2]) + ") — "
                                 "fix the edit so every wait keeps its set, or withdraw")
                    elif sg["verdict"] == "removed":
                        ok = False
                        error = ("SYNCHRONIZATION GATE: the edit removed synchronization "
                                 "operations (" + str(sg["removed"][:2]) + ") — restore them "
                                 "or withdraw; removals break device clearance")
                    elif sg["verdict"] == "coupled":
                        error += ("; sync gate coupled-removal allowed (guarded ops also "
                                  "removed: " + str(sg["coupled"][:1]) + ") — validate the "
                                  "replacement dataflow on device")
                    else:
                        error += "; sync gate hold"
                if bench_check is not None:
                    b = bench_check(step, candidate_path.read_text())
                    bench_by_step[step] = b
                    if b["verdict"] == "hold":
                        error += "; bench hold: " + _ratios_text(b["ratios"])
                    elif b["verdict"] == "regress":
                        ok = False
                        error = (error + "; but REGRESSED the protected regimes: "
                                 + _ratios_text(b["ratios"])
                                 + f" (tolerance {b['tol']:.2f}) — revise the edit so it "
                                   "holds these regimes, or withdraw")
                    else:
                        ok = False
                        error = error + "; bench failed: " + b.get("error", "?")[:120]
            else:
                error = verdict.get("error") or verdict.get("log") or "compilation failed"
            print(f"  [verify] step {step}: {'OK' if ok else 'FAIL'} — {error[:150]}")
            return ok, error
        agent.run_edit_session(work_dir, client, limits, session_case, compile_check,
                               stage="optchain")
        summary = json.loads((work_dir / "agent" / "agent-report.json").read_text())
        accepted = bool(summary.get("has_candidate"))
        with store.transaction(f"optchain/sequence/s{step:03d}", carry=OPTCHAIN_CARRY) as tx:
            tx.put("case", case_meta)
            if step in bench_by_step:
                tx.put("bench", bench_by_step[step])
            if accepted:
                for meta in chain["steps"]:
                    if meta["index"] == step:
                        meta["status"] = "edited"
                tx.put("optchain/chain", chain)
                candidate_text = (work_dir / "agent" / "candidate.mlir").read_text()
                _store_bytes(tx, "optchain/lineage.mlir", candidate_text.encode(), work_dir)
                _store_bytes(tx, f"optchain/sequence/s{step:03d}.mlir",
                             candidate_text.encode(), work_dir)
                accepted_edits.append(f"s{step} {pass_name}")
                if step in bench_by_step and bench_by_step[step].get("ratios"):
                    bench_ledger.append({"step": step, "pass": pass_name,
                                         "ratios": bench_by_step[step]["ratios"],
                                         "verdict": "hold"})
            else:
                _store_bytes(tx, "optchain/lineage.mlir", advanced.encode(), work_dir)
            if patch_state["text"] is not None:
                _store_bytes(tx, f"optchain/sequence/s{step:03d}.patch",
                             patch_state["text"].encode(), work_dir)
            tx.put("optchain/lineage-step", step)
            entry = {
                "step": step, "pass": pass_name, "accepted": accepted,
                "turns": summary.get("turns_used"), "wall_s": summary.get("wall_s"),
                "proposal": summary.get("proposal"),
                "compile_attempts": [a.get("ok") for a in summary.get("compile_attempts", [])],
                "no_proposal_reason": (summary.get("no_proposal_reason") or "")[:220],
                "changed_operations": (summary.get("changed_operations") or "")[:220],
                "last_error": (summary.get("compile_attempts") or [{}])[-1].get("error", "")[-220:],
            }
            if step in bench_by_step:
                entry["bench"] = bench_by_step[step]
            tx.put(f"optchain/sequence/s{step:03d}.json", entry)
            transcript = work_dir / "agent" / "transcript.jsonl"
            if transcript.is_file():
                tx.file(f"optchain/sequence/s{step:03d}-transcript.jsonl", transcript)
        print(f"[aof] step {step} ({pass_name}): "
              f"{'ACCEPTED (verified)' if accepted else 'rejected / no candidate'} "
              f"turns={summary.get('turns_used')}")
        lineage = (work_dir / "agent" / "candidate.mlir").read_text() if accepted else advanced
        prev = step

    verdict = finish(prev, lineage)
    with store.transaction("optchain/sequence-finish", carry=OPTCHAIN_CARRY) as tx:
        tx.put("case", case_meta)
        tx.put("optchain/final-verdict", verdict)
        snapshot = Path(verdict.get("snapshot", ""))
        if snapshot.is_file():
            tx.file("optchain/final-snapshot.mlir", snapshot)
    detail = verdict.get("error") or verdict.get("sha256", "")[:16]
    print(f"[aof] final object: {verdict['verdict']} ({detail})")
    return 0 if verdict["verdict"] in ("identity", "divergent") else 1


def _optchain_lineage_step(store: CheckpointStore) -> int:
    try:
        return store.read_any("optchain/lineage-step")
    except KeyError:
        return 0


def _optchain_ledger(store: CheckpointStore) -> list[dict]:
    """The sequence's per-boundary ledger entries in boundary order; accepted
    entries carry their candidate text as mlir (the lineage_prefixes input).
    Carried entries re-appear in every later checkpoint, hence the dedup."""
    found = {}
    for checkpoint in store.history():
        for name in store.keys(checkpoint.id):
            if name.startswith("optchain/sequence/s") and name.endswith(".json"):
                found[name] = store.read(checkpoint.id, name)
    entries = []
    for entry in sorted(found.values(), key=lambda e: e["step"]):
        if entry.get("accepted"):
            candidate = store.read_any(f"optchain/sequence/s{entry['step']:03d}.mlir")
            entry = {**entry, "mlir": candidate.decode(errors="replace")}
        entries.append(entry)
    return entries


def _attribute_bench_runner(work_dir: Path, host: str | None, remote_python: str,
                            remote_src: str, env_cmd: str | None, stage: str | None):
    """runner(script) transport for bench_nway's device script: without --host
    the script runs on this host; --host stages it into the sequence work area
    and runs it over ssh with the CANN env sourced (the same transport the
    sequence's bench closure uses)."""
    seq_dir = work_dir / "optchain-sequence"

    def runner(script):
        path = seq_dir / "bench-nway.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(script)
        if host is None:
            proc = subprocess.run([sys.executable, str(path)], capture_output=True,
                                  text=True, timeout=3600)
            return proc.stdout
        env_prefix = (f"source {env_cmd} >/dev/null 2>&1; " if env_cmd else "")
        subprocess.run(["rsync", "-qz", str(path),
                        f"{host}:aof-sequence/{work_dir.name}/bench-nway.py"],
                       check=True, capture_output=True, timeout=1800)
        remote_cmd = (f"bash -ic '{env_prefix}export PYTHONPATH={remote_src}; "
                      f"{remote_python} {stage}/bench-nway.py'")
        proc = subprocess.run(["ssh", host, remote_cmd], capture_output=True,
                              text=True, timeout=3600)
        return proc.stdout

    return runner


def _prefix_object_bytes(work_dir: Path, verdict: dict, host: str | None,
                         stage: str | None, label: str) -> bytes:
    """The finished prefix object: local mode reads it next to the finish
    snapshot; --host mode fetches the staged finish.o (every finish overwrites
    it, so each prefix is captured right after its own finish)."""
    if stage is None:
        return (Path(verdict["snapshot"]).parent / "finish.o").read_bytes()
    local = work_dir / "optchain-sequence" / f"attr-{label}.npubin"
    local.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["scp", "-q", f"{host}:aof-sequence/{work_dir.name}/finish.o",
                    str(local)], check=True, capture_output=True, timeout=1800)
    return local.read_bytes()


def do_optchain_attribute(args, store: CheckpointStore) -> int:
    work_dir = args.work_dir.resolve()
    case_meta = json.loads((work_dir / "case.json").read_text())
    if case_meta.get("prepare_failed"):
        raise SystemExit(f"prepare failed ({case_meta['prepare_failed']}); optchain unavailable")
    if not _optchain_chain_present(store):
        raise SystemExit("no captured chain in this work dir; run optchain-capture first")
    chain = store.read_any("optchain/chain")
    prefixes = attribution.lineage_prefixes(chain, _optchain_ledger(store))
    print(f"[aof] attribute: {len(prefixes)} prefixes "
          f"(stock + {len(prefixes) - 1} accepted edits), "
          f"hivmc entry at step {chain['snapshot_step']}")
    # staging config for _optchain_runners's --host branch (fixture + stock
    # rsync); the N-way bench itself consumes {fixture, kernel} + its own
    # rounds/env params
    bench_cfg = {"regimes": [args.aof_m], "rounds": args.rounds,
                 "env_cmd": args.bench_env_cmd, "env_key": "AOF_M"}
    advance, finish, _chain, _stock_sha, stage, _bench = _optchain_runners(
        work_dir, store, args.host, args.remote_python, args.remote_src, bench_cfg,
        args.target, args.opt_binary)
    fixture = Path(case_meta["user_file"])
    bench_nway_cfg = {"kernel": case_meta["kernel_name"],
                      "fixture": (str(fixture) if stage is None
                                  else f"{stage}/{fixture.name}")}
    bench_runner = _attribute_bench_runner(work_dir, args.host, args.remote_python,
                                           args.remote_src, args.bench_env_cmd, stage)
    snap = chain["snapshot_step"]
    variants = []
    verdicts = {}
    for prefix in prefixes:
        state = prefix["state"]
        if prefix["advance_from"] is not None:
            # stock (advance_from 0) re-anchors on the oracle states exactly
            # like the sequence's unedited base lineage; edited prefixes must
            # chain pass outputs or the re-anchor would discard their edits
            advanced, failed = advance(prefix["advance_from"], snap, state,
                                       reanchor=prefix["advance_from"] == 0)
            if failed is not None:
                print(f"[aof] prefix {prefix['label']}: advance FAILED at "
                      f"{failed.get('failed_at')} ({failed.get('arg')}): "
                      f"{str(failed.get('error'))[:160]}")
                return 1
            state = advanced
        verdict = finish(snap, state)
        if verdict["verdict"] not in ("identity", "divergent"):
            print(f"[aof] prefix {prefix['label']}: finish FAILED "
                  f"({verdict.get('error') or verdict.get('verdict')})")
            return 1
        verdicts[prefix["label"]] = verdict
        variants.append((prefix["label"],
                         _prefix_object_bytes(work_dir, verdict, args.host, stage,
                                              prefix["label"])))
    bench_env = {"AOF_M": str(args.aof_m)}
    if getattr(args, "npu", None):
        bench_env["ASCEND_RT_VISIBLE_DEVICES"] = str(args.npu)
    result = attribution.bench_nway(bench_nway_cfg, variants, args.rounds,
                                    bench_env, bench_runner)
    if not result.get("ok"):
        print(f"[aof] attribute bench FAILED: {result.get('error')}")
        return 1
    stock_median = result["variants"]["stock"]["median"]
    rows = []
    for label, _obj in variants:
        measured = result["variants"][label]
        rows.append({
            "label": label,
            "object_sha256": verdicts[label]["sha256"],
            "samples": measured["all"],
            "median": measured["median"],
            "delta_vs_stock": measured["median"] - stock_median,
            "ratio": measured["median"] / stock_median,
        })
    report = {"prefixes": rows, "rounds": args.rounds, "aof_m": args.aof_m,
              "created": datetime.now().isoformat(timespec="seconds")}
    with store.transaction("optchain/attribute", carry=OPTCHAIN_CARRY) as tx:
        tx.put("case", case_meta)
        tx.put("optchain/attribute.json", report)
    print(f"[aof] attribution table (rounds={args.rounds}, aof_m={args.aof_m}):")
    print("  prefix  object            median(ms)  delta_vs_stock  ratio")
    for row in rows:
        print(f"  {row['label']:<7} {row['object_sha256'][:16]}  "
              f"{row['median']:>10.4f}  {row['delta_vs_stock']:>+13.4f}  "
              f"{row['ratio']:.3f}x")
    print(f"[aof] attribute stored: optchain/attribute.json "
          f"(checkpoint {tx.checkpoint.id})")
    return 0


def _optchain_chain_present(store: CheckpointStore) -> bool:
    try:
        store.read_any("optchain/chain")
        return True
    except KeyError:
        return False


def do_optchain_status(args, store: CheckpointStore) -> int:
    chain = store.read_any("optchain/chain")
    print(optchain.status_table(chain))
    for meta in chain["steps"]:
        try:
            verdict = store.read_any(f"optchain/step-{meta['index']:03d}.validate")
        except KeyError:
            continue
        detail = verdict.get("error") or verdict.get("sha256", "")[:16]
        print(f"  validate[{meta['index']}]: {verdict['verdict']} {detail}")
    try:
        lineage_step = store.read_any("optchain/lineage-step")
        print(f"\nsequential lineage at step {lineage_step}:")
        for checkpoint in store.history():
            for name in store.keys(checkpoint.id):
                if not (name.startswith("optchain/sequence/s") and name.endswith(".json")):
                    continue
                entry = store.read(checkpoint.id, name)
                attempts = "".join("+" if a else "x" for a in entry.get("compile_attempts", []))
                claim = (entry.get("changed_operations") or entry.get("no_proposal_reason") or "")[:70]
                print(f"  s{entry['step']:>3} {'ACCEPTED' if entry['accepted'] else 'rejected ':9} "
                      f"[{attempts or '-':6}] {claim}")
        try:
            fv = store.read_any("optchain/final-verdict")
            print(f"  final object: {fv['verdict']} {fv.get('sha256', '')[:16]}")
        except KeyError:
            pass
    except KeyError:
        pass
    return 0


def do_optchain_validate(args, store: CheckpointStore) -> int:
    work_dir = args.work_dir.resolve()
    _, _, opt_bin, hivmc_cmd, verdict_sha = _optchain_context(work_dir, store)
    chain = store.read_any("optchain/chain")
    total = len(chain["steps"])
    if args.all:
        targets = list(range(total + 1))
    elif args.step is not None:
        if args.step < 0 or args.step > total:
            raise SystemExit(f"step {args.step} out of range (0..{total})")
        targets = [args.step]
    else:
        targets = [0]
    verdicts = {}
    with store.transaction("optchain/validate", carry=OPTCHAIN_CARRY) as tx:
        for step in targets:
            verdict = optchain.validate_step(work_dir, store, step, opt_bin=opt_bin,
                                             hivmc_cmd=hivmc_cmd, stock_sha256=verdict_sha)
            verdicts[step] = verdict
            tx.put(f"optchain/step-{step:03d}.validate", verdict)
            detail = verdict.get("error") or verdict.get("sha256", "")[:16]
            print(f"[aof] step {step}: {verdict['verdict']} ({detail})")
    bad = [s for s, v in verdicts.items() if v["verdict"] == "invalid"]
    if bad:
        print(f"[aof] INVALID steps: {bad}")
        return 1
    return 0


RESET_PREFIXES = ("optchain/lineage.mlir", "optchain/lineage-step",
                  "optchain/final-verdict", "optchain/final-snapshot.mlir",
                  "optchain/sequence/", "bench")


def do_optchain_reset(args, store: CheckpointStore) -> int:
    """Clear the sequential-lineage state via tombstones so a fresh sequence
    starts from step 0; earlier checkpoints remain fully inspectable."""
    work_dir = args.work_dir.resolve()
    latest = store.history()[-1].id
    doomed = [name for name in store.keys(latest)
              if name.startswith(RESET_PREFIXES) or name in RESET_PREFIXES]
    if not doomed:
        print("[aof] nothing to reset (no sequential lineage in this work dir)")
        return 0
    case_meta = json.loads((work_dir / "case.json").read_text())
    with store.transaction("optchain/reset", carry=OPTCHAIN_CARRY) as tx:
        tx.put("case", case_meta)
        for name in doomed:
            tx.delete(name)
    print(f"[aof] reset: {len(doomed)} entries tombstoned (checkpoint {tx.checkpoint.id})")
    return 0


def do_optchain_edit(args, store: CheckpointStore) -> int:
    work_dir = args.work_dir.resolve()
    _, _, opt_bin, hivmc_cmd, verdict_sha = _optchain_context(work_dir, store)
    chain = store.read_any("optchain/chain")
    total = len(chain["steps"])
    if args.step < 1 or args.step > total:
        raise SystemExit(f"step {args.step} out of range (1..{total}); step 0 is the "
                         "chain input — edit it through the ttadapter stage instead")
    if not args.file.is_file():
        raise SystemExit(f"no such file: {args.file}")
    edited = args.file.read_bytes()
    case_meta = json.loads((work_dir / "case.json").read_text())
    with store.transaction("optchain/edit", carry=OPTCHAIN_CARRY) as tx:
        tx.put("case", case_meta)
        tx.file(f"optchain/step-{args.step:03d}.mlir", args.file)
        tx.put(f"optchain/step-{args.step:03d}.edit", {
            "source": "agent",
            "sha256": hashlib.sha256(edited).hexdigest(),
        })
        for meta in chain["steps"]:
            if meta["index"] == args.step:
                meta["status"] = "edited"
        tx.put("optchain/chain", chain)
    print(f"[aof] step {args.step} ({chain['steps'][args.step - 1]['arg']}): "
          f"agent edit installed")
    verdict = optchain.validate_step(work_dir, store, args.step, opt_bin=opt_bin,
                                     hivmc_cmd=hivmc_cmd, stock_sha256=verdict_sha)
    if verdict["verdict"] == "invalid":
        # the acceptance criterion failed: roll the step back to the genuine state
        genuine_bytes = store.read_any(f"optchain/step-{args.step:03d}.genuine.mlir")
        verdict["rolled_back"] = True
        with store.transaction("optchain/edit-rollback", carry=OPTCHAIN_CARRY) as tx:
            tx.put("case", case_meta)
            _store_bytes(tx, f"optchain/step-{args.step:03d}.mlir", genuine_bytes, work_dir)
            for meta in chain["steps"]:
                if meta["index"] == args.step:
                    meta["status"] = "accepted"
            tx.put("optchain/chain", chain)
        print(f"[aof] step {args.step}: finish FAILED — edit rolled back to the genuine state")
    with store.transaction("optchain/validate", carry=OPTCHAIN_CARRY) as tx:
        tx.put("case", case_meta)
        tx.put(f"optchain/step-{args.step:03d}.validate", verdict)
    detail = verdict.get("error") or verdict.get("sha256", "")[:16]
    print(f"[aof] step {args.step}: {verdict['verdict']} ({detail})")
    return 0 if verdict["verdict"] != "invalid" else 1


def do_optchain_accept(args, store: CheckpointStore) -> int:
    work_dir = args.work_dir.resolve()
    chain = store.read_any("optchain/chain")
    total = len(chain["steps"])
    if args.step < 1 or args.step > total:
        raise SystemExit(f"step {args.step} out of range (1..{total})")
    case_meta = json.loads((work_dir / "case.json").read_text())
    meta = next(m for m in chain["steps"] if m["index"] == args.step)
    with store.transaction("optchain/accept", carry=OPTCHAIN_CARRY) as tx:
        tx.put("case", case_meta)
        if args.review:
            meta["status"] = "review"
            action = "flagged for agent review"
        else:
            genuine_bytes = store.read_any(f"optchain/step-{args.step:03d}.genuine.mlir")
            _store_bytes(tx, f"optchain/step-{args.step:03d}.mlir", genuine_bytes,
                         work_dir)
            meta["status"] = "accepted"
            action = "accepted as-is (genuine state restored)"
        tx.put("optchain/chain", chain)
    print(f"[aof] step {args.step} ({meta['arg']}): {action}")
    return 0


def _store_bytes(tx, name: str, data: bytes, work_dir: Path):
    """Store raw bytes as a file entry (the Transaction API reads from paths)."""
    tmp = work_dir / ".optchain-restore.tmp"
    tmp.write_bytes(data)
    try:
        tx.file(name, tmp)
    finally:
        tmp.unlink(missing_ok=True)


def write_report(
    report_path, variant, case_meta, versions, compile_input, ir_sha256, binary,
    compile_duration, injection, validation, stock_run, validation_run, agent_summary_, diff, compiler_cmd,
    stage_info=None, bench=None,
):
    kernel_name = case_meta["kernel_name"]
    lines = [
        f"# Round-trip report ({variant})",
        "",
        f"- user file: `{case_meta['user_file']}`",
        f"- kernel: `{kernel_name}`",
        f"- stage: {stage_info['stage'] if stage_info else 'ttadapter'}",
        f"- generated: {datetime.now().isoformat(timespec='seconds')}",
        f"- triton: `{versions.get('triton', 'unknown')}` "
        f"torch: `{versions.get('torch', 'unknown')}` "
        f"torch_npu: `{versions.get('torch_npu', 'unknown')}`",
        f"- compile input: `{compile_input}`",
        f"- IR SHA-256: `{ir_sha256}`",
        "",
        "## Captured compiler command (verbatim from TRITON_DEBUG output)",
        "",
        "```sh",
        shlex.join(compiler_cmd),
        "```",
        "",
    ]
    if stage_info and stage_info.get("identity"):
        identity = stage_info["identity"]
        lines.append(f"- hivm-identity: {identity.get('status', 'unknown')} `{identity.get('sha256', '')}`")
        lines.append("")
    if injection:
        lines += [
            f"- cache npubin: `{injection.npubin}`",
            f"- baseline sha256: `{injection.baseline_sha256[:16]}…`",
            f"- injected sha256: `{injection.injected_sha256[:16]}…`",
        ]
    else:
        lines.append("Injection skipped because the stock run did not establish a usable cache entry.")
    lines += [
        "",
        "## Evaluation runs",
        "",
    ]
    if stock_run is None:
        lines.append("- device runs skipped: compile-only evaluation (verbatim-only device policy)")
    else:
        lines.append(f"- stock run: exit {stock_run.returncode}, duration {stock_run.duration_s:.1f}s")
    if validation_run:
        lines.append(f"- injected run: exit {validation_run.returncode}, duration {validation_run.duration_s:.1f}s")
    lines.append(f"- verdict: **{validation.verdict}**")
    for key, value in validation.details.items():
        lines.append(f"- {key}: {value}")
    if bench:
        lines += [
            "",
            "## Kernel benchmark (AOF_BENCH, warmup 5 + 30 timed iterations)",
            "",
        ]
        for entry in bench:
            if entry["speedup"] is not None:
                lines.append(
                    f"- {entry['label']}" + (f" (n={entry['n']})" if entry["n"] else "") +
                    f": stock {entry['stock_ms']} ms/iter vs candidate {entry['candidate_ms']} ms/iter "
                    f"→ **x{entry['speedup']}**")
            else:
                lines.append(f"- {entry['label']}: no AOF_BENCH timing captured")
    if agent_summary_ is not None:
        s = agent_summary_
        lines += [
            "",
            "## Agent editing session",
            "",
            f"- model: `{s['model']}`",
            f"- turns: {s['turns_used']} (tool calls: {s['tool_calls']}), "
            f"tokens in/out: {s['input_tokens']}/{s['output_tokens']}, wall: {s['wall_s']}s",
            f"- proposal: {s['proposal']}, file changed: {s['file_changed']}",
            f"- inconsistencies: {s['inconsistencies'] or 'none'}",
            f"- failure: {s['failure'] or 'none'}",
            f"- changed operations: {s['changed_operations'] or 'n/a'}",
            f"- predicted benefit: {s['expected_benefit'] or 'n/a'}",
            f"- validity facts: {s['validity_facts'] or 'n/a'}",
            f"- no-proposal reason: {s['no_proposal_reason'] or 'n/a'}",
            "",
            "### Evaluated IR diff",
            "",
            "```diff",
            diff.rstrip("\n"),
            "```",
            "",
            "The predicted benefit above is the agent's claim; the measured outcome is the "
            "validation verdict and duration in this report. Equal or slower timings are "
            "acceptable results for this prototype.",
        ]
    lines.append("")
    draft = binary.parent / "report.tmp"
    draft.write_text("\n".join(lines))
    draft.replace(report_path)


def do_inspect(store: CheckpointStore, revision: int | None) -> int:
    if not store.path.is_file():
        raise SystemExit(f"no checkpoint database at {store.path}")
    history = store.history()
    if not history:
        raise SystemExit("no committed checkpoints")
    if revision is None:
        selected = history[-1]
        print("Checkpoint history")
        for checkpoint in history:
            print(f"  {checkpoint.id}  {checkpoint.label!r}")
        print()
    else:
        selected = next((checkpoint for checkpoint in history if checkpoint.id == revision), None)
        if selected is None:
            raise SystemExit(f"checkpoint {revision} does not exist")

    print(f"Checkpoint {selected.id}  {selected.label!r}")
    print(f"Parent: {selected.parent if selected.parent is not None else 'none'}")
    changes = store.diff(selected.id)
    for change, names in changes.items():
        print(f"{change.capitalize()} ({len(names)})")
        for name in names:
            print(f"  {name!r}")
    return 0


def main(argv=None):
    args = parse_args(argv)
    if args.command in ("pack", "unpack"):
        if args.command == "pack":
            archive.pack(args.work_dir, args.archive, args.fixture_root)
            print(f"[aof] archive: {args.archive}")
        else:
            archive.unpack(args.archive, args.work_dir,
                           checkpoint=args.checkpoint, everything=args.all)
            print(f"[aof] restored work directory: {args.work_dir}")
        return 0
    if args.command == "fork":
        return do_fork(args)
    if args.command == "accept":
        return do_accept(args, CheckpointStore(args.work_dir.resolve() / "checkpoints.sqlite3"))
    if args.command in ("prepare", "roundtrip"):
        args.work_dir = resolve_work_dir(args)
    store = CheckpointStore(args.work_dir / "checkpoints.sqlite3")
    if args.command == "inspect":
        return do_inspect(store, args.checkpoint)
    if args.command == "stage":
        return do_stage(args, store)
    if args.command == "optchain-capture":
        return do_optchain_capture(args, store)
    if args.command == "optchain-status":
        return do_optchain_status(args, store)
    if args.command == "optchain-validate":
        return do_optchain_validate(args, store)
    if args.command == "optchain-reset":
        return do_optchain_reset(args, CheckpointStore(args.work_dir.resolve() / "checkpoints.sqlite3"))
    if args.command == "optchain-edit":
        return do_optchain_edit(args, store)
    if args.command == "optchain-accept":
        return do_optchain_accept(args, store)
    if args.command == "optchain-sequence":
        return do_optchain_sequence(args, store)
    if args.command == "optchain-attribute":
        return do_optchain_attribute(args, store)
    if args.command in ("prepare", "roundtrip"):
        with store.transaction("prepare", fresh=True) as tx:
            status = do_prepare(args, args.work_dir, tx)
        print(f"[aof] prepare checkpoint: {tx.checkpoint.id}")
        if status != 0:
            return status  # keep partial artifacts inspectable; no cleanup
        if args.command == "prepare":
            cleanup_work_dir(args.work_dir)
            return 0
        args.candidate_from_agent = False
    if args.command == "edit":
        with store.transaction("edit", carry=CARRY_EDIT) as tx:
            status = do_edit(args, tx, store)
    else:
        variant = "candidate" if (args.candidate_from_agent or args.candidate_from_optchain) else "baseline"
        with store.transaction(f"evaluate/{variant}", carry=CARRY_EVAL) as tx:
            status = do_evaluate(args, tx, store)
    print(f"[aof] {tx.checkpoint.label} checkpoint: {tx.checkpoint.id}")
    cleanup_work_dir(args.work_dir)
    return status


CARRY_EDIT = ("case", "inputs/", "agent/", "prepare/")
CARRY_EVAL = CARRY_EDIT + ("run-baseline/", "evaluate/")
OPTCHAIN_CARRY = ("case", "prepare/", "inputs/", "optchain/")

KEEP_AFTER_PHASE = (
    "checkpoints.sqlite3", "case.json", "continuation.json",
    "inputs", "prepare", "run-baseline", "agent", "fixture",
)


def cleanup_work_dir(work_dir: Path):
    """Remove temp trees; the committed checkpoint carries everything durable."""
    work_dir = Path(work_dir).resolve()
    if not work_dir.is_dir():
        return
    for entry in work_dir.iterdir():
        if entry.name in KEEP_AFTER_PHASE or entry.name.startswith("report-") and entry.suffix == ".md":
            if entry.name == "agent":
                smoke = entry / "smoke"
                if smoke.is_dir():
                    shutil.rmtree(smoke)
                for stale in entry.glob("smoke-*"):
                    shutil.rmtree(stale, ignore_errors=True)
            continue
        if entry.is_dir():
            shutil.rmtree(entry, ignore_errors=True)
        else:
            entry.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
