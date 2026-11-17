import argparse
import hashlib
import json
import shlex
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from tempfile import mkdtemp

from . import agent, archive, roundtrip, triton_archive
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

    common(sub.add_parser("roundtrip", help="prepare + evaluate without agent editing"))
    common(sub.add_parser("prepare", help="baseline run + capture only"))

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
    p_eval.add_argument("--force", action="store_true")

    p_pack = sub.add_parser("pack", help="export a checkpoint history as a portable .aof ZIP")
    p_pack.add_argument("work_dir", type=Path)
    p_pack.add_argument("archive", type=Path)
    content = p_pack.add_mutually_exclusive_group()
    content.add_argument("--fixture-root", type=Path, help="include this fixture tree and its local dependencies")
    content.add_argument("--store-only", action="store_true", help="transfer only the committed records and artifacts")
    p_unpack = sub.add_parser("unpack", help="restore an .aof experiment into a new or empty directory")
    p_unpack.add_argument("archive", type=Path)
    p_unpack.add_argument("work_dir", type=Path)

    args = parser.parse_args(argv)
    if args.command in ("roundtrip", "prepare"):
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


def do_prepare(args, work_dir: Path, tx: Transaction):
    print(f"[aof] work dir: {work_dir}")
    print(f"[aof] kernel: {args.kernel}")
    print("[aof] phase 1/2: baseline run (captures TRITON_DEBUG output)")
    baseline = roundtrip.run_user_file(args.user_file, work_dir, "baseline", fixture_env=args.fixture_env)
    print(f"[aof]   exit={baseline.returncode} duration={baseline.duration_s:.1f}s")
    print("[aof] phase 2/2: capture dump dir, compiler command, cache npubin")
    capture_ = roundtrip.capture(work_dir, baseline.stdout, args.kernel)
    print(f"[aof]   dump dir: {capture_.dump_dir}")
    print(f"[aof]   npubin: {capture_.npubin}")

    inputs_dir = work_dir / "inputs"
    inputs_dir.mkdir(parents=True, exist_ok=True)
    saved_temp = inputs_dir / "kernel.ttadapter.mlir"
    shutil.copy2(capture_.ttadapter, saved_temp)
    print(f"[aof]   saved temp: {saved_temp}")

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
    tx.file("prepare/kernel.npubin", capture_.npubin)
    for name in ("stdout.txt", "stderr.txt", "exit.txt"):
        tx.file(f"run-baseline/{name}", work_dir / "run-baseline" / name)


def agent_summary(work_dir: Path) -> dict | None:
    path = work_dir / "agent" / "agent-report.json"
    if path.is_file():
        return json.loads(path.read_text())
    return None


