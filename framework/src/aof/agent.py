import hashlib
import json
import os
import re
import shutil
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, asdict, field
from datetime import datetime
from difflib import unified_diff
from pathlib import Path

from .roundtrip import HIVM_CAPTURE_POINT, HIVM_MODULE_NAME

STARTER_PROMPT = """Inspect `candidate.mlir` and find one change you expect would reduce the work required to execute this kernel on the supplied target. Choose the region and the transformation yourself. Any kind of rewrite is eligible if you can explain its benefit and preserve the kernel's behavior for the stated contract.

Apply the change directly to `candidate.mlir`. Preserve the entry interface, observable memory effects and synchronization semantics. In your response, identify the changed function or operations, the work you expect to save, and what facts make the rewrite valid. If those facts depend on an assumption, point to its source in the IR, the case contract or the dialect reference.

If you cannot justify a useful change, leave the file as supplied and return `no_proposal` with a short reason."""

HIVM_STARTER_PROMPT = """Inspect `candidate.mlir` and find one change you expect would reduce the work required to execute this kernel on the supplied target. Choose the region and the transformation yourself. Any kind of rewrite is eligible if you can explain its benefit and preserve the kernel's behavior for the stated contract.

This module is post-optimization HIVM IR captured at the handoff point between the Triton/Ascend optimizer and the binary generator. Dialect lowering to LLVM and bisheng codegen are the only steps after it, so whatever you write here is compiled verbatim.

Preserve the module contract: module attributes (hacc.target, the dlti target-system spec, hivm.module_core_type, hivm.mix_aiv_bitcode / hivm.mix_aic_bitcode), function signatures, hivm.address_space memref types, hivm.vector_function / no_inline / hivm.func_core_type function attributes, hivm.vf_mode and hir scope operations. Hard rules: no scf.* operation may appear after your edit (illegal in the lowering); never change memref shapes or strides (buffer placement and offsets are already assigned); never remove or reorder synchronization operations (barrier/fence pairing must be kept).

Classes of legal edits, described by their legality rather than as hints: operations with no users, duplicated computations, redundant copies or fills of already-initialized buffers, constants that can fold. hivmc errors you receive are legalization or link errors; a clean run produces kernel.o. In your response, identify the changed function or operations, the work you expect to save, and what facts make the rewrite valid. If those facts depend on an assumption, point to its source in the IR, the case contract or the dialect reference.

If you cannot justify a useful change, leave the file as supplied and return `no_proposal` with a short reason."""

OPTCHAIN_CAPTURE_POINT = (
    "intermediate state of the recorded optimization pipeline, captured right "
    "after a single pass boundary (the remaining passes — multi-buffering, "
    "synchronization solving, vectorization, HIVM lowering and LLVM conversion — "
    "are replayed from this state, and the result is compiled to the device binary)"
)

OPTCHAIN_STARTER_PROMPT = """Inspect `candidate.mlir` and find one change you expect would reduce the work required to execute this kernel on the supplied target. Choose the region and the transformation yourself. Any kind of rewrite is eligible if you can explain its benefit and preserve the kernel's behavior for the stated contract.

This module is an intermediate state of the recorded optimization pipeline, captured right after one pass boundary (see the capture point and pass boundary in case.json). Read the module itself to see which phase you are in: early states are tensor/linalg level (vectorization has not happened yet), middle states are bufferized memref/scf level, and the last states are already in HIVM/LLVM lowering form. Your edit is followed by the remaining pipeline passes and then compiled, so stay at the level the surrounding code uses and do not introduce forms that belong to later phases (no vector.* before vectorization, no hivm.hir.*/llvm.* before lowering) — the remaining passes own those transformations.

Preserve the kernel's semantics: function signatures, memref/tensor shapes and strides, aliasing of the arguments, and synchronization (barrier/fence/set_ctrl) pairing. Redundant computations, dead operations, duplicated loads or fills, constants that can fold, loop-hoisting and identity-view cleanups are the kinds of rewrites that survive the remaining passes.

If you cannot justify a useful change, leave the file as supplied and return `no_proposal` with a short reason."""