def make_smoke_check(args, limits) -> object | None:
    if not args.smoke_compiler and not args.smoke_host:
        return None
    work_dir = args.work_dir.resolve()
    store = CheckpointStore(work_dir / "checkpoints.sqlite3")
    captured_cmd = list(store.read(store.history()[0].id, "prepare/command"))

    if args.smoke_host:
        remote_home = subprocess.run(["ssh", args.smoke_host, "echo $HOME"],
                                     stdout=subprocess.PIPE, text=True, timeout=60).stdout.strip()
        stage = f"{remote_home}/aof-smoke/{work_dir.name}"

        def compile_check(candidate_path: Path) -> tuple[bool, str]:
            remote_cmd = list(captured_cmd)
            remote_cmd[1] = f"{stage}/candidate.mlir"
            for i, arg in enumerate(remote_cmd):
                if arg.startswith("--save-temps="):
                    remote_cmd[i] = f"--save-temps={stage}/save-temps"
            if "-o" in remote_cmd:
                remote_cmd[remote_cmd.index("-o") + 1] = f"{stage}/kernel.o"
            subprocess.run(["ssh", args.smoke_host, f"mkdir -p {stage}/save-temps"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
            push = subprocess.run(["rsync", "-a", str(candidate_path),
                                   f"{args.smoke_host}:{stage}/candidate.mlir"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                  text=True, timeout=120)
            if push.returncode != 0:
                return False, f"candidate transfer failed: {push.stderr}"
            proc = subprocess.run(
                ["ssh", args.smoke_host,
                 "bash -ic " + shlex.quote(shlex.join(remote_cmd) + " 2>&1")],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, timeout=limits.compile_timeout_s,
            )
            exists = subprocess.run(
                ["ssh", args.smoke_host, f"test -f {stage}/kernel.o && echo yes"],
                stdout=subprocess.PIPE, text=True, timeout=60,
            )
            ok = proc.returncode == 0 and exists.stdout.strip() == "yes"
            return ok, proc.stdout or proc.stderr

        return compile_check

    smoke_dir = work_dir / "agent" / "smoke"
    smoke_dir.mkdir(parents=True, exist_ok=True)

    def compile_check(candidate_path: Path) -> tuple[bool, str]:
        store = CheckpointStore(work_dir / "checkpoints.sqlite3")
        cmd = list(store.read(store.history()[0].id, "prepare/command"))
        cmd[0] = str(args.smoke_compiler)
        out = []
        i = 0
        while i < len(cmd):
            arg = cmd[i]
            if arg.startswith("--append-bisheng-options=") and args.smoke_libdevice:
                value = arg.split("=", 1)[1].split(" ", 1)
                if len(value) == 2:
                    out.append(f"--append-bisheng-options={value[0]} {args.smoke_libdevice}")
                else:
                    out.append(arg)
            elif i == 1:
                out.append(str(candidate_path))
            elif arg == "-o":
                out.extend(["-o", str(smoke_dir / "kernel.o")])
                i += 1
            elif arg.startswith("--save-temps="):
                out.append(f"--save-temps={smoke_dir / 'save-temps'}")
            else:
                out.append(arg)
            i += 1
        proc = subprocess.run(out, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True, timeout=limits.compile_timeout_s)
        ok = proc.returncode == 0 and (smoke_dir / "kernel.o").is_file()
        return ok, proc.stderr or proc.stdout

    return compile_check


def do_edit(args, tx: Transaction) -> int:
    work_dir = args.work_dir.resolve()
    case_meta = json.loads((work_dir / "case.json").read_text())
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
    compile_check = make_smoke_check(args, limits)
    if compile_check is not None:
        print(f"[aof] compile feedback enabled via {args.smoke_compiler}")
    print(f"[aof] agent model: {args.model} (provider {args.provider})")
    print(f"[aof] limits: {json.dumps(limits.as_dict())}")
    record = agent.run_edit_session(work_dir, client, limits, case_meta, compile_check)
    print(f"[aof] turns={record.turns_used} tool_calls={record.tool_calls} "
          f"tokens(in/out)={record.input_tokens}/{record.output_tokens} wall={record.wall_s:.1f}s")
    print(f"[aof] proposal={record.proposal} file_changed={record.file_changed}")
    if record.inconsistencies:
        print(f"[aof] INCONSISTENCIES: {record.inconsistencies}")
    if record.failure:
        print(f"[aof] FAILURE: {record.failure}")
    tx.put("case", case_meta)
    tx.file("inputs/kernel.ttadapter.mlir", work_dir / "inputs/kernel.ttadapter.mlir")
    for name in ("agent-report.json", "candidate.mlir", "changes.diff", "transcript.jsonl",
                 "references.md", "case.json"):
        tx.file(f"agent/{name}", work_dir / "agent" / name)
    return 1 if record.failure or record.inconsistencies else 0


def do_evaluate(args, tx: Transaction) -> int:
    work_dir = args.work_dir.resolve()
    case_meta = json.loads((work_dir / "case.json").read_text())
    kernel_name = case_meta["kernel_name"]

    baseline_stdout = (work_dir / "run-baseline" / "stdout.txt").read_text()
    binding_file = work_dir / "continuation.json"
    binding = json.loads(binding_file.read_text()) if binding_file.exists() else {}
    recorded_root = Path(binding.get("recorded_root") or case_meta.get("work_root") or work_dir)
    capture_ = roundtrip.capture(work_dir, baseline_stdout, kernel_name, recorded_root=recorded_root)

    original = work_dir / "inputs" / "kernel.ttadapter.mlir"
    summary = None
    variant = "candidate" if args.candidate_from_agent else "baseline"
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
        source = work_dir / "agent" / "candidate.mlir"
    else:
        source = original

    ir = source.read_bytes()
    ir_sha256 = hashlib.sha256(ir).hexdigest()
    if summary is not None and ir_sha256 != summary["candidate_sha256"]:
        raise SystemExit("candidate.mlir differs from the submitted IR hash; restore the submitted file or run `aof edit` again")
    diff = agent.ir_diff(original.read_bytes(), ir) if summary is not None else ""

    limits = default_limits()
    import time

    started = time.monotonic()
    artifacts_root = work_dir / "artifacts"
    artifacts_root.mkdir(exist_ok=True)
    artifacts_dir = Path(mkdtemp(prefix=f"{variant}-", dir=artifacts_root))
    compile_input = artifacts_dir / source.name
    compile_input.write_bytes(ir)
    command = capture_.compiler_cmd
    if binding:
        command = triton_archive.relocate_command(command, recorded_root, work_dir)
        if not Path(command[0]).is_file():
            command[0] = shutil.which(Path(command[0]).name) or command[0]
    patched = roundtrip.patch_compiler_cmd(
        command, compile_input, artifacts_dir / "kernel.o", artifacts_dir / "save-temps"
    )
    (artifacts_dir / "cmd.original.txt").write_text(shlex.join(capture_.compiler_cmd) + "\n")
    (artifacts_dir / "cmd.patched.txt").write_text(shlex.join(patched) + "\n")
    proc = subprocess.run(
        patched, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        timeout=limits.compile_timeout_s,
    )
    (artifacts_dir / "compile.stdout.txt").write_text(proc.stdout)
    (artifacts_dir / "compile.stderr.txt").write_text(proc.stderr)
    compile_duration = time.monotonic() - started
    prefix = f"evaluate/{variant}"
    if proc.returncode != 0:
        stderr_path = artifacts_dir / "compile.stderr.txt"
        tx.put(f"{prefix}/result", {
            "verdict": "COMPILE_FAIL",
            "input_sha256": ir_sha256,
            "command": patched,
            "capture_command": capture_.compiler_cmd,
            "agent": summary,
        })
        tx.file(f"{prefix}/input.mlir", compile_input)
        tx.file(f"{prefix}/compile.stderr.txt", stderr_path)
        tx.file(f"{prefix}/compile.stdout.txt", artifacts_dir / "compile.stdout.txt")
        failure_report = [
            f"# Round-trip report ({variant})",
            "",
            f"- kernel: `{kernel_name}`",
            f"- generated: {datetime.now().isoformat(timespec='seconds')}",
            f"- compile input: `{compile_input}`",
            f"- IR SHA-256: `{ir_sha256}`",
            "",
            f"## Compilation failed (exit {proc.returncode})",
            "",
            "```",
            proc.stderr[-2000:],
            "```",
        ]
        if diff:
            failure_report += ["", "## Evaluated IR diff", "", "```diff", diff.rstrip("\n"), "```"]
        (work_dir / f"report-{variant}.md").write_text("\n".join(failure_report) + "\n")
        print(f"[aof] verdict: COMPILE_FAIL")
        print(f"[aof] report: {work_dir / f'report-{variant}.md'}")
        return 1
    binary = artifacts_dir / "kernel.o"
    print(f"[aof] compiled {compile_input.name} -> {binary} ({binary.stat().st_size} bytes, "
          f"duration={compile_duration:.1f}s)")

    roundtrip.restore_stock(capture_.npubin)
    print("[aof] stock run (establishes the current environment's cache entry)")
    stock_run = roundtrip.run_user_file(
        work_dir / binding["fixture"] if binding else Path(case_meta["user_file"]),
        work_dir, f"stock-{variant}", timeout_s=limits.run_timeout_s,
        fixture_env=case_meta.get("fixture_env", {}),
    )
    npubin = roundtrip.npubin_for_run(work_dir, stock_run.stdout, kernel_name) or capture_.npubin
    injection = roundtrip.inject(npubin, binary)
    print(f"[aof] injected sha256 {injection.injected_sha256[:16]}… into {npubin}")

    print("[aof] validation run")
    validation_run = roundtrip.run_user_file(
        work_dir / binding["fixture"] if binding else Path(case_meta["user_file"]),
        work_dir, f"injected-{variant}", timeout_s=limits.run_timeout_s,
        fixture_env=case_meta.get("fixture_env", {}),
    )
    validation = roundtrip.validate(
        stock_run, validation_run, npubin, injection.injected_sha256
    )
    versions = toolchain_versions()
    report_path = work_dir / f"report-{variant}.md"
    write_report(
        report_path, variant, case_meta, versions, compile_input, ir_sha256, binary,
        compile_duration, injection, validation, stock_run, validation_run, summary, diff, capture_.compiler_cmd,
    )
    print(f"[aof] verdict: {validation.verdict}")
    print(f"[aof] report: {report_path}")
    tx.put("case", case_meta)
    tx.put(f"{prefix}/result", {
        "verdict": validation.verdict, "checks": validation.details, "toolchain": versions,
        "input_sha256": ir_sha256, "command": patched, "capture_command": capture_.compiler_cmd,
        "npubin_path": str(npubin), "agent": summary,
    })
    tx.file(f"{prefix}/input.mlir", compile_input)
    tx.file(f"{prefix}/kernel.o", binary)
    tx.file(f"{prefix}/stock.npubin", injection.backup)
    tx.file(f"{prefix}/report.md", report_path)
    tx.put(f"{prefix}/stock-run", {
        "stdout": stock_run.stdout, "stderr": stock_run.stderr, "exit": stock_run.returncode,
        "duration_s": stock_run.duration_s,
    })
    tx.put(f"{prefix}/validation", {
        "stdout": validation_run.stdout, "stderr": validation_run.stderr, "exit": validation_run.returncode,
    })
    return 0 if validation.verdict == "PASS" else 1


def write_report(
    report_path, variant, case_meta, versions, compile_input, ir_sha256, binary,
    compile_duration, injection, validation, stock_run, validation_run, agent_summary_, diff, compiler_cmd,
):
    kernel_name = case_meta["kernel_name"]
    lines = [
        f"# Round-trip report ({variant})",
        "",
        f"- user file: `{case_meta['user_file']}`",
        f"- kernel: `{kernel_name}`",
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
        f"- compiled binary: `{binary}` ({binary.stat().st_size} bytes, "
        f"sha256 `{roundtrip.sha256_of(binary)[:16]}…`, duration {compile_duration:.1f}s)",
        "",
        "## Injection",
        "",
        f"- cache npubin: `{injection.npubin}`",
        f"- baseline sha256: `{injection.baseline_sha256[:16]}…`",
        f"- injected sha256: `{injection.injected_sha256[:16]}…`",
        "",
        "## Evaluation runs",
        "",
        f"- stock run: exit {stock_run.returncode}, duration {stock_run.duration_s:.1f}s",
        f"- injected run: exit {validation_run.returncode}, duration {validation_run.duration_s:.1f}s",
        f"- verdict: **{validation.verdict}**",
    ]
    for key, value in validation.details.items():
        lines.append(f"- {key}: {value}")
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


def main(argv=None):
    args = parse_args(argv)
    if args.command in ("pack", "unpack"):
        if args.command == "pack":
            archive.pack(args.work_dir, args.archive, args.fixture_root, store_only=args.store_only)
            print(f"[aof] archive: {args.archive}")
        else:
            archive.unpack(args.archive, args.work_dir)
            print(f"[aof] restored work directory: {args.work_dir}")
        return 0
    if args.command in ("prepare", "roundtrip"):
        args.work_dir = resolve_work_dir(args)
    store = CheckpointStore(args.work_dir / "checkpoints.sqlite3")
    if args.command in ("prepare", "roundtrip"):
        with store.transaction("prepare", fresh=True) as tx:
            do_prepare(args, args.work_dir, tx)
        print(f"[aof] prepare checkpoint: {tx.checkpoint.id}")
        if args.command == "prepare":
            return 0
        args.candidate_from_agent = False
    if args.command == "edit":
        with store.transaction("edit") as tx:
            status = do_edit(args, tx)
    else:
        variant = "candidate" if args.candidate_from_agent else "baseline"
        with store.transaction(f"evaluate/{variant}") as tx:
            status = do_evaluate(args, tx)
    print(f"[aof] {tx.checkpoint.label} checkpoint: {tx.checkpoint.id}")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