PATCH_SUBMISSION_NOTE = """Submit your edit as `candidate.patch`: a unified diff against the `candidate.mlir` supplied at the start of this session (the boundary state), written with the `write_file` tool. Plain unified-diff format only — `---`/`+++` file header lines and `@@` hunk headers with ` `, `-`, `+` body lines; never include git extended headers (`diff --git`, `index ...`, `new file mode ...`) or `\\ No newline at end of file` markers, and the patch must end with a newline. Keep the diff minimal: copy the context lines exactly as they appear in the file and touch only the lines your edit needs. The framework applies the patch to the boundary state and feeds the apply error back to you if it does not fit. Writing the complete edited module to `candidate.mlir` remains an accepted fallback; when both are submitted, the full `candidate.mlir` wins."""

STAGE_INPUTS = {"ttadapter": "kernel.ttadapter.mlir", "hivm": HIVM_MODULE_NAME,
                "optchain": "optchain-candidate.mlir"}

SYSTEM_PROMPT = """You are an MLIR editing agent working on one captured kernel module for an Ascend NPU target. Your writable directory contains `candidate.mlir`, an exact copy of the captured module. The original captured module is kept outside your writable directory and must not be assumed modifiable. Use the supplied tools to inspect and edit the working copy. You may inspect the module and revise your working copy several times before submitting one candidate. You must end the session by calling the `finish` tool exactly once: with `proposal: true` after applying an edit you can justify, or with `proposal: false` (no_proposal) leaving the file as supplied."""

OP_RE = re.compile(r"\b(?:scf|arith|vector|math|linalg|memref|tensor|tt|tla|hivm|llvm|cf|func|util)\.[a-zA-Z_0-9]+")


@dataclass
class Limits:
    candidate_limit: int = 1
    max_turns: int = 12
    per_call_timeout_s: int = 300
    session_budget_s: int = 1800
    max_output_tokens: int = 8192
    temperature: float = 0.0
    retries_per_call: int = 2
    max_compile_rounds: int = 3
    compile_timeout_s: int = 600
    run_timeout_s: int = 1800

    def as_dict(self):
        return asdict(self)


def load_provider_config(opencode_config: Path, provider_name: str) -> dict:
    cfg = json.loads(Path(opencode_config).read_text())
    providers = cfg.get("provider", {})
    if provider_name not in providers:
        raise SystemExit(f"provider {provider_name!r} not in {opencode_config}")
    options = providers[provider_name].get("options", {})
    return {
        "api_key": options.get("apiKey"),
        "base_url": options.get("baseURL"),
        "models": list(providers[provider_name].get("models", {}).keys()),
    }


class ChatClient:
    def __init__(self, base_url: str, api_key: str, model: str, limits: Limits):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.limits = limits

    def chat(self, messages: list, tools: list) -> tuple[dict, dict]:
        payload = {
            "model": self.model,
            "messages": messages,
            "tools": tools,
            "tool_choice": "auto",
            "temperature": self.limits.temperature,
            "max_tokens": self.limits.max_output_tokens,
        }
        last_error = None
        for attempt in range(self.limits.retries_per_call + 1):
            try:
                request = urllib.request.Request(
                    self.base_url + "/chat/completions",
                    data=json.dumps(payload).encode(),
                    headers={
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {self.api_key}",
                    },
                    method="POST",
                )
                with urllib.request.urlopen(request, timeout=self.limits.per_call_timeout_s) as response:
                    body = json.loads(response.read())
                choice = body["choices"][0]["message"]
                usage = body.get("usage", {})
                return choice, usage
            except urllib.error.HTTPError as e:
                detail = e.read().decode(errors="replace")[:500]
                last_error = f"HTTP {e.code}: {detail}"
                if e.code < 500 and e.code != 429:
                    break
            except Exception as e:
                last_error = f"{type(e).__name__}: {e}"
            time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"model call failed after retries: {last_error}")


def tool_specs() -> list:
    return [
        {
            "type": "function",
            "function": {
                "name": "read_file",
                "description": "Read a text file from the writable directory (candidate.mlir, references.md, case.json).",
                "parameters": {
                    "type": "object",
                    "properties": {"path": {"type": "string"}},
                    "required": ["path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "write_file",
                "description": "Write a complete text file inside the writable directory. Use it to apply your edit to candidate.mlir.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string"},
                        "content": {"type": "string"},
                    },
                    "required": ["path", "content"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "finish",
                "description": "End the session exactly once. proposal=true means you applied a justified edit to candidate.mlir; proposal=false means no_proposal and the file must be left as supplied.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "proposal": {"type": "boolean"},
                        "changed_operations": {"type": "string"},
                        "expected_benefit": {"type": "string"},
                        "validity_facts": {"type": "string"},
                        "reason": {"type": "string"},
                    },
                    "required": ["proposal"],
                },
            },
        },
    ]


class AgentDir:
    def __init__(self, agent_dir: Path):
        self.dir = agent_dir.resolve()
        self.allow_patch = False  # set for sessions whose runner applies candidate.patch

    def resolve(self, raw: str) -> Path | None:
        path = (self.dir / raw).resolve()
        if self.dir not in path.parents and path != self.dir:
            return None
        return path


@dataclass
class SessionRecord:
    model: str
    limits: dict
    turns_used: int = 0
    tool_calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    wall_s: float = 0.0
    proposal: bool | None = None
    finish_args: dict = field(default_factory=dict)
    file_changed: bool = False
    inconsistencies: list = field(default_factory=list)
    compile_attempts: list = field(default_factory=list)
    failure: str | None = None

    def as_dict(self):
        return asdict(self)


def _constrained_read(agent: AgentDir, args: dict) -> str:
    path = agent.resolve(args.get("path", ""))
    if path is None or not path.is_file():
        return f"ERROR: no readable file {args.get('path')!r} inside the writable directory"
    return path.read_text(errors="replace")


def _constrained_write(agent: AgentDir, args: dict) -> str:
    path = agent.resolve(args.get("path", ""))
    if path is None:
        return f"ERROR: {args.get('path')!r} is outside the writable directory"
    if path.name == "candidate.patch":
        if not agent.allow_patch:
            return "ERROR: candidate.patch is not accepted in this session; edit candidate.mlir"
    elif path.name != "candidate.mlir":
        return "ERROR: only candidate.mlir may be edited"
    content = args.get("content")
    if not isinstance(content, str) or not content.strip():
        return "ERROR: empty content rejected"
    path.write_text(content)
    return f"OK: {path.name} updated"


def prepare_agent_dir(work_dir: Path, capture_meta: dict, *, stage: str = "ttadapter") -> Path:
    agent_dir = work_dir / "agent"
    agent_dir.mkdir(exist_ok=True)
    (agent_dir / "agent-report.json").unlink(missing_ok=True)
    (agent_dir / "candidate.patch").unlink(missing_ok=True)
    shutil.copy2(work_dir / "inputs" / STAGE_INPUTS[stage], agent_dir / "candidate.mlir")

    module_text = (agent_dir / "candidate.mlir").read_text()
    ops = sorted(set(OP_RE.findall(module_text)))
    by_dialect: dict[str, list[str]] = {}
    for op in ops:
        by_dialect.setdefault(op.split(".", 1)[0], []).append(op)
    capture_point = (OPTCHAIN_CAPTURE_POINT if stage == "optchain"
                     else HIVM_CAPTURE_POINT if stage == "hivm"
                     else capture_meta["capture_point"])
    lines = [
        "# Dialect references for this case",
        "",
        f"- compiler build: `{capture_meta['compiler_version']}`",
        f"- stage: {stage}",
        f"- capture point: {capture_point}",
        "- operations present in this module, grouped by dialect:",
    ]
    for dialect, names in sorted(by_dialect.items()):
        lines.append(f"  - {dialect}: {', '.join(names)}")
    lines += [
        "",
        "These names are extracted from the module itself. Semantics of the MLIR",
        "dialects above follow the compiler build cited above; treat undocumented",
        "behavior as an assumption to record rather than a fact.",
    ]
    (agent_dir / "references.md").write_text("\n".join(lines))

    (agent_dir / "case.json").write_text(json.dumps(capture_meta, indent=1))
    return agent_dir


def _case_facts(capture_meta: dict) -> str:
    return json.dumps(capture_meta, indent=1)


def run_edit_session(
    work_dir: Path,
    client: ChatClient,
    limits: Limits,
    capture_meta: dict,
    compile_check=None,
    *,
    stage: str = "ttadapter",
    progress=None,
) -> SessionRecord:
    agent_dir = prepare_agent_dir(work_dir, capture_meta, stage=stage)
    agent = AgentDir(agent_dir)
    # the optchain sequence applies candidate.patch to the boundary's state
    agent.allow_patch = stage == "optchain" and bool(capture_meta.get("sequential"))
    record = SessionRecord(model=client.model, limits=limits.as_dict())
    input_name = STAGE_INPUTS[stage]

    original_bytes = (agent_dir / "candidate.mlir").read_bytes()
    transcript_path = agent_dir / "transcript.jsonl"
    transcript = transcript_path.open("w")

    def log(entry: dict):
        entry["ts"] = datetime.now().isoformat(timespec="seconds")
        transcript.write(json.dumps(entry) + "\n")
        transcript.flush()

    if stage == "hivm":
        starter = HIVM_STARTER_PROMPT
    elif stage == "optchain":
        starter = OPTCHAIN_STARTER_PROMPT
    else:
        starter = STARTER_PROMPT
    if agent.allow_patch:
        starter = starter + "\n\n" + PATCH_SUBMISSION_NOTE
    avoid = capture_meta.get("avoid")
    if avoid:
        starter = (starter + "\n\nHard constraint from the operator: " + avoid
                   + "\nIf a transformation would violate this constraint, choose a different "
                     "one or return no_proposal.")
    regimes = capture_meta.get("protected_regimes")
    if regimes:
        ledger = capture_meta.get("bench_ledger") or []
        ledger_lines = "\n".join(
            f"- s{e['step']} {e['pass']}: "
            + ", ".join(f"{n}={r:.3f}x" for n, r in sorted(e["ratios"].items(), key=lambda kv: int(kv[0])))
            for e in ledger) or "- (none yet)"
        starter = (starter
                   + "\n\nDevice performance gate: every accepted candidate is benchmarked "
                     "on the NPU against the same-pipeline no-edit replay baseline "
                     "(interleaved rounds) at these element counts: "
                   + ", ".join(str(n) for n in regimes)
                   + ". A candidate that is slower than stock by more than the operator's "
                     "tolerance at ANY of them is rejected and the measured stock-relative "
                     "ratios are reported back to you. Beware rewrites that change the input "
                     "form the backend tunes on: the driver re-derives layouts and tiling for "
                     "whatever IR it receives, and its stock schedule is hard to beat at "
                     "large and cache-resident sizes. Favor edits that are performance-neutral "
                     "or target the gate regimes.\n\nPerformance ledger of the edits accepted "
                     "so far (stock-relative medians, 1.0 = stock):\n" + ledger_lines)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                "Case and target facts:\n"
                f"{_case_facts(capture_meta)}\n\n"
                "Dialect references are available as `references.md` in your writable "
                "directory. The behavior contract for this case: the fixture that launches "
                "this kernel compares its outputs against a reference implementation and "
                "exits nonzero on any mismatch; your edit must preserve the entry "
                "interface, observable memory effects and synchronization semantics.\n\n"
                + starter
            ),
        },
    ]
    log({"type": "message", "role": "user", "content": messages[1]["content"]})

    started = time.monotonic()
    finish_args = None
    compile_rounds = 0
    try:
        for turn in range(1, limits.max_turns + 1):
            if time.monotonic() - started > limits.session_budget_s:
                record.failure = f"session budget {limits.session_budget_s}s exhausted at turn {turn}"
                break
            assistant, usage = client.chat(messages, tool_specs())
            record.turns_used = turn
            if progress is not None:
                progress(turn)
            record.input_tokens += usage.get("prompt_tokens", 0)
            record.output_tokens += usage.get("completion_tokens", 0)
            log({"type": "message", "role": "assistant", "content": assistant.get("content"),
                 "usage": usage, "turn": turn})
            messages.append(assistant)

            tool_calls = assistant.get("tool_calls") or []
            if not tool_calls:
                messages.append({"role": "user", "content": "Continue by using a tool; call `finish` when done."})
                log({"type": "nudge", "turn": turn})
                continue
            for call in tool_calls:
                name = call["function"]["name"]
                try:
                    args = json.loads(call["function"].get("arguments") or "{}")
                except json.JSONDecodeError as e:
                    args = {}
                    result = f"ERROR: malformed arguments ({e})"
                record.tool_calls += 1
                if name == "read_file":
                    result = _constrained_read(agent, args)
                elif name == "write_file":
                    result = _constrained_write(agent, args)
                elif name == "finish":
                    if not isinstance(args.get("proposal"), bool):
                        raise ValueError("finish requires a boolean proposal")
                    finish_args = args
                    result = "OK: session ended"
                else:
                    result = f"ERROR: unknown tool {name!r}"
                log({"type": "tool_call", "turn": turn, "name": name, "args": args, "result": result[:20000]})
                messages.append({
                    "role": "tool",
                    "tool_call_id": call.get("id", f"call_{record.tool_calls}"),
                    "content": result,
                })
                if finish_args is not None:
                    break
            if finish_args is not None:
                if not finish_args.get("proposal") or compile_check is None:
                    break
                if compile_rounds >= limits.max_compile_rounds:
                    record.failure = f"compile rounds budget {limits.max_compile_rounds} exhausted"
                    break
                compile_rounds += 1
                ok, error = compile_check(agent_dir / "candidate.mlir")
                record.compile_attempts.append({"ok": ok, "error": (error or "")[-2000:]})
                log({"type": "compile_feedback", "turn": turn, "ok": ok, "error": (error or "")[-2000:]})
                if ok:
                    break
                finish_args = None
                messages.append({
                    "role": "user",
                    "content": (
                        "The submitted candidate failed to compile with the captured "
                        "compiler command:\n\n```\n" + (error or "")[-2000:] + "\n```\n"
                        "Revise `candidate.mlir` to fix the problem and call `finish` again "
                        "with `proposal: true`, or call `finish` with `proposal: false` if "
                        "you cannot produce a compiling candidate."
                    ),
                })
        else:
            record.failure = f"turn budget {limits.max_turns} exhausted without finish"
    except Exception as e:
        import traceback
        record.failure = (f"agent failure: {type(e).__name__}: {e}\n"
                          + traceback.format_exc()[-1500:])
    finally:
        record.wall_s = time.monotonic() - started
        transcript.close()

    candidate_bytes = (agent_dir / "candidate.mlir").read_bytes()
    record.file_changed = candidate_bytes != original_bytes
    if finish_args is not None:
        record.proposal = finish_args["proposal"]
        record.finish_args = finish_args
        if record.proposal and not record.file_changed:
            record.inconsistencies.append("claimed an edit but candidate.mlir is unchanged")
        if not record.proposal and record.file_changed:
            record.inconsistencies.append("returned no_proposal but candidate.mlir was changed")
    elif record.failure is None:
        record.failure = "session ended without finish"

    (agent_dir / "changes.diff").write_text(ir_diff(original_bytes, candidate_bytes, input_name=input_name))
    has_candidate = bool(
        record.proposal and record.file_changed and not record.failure
        and (not record.compile_attempts or record.compile_attempts[-1]["ok"])
    )

    summary = {
        "model": record.model,
        "stage": stage,
        "provider_limits": record.limits,
        "turns_used": record.turns_used,
        "tool_calls": record.tool_calls,
        "input_tokens": record.input_tokens,
        "output_tokens": record.output_tokens,
        "wall_s": round(record.wall_s, 1),
        "compile_attempts": record.compile_attempts,
        "proposal": record.proposal,
        "file_changed": record.file_changed,
        "inconsistencies": record.inconsistencies,
        "failure": record.failure,
        "changed_operations": record.finish_args.get("changed_operations", ""),
        "expected_benefit": record.finish_args.get("expected_benefit", ""),
        "validity_facts": record.finish_args.get("validity_facts", ""),
        "no_proposal_reason": record.finish_args.get("reason", ""),
        "has_candidate": has_candidate,
        "candidate_sha256": hashlib.sha256(candidate_bytes).hexdigest() if has_candidate else None,
    }
    (agent_dir / "agent-report.json").write_text(json.dumps(summary, indent=1))
    return record


def ir_diff(original: bytes, candidate: bytes, *, input_name: str = "kernel.ttadapter.mlir") -> str:
    lines = unified_diff(
        original.decode(errors="replace").splitlines(),
        candidate.decode(errors="replace").splitlines(),
        fromfile=f"original/{input_name}",
        tofile="agent/candidate.mlir",
        lineterm="",
    )
    return "".join(f"{line}\n" for line in lines)
