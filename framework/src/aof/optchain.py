"""Per-pass checkpoint chain (optchain) over the captured bishengir-compile pipeline.

The genuine pass-by-pass IR states of the recorded compile are captured by
re-running the captured bishengir-compile command with IR-print and pass
statistics flags added (proven byte-neutral on the emitted object), splitting
the combined output into per-pass dumps, collapsing them into invocations and
replaying each invocation with bishengir-opt.  Every invocation boundary
becomes a checkpoint whose state can be accepted as-is, flagged for agent
review, or replaced by an agent-edited IR.

A checkpoint is validated by finishing the compilation from its state: the
remaining invocations are replayed (self-advanced, no oracles — the point is
to prove the checkpoint state is a faithful pipeline intermediate), the state
after the hivmc-entry pass (reconcile-unrealized-casts) is compiled with the
recorded hivmc command, and the object sha is compared against the stock
npubin.  Verdicts: "identity" (byte-identical to stock), "divergent" (compiles
to a different object) or "invalid" (a replay step or hivmc failed).
"""

import hashlib
import json
import os
import re
import shlex
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .hivmc import hivmc_back_end_env, hivmc_bitcode_args
from .roundtrip import patch_compiler_cmd

BANNER_RE = re.compile(r"^// -----// IR Dump After (\S+) \((\S+)\) //----- //\s*$",
                       re.MULTILINE)
FUNC_SYM_RE = re.compile(r"(?:func|llvm)\.func(?:\s+\w+)*\s+(@[A-Za-z0-9_]+)")
TOK_RE = re.compile(r"(%arg\d+|%\d+|\^bb\d+|#loc\d+|#map\d+)")
ALIAS_DEF_RE = re.compile(r"^#([A-Za-z_]\w*)\d*\s*=\s*(.+)$")
STATS_MARK = "===---"

OPT_PRINT_FLAGS = (
    "--mlir-print-ir-after-all",
    "--mlir-print-ir-after-change",
    "--mlir-pass-statistics",
    "--mlir-pass-statistics-display=pipeline",
    # the dumps must be replay-comparable: the replay is single-threaded
    # (run_opt), so the one-shot dump generation must be too — at M=1024 a
    # threaded dump diverged from its own replay at step 9
    "--mlir-disable-threading",
    # per-stage assembled pipelines with option values
    # (RetriablePassManager::runOnce, bishengir >= 52f73b0ea); consumed by
    # parse_stage_pipelines, stripped by split_dumps
    "--bishengir-print-pass-pipeline",
)

# passes whose output state hivmc accepts as the final handoff module
HIVMC_ENTRY_ARGS = ("reconcile-unrealized-casts", "convert-hivm-to-llvm")

# argument-name-triggered option repairs, derived from pass semantics that are
# independent of the kernel: the canonicalize fragments may be the internal
# pipeline of inline (banners cannot distinguish the two), and the LLVM
# conversion uses the bare-pointer calling convention in the driver
REPAIR_CANDIDATES = {
    "canonicalize": (
        "inline{default-pipeline=canonicalize inlining-threshold=4294967295 max-iterations=4}",
    ),
    "convert-hivm-to-llvm": ("use-bare-ptr-memref-call-conv=true",),
    "tensor-copy-insertion": ("allow-return-allocs-from-loops=true",),
}

# passes the driver executes but whose IR changes never surface under their
# own banner (the change prints under the NEXT pass's banner or not at all).
# Keyed by the dump-bearing pass right before which the driver runs them;
# auto-blockify cannot infer the block budget without the func-core-type
# attribute this pass assigns.
INSERT_BEFORE = {
    "convert-to-hivm-op": ("hivm-infer-func-core-type", ""),
}

MAX_OPTS_TIMEOUT_S = 600


def strip_ir(text: str) -> str:
    """Drop banner comments and truncate the pass-statistics report."""
    lines = []
    for line in text.splitlines():
        if line.strip().startswith("//"):
            continue
        if line.startswith(STATS_MARK):
            break
        lines.append(line)
    return "\n".join(lines)


def split_dumps(output: str) -> list[dict]:
    """Split combined compiler output into per-pass dump sections."""
    dumps = []
    current = None
    for line in output.splitlines():
        if line.startswith("[bishengir-pass-pipeline]"):
            continue  # stage pipeline record, not dump content
        match = BANNER_RE.match(line)
        if match:
            current = {"pass_class": match.group(1), "arg": match.group(2), "lines": []}
            dumps.append(current)
            continue
        if current is None:
            continue
        if line.startswith(STATS_MARK):
            current = None  # statistics report begins; drop the remainder
            continue
        current["lines"].append(line)
    for dump in dumps:
        dump["text"] = "\n".join(dump["lines"])
        dump["sha1"] = hashlib.sha256(dump["text"].encode()).hexdigest()
    return dumps


PIPELINE_LINE_RE = re.compile(r"\[bishengir-pass-pipeline\] ([^:]+): (.*)$")


def parse_stage_pipelines(output: str) -> dict[str, list[dict]]:
    """Extract the per-stage assembled pipelines the driver prints under
    --bishengir-print-pass-pipeline (RetriablePassManager::runOnce,
    bishengir >= 52f73b0ea): {stage: [{arg, opts} ...]} — every pass
    instance of the stage in execution order, INCLUDING the occurrences
    whose IR changes never surface as dumps.

    CAVEAT: the option values are the passes' tblgen CLI members.  For
    passes constructed with a C++ options struct whose constructor does
    not mirror the values into those members the print shows the CLI
    defaults, not the effective values — see CAVEAT_CXX_OPTION_PASSES;
    pipeline_options_table excludes them.
    """
    stages: dict[str, list[dict]] = {}
    for line in output.splitlines():
        m = PIPELINE_LINE_RE.match(line)
        if not m:
            continue
        stage, pipeline = m.group(1), m.group(2)
        # reuse the reproducer grammar: wrap the pipeline text the way
        # parse_reproducer expects and re-walk it for an ordered list
        wrapped = 'pipeline: "' + pipeline + '",'
        body = wrapped[wrapped.index('"') + 1:-2]
        ordered: list[dict] = []

        def walk(idx: int) -> int:
            while idx < len(body):
                c = body[idx]
                if c in " \t\n,":
                    idx += 1
                    continue
                if c == ")":
                    return idx + 1
                m2 = re.match(r"[A-Za-z0-9_.-]+", body[idx:])
                if not m2:
                    idx += 1
                    continue
                name, idx = m2.group(0), idx + len(m2.group(0))
                if idx < len(body) and body[idx] == "(":
                    idx = walk(idx + 1)
                    continue
                opts = ""
                if idx < len(body) and body[idx] == "{":
                    j = body.index("}", idx)
                    opts = body[idx + 1:j].strip()
                    idx = j + 1
                ordered.append({"arg": name, "opts": opts})
            return idx

        walk(0)
        stages.setdefault(stage, ordered)
    return stages


# CAVEAT — passes whose --bishengir-print-pass-pipeline options are NOT the
# effective values.  Their pipelines are assembled in C++ with an options
# struct whose values are never mirrored into the tblgen CLI members that
# the printer emits, so the dump shows the CLI defaults.  Proven on the
# M=1024 stream:
#   - tensor-copy-insertion prints allow-return-allocs-from-loops=false,
#     allow-unknown-ops=false, bufferize-function-boundaries=false,
#     analysis-heuristic=bottom-up, while the driver's
#     OneShotBufferizationOptions carry true/true/true/top-down
#     (HIVMBufferizationPipeline.cpp): a bare replay scored 72, the hand
#     hint scored 0;
#   - bufferize-module-op prints
#     function-boundary-type-conversion=infer-layout-map while the driver
#     sets IdentityLayoutMap: bare scored 94, the hand hint scored 0;
#   - hacc-append-device-spec prints custom-aic-number=-1 /
#     custom-aiv-number=-1 while the driver's stage writes
#     AI_CORE_COUNT=28 / VECTOR_CORE_COUNT=56 into the state.
# Fix path: mirror the values into the CLI members in the constructors
# (TensorCopyInsertion.cpp / BufferizeModuleOp.cpp take the shared
# OneShotBufferizationOptions; the AppendTargetDeviceSpec builder), then
# move these passes back to pipeline-driven options and retire their hand
# hints in _expand_invocations.
CAVEAT_CXX_OPTION_PASSES = {
    "tensor-copy-insertion",
    "bufferize-module-op",
    "hacc-append-device-spec",
}


def pipeline_options_table(stage_pipelines: dict[str, list[dict]]) -> dict[str, list[str]]:
    """{pass arg: [distinct option strings in pipeline execution order]} —
    the replay candidate variants for every pass occurrence, kernel-
    agnostic.  Occurrences are a SUPERSET of the dump-bearing ones (a pass
    may run without changing anything), so candidates_for scores them and
    picks the matching one.  CAVEAT_CXX_OPTION_PASSES are excluded: their
    printed values are CLI defaults, not what the driver executed."""
    table: dict[str, list[str]] = {}
    for stage in stage_pipelines:
        for elem in stage_pipelines[stage]:
            if elem["arg"] in CAVEAT_CXX_OPTION_PASSES:
                continue
            variants = table.setdefault(elem["arg"], [])
            if elem["opts"] not in variants:
                variants.append(elem["opts"])
    return table


def func_symbol(text: str) -> str | None:
    match = FUNC_SYM_RE.search(text)
    return match.group(1) if match else None


def dump_scope(text: str) -> int:
    """Module dumps may begin with alias definitions; the first top-level op
    line decides the scope."""
    for line in text.splitlines():
        if line.startswith("module"):
            return 1
        if line.startswith(("func.func", "llvm.func")):
            return 2
    return 2


def collapse(dumps: list[dict]) -> list[dict]:
    """Group dumps into invocations (print-ir-after-change semantics).

    A module-scope dump is one invocation; a run of nested dumps with the same
    argument and distinct function symbols is one invocation; a repeated
    symbol starts a new invocation unless the text repeats (fingerprint noise).
    """
    invocations: list[dict] = []
    for dump in dumps:
        if dump_scope(dump["text"]) == 1:
            if invocations and invocations[-1]["level"] == 1 \
                    and dump["sha1"] == invocations[-1]["last_sha"]:
                continue
            invocations.append({
                "arg": dump["arg"], "level": 1, "dumps": [dump],
                "symbols": set(), "last_sym": None, "last_sha": dump["sha1"],
            })
            continue
        sym = func_symbol(dump["text"]) or "?"
        if invocations and dump["arg"] == invocations[-1]["arg"] \
                and invocations[-1]["level"] == 2:
            last = invocations[-1]
            if sym == last["last_sym"] and dump["sha1"] == last["last_sha"]:
                continue
            if sym not in last["symbols"]:
                last["dumps"].append(dump)
                last["symbols"].add(sym)
                last["last_sym"] = sym
                last["last_sha"] = dump["sha1"]
                continue
        invocations.append({
            "arg": dump["arg"], "level": 2, "dumps": [dump],
            "symbols": {sym}, "last_sym": sym, "last_sha": dump["sha1"],
        })
    return invocations


def func_block(lines: list[str], start: int) -> int:
    """End line of the op opened at lines[start]: the first line that is
    exactly '}' at the same indentation (brace counting fails on MLIR's
    '} {attr}' region-closer lines).  A header that opens no body (a
    bodyless declaration ends its attribute dict with '}') has no block:
    return the header line itself, or the scan would run to the NEXT
    function's closing brace and treat that body as part of this one."""
    if not lines[start].rstrip().endswith("{"):
        return start
    indent = len(lines[start]) - len(lines[start].lstrip())
    for k in range(start + 1, len(lines)):
        stripped = lines[k].strip()
        if stripped == "}" and (len(lines[k]) - len(lines[k].lstrip())) == indent:
            return k
    return len(lines) - 1


def extract_func(text: str, sym: str) -> str | None:
    lines = text.splitlines()
    starts = [k for k, line in enumerate(lines)
              if re.search(rf"(?:func|llvm)\.func[^\n]*{re.escape(sym)}\(", line)]
    if not starts:
        return None
    end = func_block(lines, starts[0])
    return "\n".join(lines[starts[0]:end + 1])


FILTER_PASSES_RE = re.compile(
    r'annotation\.filter_passes = #annotation\.filter_passes<"([^"]*)">')
FUNC_SIGNATURE_RE = re.compile(r"\bfunc\.func\b[^\n]*\{")


def stubbed_view(text: str, pass_args: list[str],
                 keep: set[str] | None = None) -> tuple[str, dict[str, str]]:
    """Replace function bodies with empty `return` bodies, keeping
    signatures and attrs, for functions a replayed pass must not touch.

    Two reasons to stub, either of which applies:
    - filter_passes (driver skip): backup functions created by
      hivm-insert-anchors-and-backup carry `annotation.filter_passes`
      naming the only passes allowed to rewrite them; the driver's
      BiShengIRPassManager skips every other pass for them via its
      filtering action handler, so the frozen IR — bare memref types
      without address spaces — is never touched.  bishengir-opt has no
      such handler and passes crash on the backup (noNeedAlign dyn_casts
      a null address space).
    - op-major occurrence scope (`keep`): the driver runs func-level
      passes ONE function per occurrence and --mlir-print-ir-after-change
      dumps exactly the changed ones; a module-wide replay must not feed
      the pass functions the driver had not reached yet (their IR can
      fail or crash the pass — the analyze-vector-layout class fails on
      functions whose operands a later occurrence's passes fix up).

    The stub keeps the signature and attrs and empties the body; the
    caller restores the original bodies in the output via
    restore_functions, because the driver leaves these functions
    untouched.  Void functions only — a non-void function is left as-is.
    """
    lines = text.splitlines()
    out = []
    restored: dict[str, str] = {}
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if re.search(r"\b(?:func|llvm)\.func\b", line) and "@" in line:
            end = func_block(lines, i)
            block_lines = lines[i:end + 1]
            block = "\n".join(block_lines)
            match = FILTER_PASSES_RE.search(block)
            sig = block_lines[0]
            # A header that opens no body (bodyless declaration) has
            # nothing to stub — and appending a `return` body to it would
            # not even parse.
            opens_body = sig.rstrip().endswith("{")
            # MLIR omits the return type for void functions entirely; only
            # stub void functions (a `return` body must type-check).
            void = opens_body and (("-> ()" in sig) or ("->" not in sig))
            sym = func_symbol(block) if void else None
            filter_skip = (match and void and pass_args
                           and not set(pass_args) <= set(match.group(1).split(",")))
            out_of_scope = (keep is not None and sym is not None
                            and sym not in keep)
            if void and sym and (filter_skip or out_of_scope):
                restored[sym] = block
                indent = " " * (len(sig) - len(sig.lstrip()))
                out.append(sig)
                out.append(indent + "  return")
                out.append(indent + "}")
                i = end + 1
                continue
            out.extend(block_lines)
            i = end + 1
            continue
        out.append(line)
        i += 1
    stubbed = "\n".join(out)
    if text.endswith("\n") and not stubbed.endswith("\n"):
        stubbed += "\n"
    return stubbed, restored


def restore_functions(out_text: str, original_text: str,
                      blocks: dict[str, str]) -> str:
    """Splice original function bodies back into a replayed stubbed output.

    The replayed output renumbers top-level aliases (affine maps, ...) by
    first-use order of what it printed: with the stubbed bodies gone that
    order changes, and definitions only they used drop entirely.  A body
    spliced back with its old #mapN references would bind them to the
    WRONG definitions (observed: affine.apply arity mismatches corrupting
    the whole chained lineage after hivm-split-mix-kernel).  Rebind by
    content instead: rewrite each reference to the output's name for the
    same definition, appending the definition when the output lost it."""
    if not blocks:
        return out_text
    in_defs = alias_defs(original_text)
    out_defs = alias_defs(out_text)
    if not in_defs:
        return _restore_blocks(out_text, blocks)
    content_to_out = {content: "#" + name for name, content in out_defs.items()}
    taken = set(out_defs)
    rename: dict[str, str] = {}
    additions: list[str] = []
    for name, content in in_defs.items():
        target = content_to_out.get(content)
        if target is None:
            target = "#" + _fresh_alias(taken, name)
            taken.add(target[1:])
            additions.append(f"{target} = {content}")
        rename[name] = target
    text = out_text
    if additions:
        lines = text.splitlines()
        idx = next((i for i, s in enumerate(lines)
                    if s.lstrip().startswith("module")), len(lines))
        lines[idx:idx] = additions
        text = "\n".join(lines)
        if out_text.endswith("\n") and not text.endswith("\n"):
            text += "\n"
    changed = {n: t for n, t in rename.items() if t != "#" + n}
    if changed:
        # ONE atomic single-pass substitution: sequential per-name regex
        # passes would re-replace their own output (#map1 -> #map3 ->
        # #map -> #map2 cascades) and rebind refs to wrong definitions.
        pattern = re.compile("|".join(
            rf"#{re.escape(n)}(?![\w])" for n in sorted(changed, key=len, reverse=True)))
        blocks = {
            sym: pattern.sub(lambda m: changed[m.group(0)[1:]], block)
            for sym, block in blocks.items()
        }
    return _restore_blocks(text, blocks)

def _fresh_alias(taken: set[str], name: str) -> str:
    """A free alias name with the same prefix as `name` (map, loc, ...)."""
    if name not in taken:
        return name
    stem = re.sub(r"\d+$", "", name)
    i = 0
    while f"{stem}{i}" in taken:
        i += 1
    return f"{stem}{i}"


def _restore_blocks(text: str, blocks: dict[str, str]) -> str:
    for sym, block in blocks.items():
        text = apply_fragment(text, block)
    return text


def apply_fragment(state: str, frag_text: str) -> str:
    """Replace (or append) the fragment's function inside the module state."""
    frag = strip_ir(frag_text)
    sym = func_symbol(frag)
    if sym is None:
        return state
    lines = state.splitlines()
    start = None
    for k, line in enumerate(lines):
        if re.search(rf"(?:func|llvm)\.func(?:\s+\w+)*\s+{re.escape(sym)}\(", line):
            start = k
            break
    frag_lines = frag.splitlines()
    if start is None:
        end = len(lines) - 1
        while end >= 0 and not lines[end].strip():
            end -= 1
        lines = lines[:end] + [""] + frag_lines + [lines[end]]
        return "\n".join(lines)
    end = func_block(lines, start)
    return "\n".join(lines[:start] + frag_lines + lines[end + 1:])


def alias_defs(text: str) -> dict[str, str]:
    """Top-of-module alias definitions (#map = affine_map<...>, #loc = ...)."""
    defs = {}
    for line in text.splitlines():
        stripped = line.strip()
        match = ALIAS_DEF_RE.match(stripped)
        if match:
            defs[match.group(1)] = match.group(2)
        elif stripped.startswith("module"):
            break
    return defs


def _inline_aliases(lines: list[str], aliases: dict[str, str]) -> list[str]:
    if not aliases:
        return lines
    names = sorted(aliases, key=len, reverse=True)
    for _ in range(10):
        changed = False
        new_lines = []
        for s in lines:
            orig = s
            for name in names:
                s = re.sub(rf"#{re.escape(name)}(?![\w])", aliases[name], s)
            new_lines.append(s)
            changed = changed or s != orig
        lines = new_lines
        if not changed:
            break
    return lines


def canon_lines(text: str, extra_aliases: dict[str, str] | None = None) -> list[str]:
    lines = [line.strip() for line in strip_ir(text).splitlines()]
    lines = [line for line in lines if line]
    aliases = {}
    body_start = 0
    for j, s in enumerate(lines):
        if s.startswith("module"):
            body_start = j
            break
        match = ALIAS_DEF_RE.match(s)
        if match:
            aliases[match.group(1)] = match.group(2)
        else:
            body_start = j
            break
    lines = lines[body_start:]
    if extra_aliases:
        for key, value in extra_aliases.items():
            aliases.setdefault(key, value)
    lines = _inline_aliases(lines, aliases)
    ranks: dict[str, str] = {}

    def sub(match):
        token = match.group(1)
        if token not in ranks:
            ranks[token] = f"<{'a' if token.startswith('%arg') else token[0]}{len(ranks)}>"
        return ranks[token]

    return [TOK_RE.sub(sub, s) for s in lines]


def _normalize_target(text: str) -> str:
    """Collapse the hacc.target device spelling for comparison: the replay
    states carry the resolved concrete device (the verifier needs it) while
    the oracle dumps keep the driver's raw aggregate flag; both spellings
    denote the same target."""
    import re
    return re.sub(r'hacc.target = #hacc.target<"[^"]*">',
                  'hacc.target = #hacc.target<TARGET>', text)


def normalize_target_attr(text: str, target: str | None) -> str:
    """Rewrite the state's hacc.target back to the command's raw aggregate.

    The replay binary resolves the aggregate target to a concrete device
    before running the pipeline (its verifiers need the concrete name), so
    every replayed state carries e.g. Ascend950PR_950z where the driver's
    lineage keeps the raw Ascend950.  Chaining the resolved value changes
    what target-sensitive passes do — the canonicalizer's folds branch on
    it — so the chained lineage must carry the driver's own spelling.
    """
    if not target:
        return text
    import re
    return re.sub(r'(hacc\.target = #hacc\.target<")[^"]*(">)',
                  rf'\g<1>{target}\g<2>', text, count=1)


def invocation_score(our_text: str, invocation: dict, extra_aliases: dict[str, str]) -> int:
    """Canonically renumbered diff size of our output vs the oracle dumps."""
    total = 0
    for dump in invocation["dumps"]:
        if invocation["level"] == 1:
            ours_part = our_text
        else:
            sym = func_symbol(strip_ir(dump["text"]))
            ours_part = (extract_func(our_text, sym) or "") if sym else our_text
        # Both sides share the alias universe — but only for FRAGMENT dumps:
        # an extracted function references module-level aliases its text
        # never defines, so the input state's definitions must fill the gaps.
        # A module-scope dump carries its own leading alias block; feeding it
        # the state's stale definitions re-expands references with outdated
        # values and manufactures diffs.
        is_fragment = dump_scope(strip_ir(dump["text"])) == 2
        state_aliases = dict(extra_aliases or {}) if is_fragment else {}
        our_aliases = dict(state_aliases)
        our_aliases.update(alias_defs(our_text))
        dump_aliases = dict(state_aliases)
        dump_aliases.update(alias_defs(dump["text"]))
        a = canon_lines(_normalize_target(ours_part), our_aliases)
        b = canon_lines(_normalize_target(dump["text"]), dump_aliases)
        if a == b:
            continue
        import difflib
        matcher = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
        for op, i1, i2, j1, j2 in matcher.get_opcodes():
            if op != "equal":
                total += max(i2 - i1, j2 - j1)
    return total


def _run_pipeline(opt_bin: Path, state_path: Path, pipeline: str, out_path: Path,
                  target: str | None = None) -> tuple[bool, str]:
    """Run one bishengir-opt invocation with the given -pass-pipeline."""
    cmd = [str(opt_bin), str(state_path)]
    if target:
        cmd.append(f"--target={target}")
    # Deterministic replay: the pass pipelines are not thread-safe for
    # every driver pass (observed intermittent SIGSEGV in
    # hfusion-remove-mask-from-unaligned-reduction-loop under load).
    cmd.append("--mlir-disable-threading")
    cmd += [f"-pass-pipeline={pipeline}", "-o", str(out_path)]
    env = os.environ.copy()
    env["PATH"] = str(opt_bin.parent) + os.pathsep + env["PATH"]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True, text=True, timeout=MAX_OPTS_TIMEOUT_S, env=env,
        )
    except subprocess.TimeoutExpired:
        return False, f"bishengir-opt timed out after {MAX_OPTS_TIMEOUT_S}s"
    except OSError as exc:
        return False, f"could not execute bishengir-opt: {exc}"
    if proc.returncode == 0 and out_path.is_file():
        return True, ""
    return False, ((proc.stderr or "") + (proc.stdout or "")).strip()[-500:]


_CONSTRUCTION_MARKERS = (
    "can't add pass",
    "did you intend to nest",
    "failed to add",
    "unknown pass name",
)


def _pipeline_construction_error(error: str) -> bool:
    """True when the failure happened while ASSEMBLING the -pass-pipeline
    (pass registration/nesting) rather than while processing the IR."""
    lowered = error.lower()
    return any(marker in lowered for marker in _CONSTRUCTION_MARKERS)


def run_opt(opt_bin: Path, state_path: Path, arg: str, opts: str, level: int,
            out_path: Path, target: str | None = None) -> tuple[bool, str]:
    """Run one bishengir-opt invocation; retry at the other nesting level when
    the pass is restricted to func.func (or module).

    Error reporting: an IR-phase failure (the pass ran and rejected the input)
    is always reported in preference to a pipeline-assembly failure ("Can't
    add pass ... did you intend to nest?"), which carries no information about
    the IR.  The recorded level's error wins over the alternate's.
    """
    body = arg + (f"{{{opts}}}" if opts else "")
    primary = (f"builtin.module({body})" if level == 1
               else f"builtin.module(func.func({body}))")
    alternate = (f"builtin.module(func.func({body}))" if level == 1
                 else f"builtin.module({body})")
    original_text = state_path.read_text()
    stubbed, blocks = stubbed_view(original_text, [arg])
    if blocks:
        stub_path = out_path.parent / (out_path.name + ".stubbed-in.mlir")
        stub_path.write_text(stubbed)
        state_path = stub_path
    failures: list[tuple[str, str]] = []
    for pipeline in (primary, alternate):
        ok, error = _run_pipeline(opt_bin, state_path, pipeline, out_path, target)
        if ok:
            if blocks:
                out_path.write_text(
                    restore_functions(out_path.read_text(), original_text, blocks))
            return True, ""
        failures.append((pipeline, error))
    ir_failures = [err for _, err in failures
                   if err and not _pipeline_construction_error(err)]
    if ir_failures:
        return False, ir_failures[0]
    if any(err for _, err in failures):
        parts = [
            f"pass pipeline could not be assembled [{pipe}]: {err or 'no diagnostic'}"
            for pipe, err in failures
        ]
        return False, " | ".join(parts)
    return False, ("bishengir-opt failed at both nestings with no diagnostic "
                   "output (likely a crash)")


def run_opt_window(opt_bin: Path, state_path: Path, metas: list[dict], level: int,
                   out_path: Path, target: str | None = None) -> tuple[bool, str]:
    """Run a window of consecutive invocations as ONE combined pass-pipeline
    over the state that fed the first of them — the form the driver uses when
    it runs a pass sequence as a GROUP inside a single -pass-pipeline.  Some
    passes (the analyze-vector-layout class) only succeed there: their
    analysis depends on in-pass-manager state the group preserves and an
    isolated replay loses."""
    bodies = [m["arg"] + (f"{{{m.get('opts', '')}}}" if m.get("opts") else "")
              for m in metas]
    inner = ",".join(bodies)
    pipeline = (f"builtin.module({inner})" if level == 1
                else f"builtin.module(func.func({inner}))")
    original_text = state_path.read_text()
    stubbed, blocks = stubbed_view(
        original_text, [m["arg"] for m in metas])
    if blocks:
        stub_path = out_path.parent / (out_path.name + ".stubbed-in.mlir")
        stub_path.write_text(stubbed)
        state_path = stub_path
    ok, error = _run_pipeline(opt_bin, state_path, pipeline, out_path, target)
    if ok and blocks:
        out_path.write_text(
            restore_functions(out_path.read_text(), original_text, blocks))
    return ok, error


def run_opt_group(opt_bin: Path, state_path: Path, prev_arg: str, prev_opts: str,
                  arg: str, opts: str, level: int, out_path: Path,
                  target: str | None = None) -> tuple[bool, str]:
    """Two-invocation form of run_opt_window (kept for the historical callers)."""
    return run_opt_window(opt_bin, state_path,
                          [{"arg": prev_arg, "opts": prev_opts},
                           {"arg": arg, "opts": opts}],
                          level, out_path, target)


class Replayer:
    """THE step-replay loop — the one implementation the three verification
    paths (base advance, candidate advance, checkpoint validation) share.

    Modes:
    - BASE (edited=False): after every replayed step the lineage re-anchors on
      the genuine oracle state — cosmetic drift never propagates, and
      spelling-sensitive passes always see the driver's own text.  Group-replay
      steps take their oracle state like unreplayable ones.
    - EDITED (edited=True): pass outputs chain so the edit propagates through
      every remaining pass; a replay_group step runs the group pipeline over
      the state that fed the window's first pass (the edit flows through the
      group form the driver itself uses).  Insufficient history to reach a
      window's start is a hard failure.

    Unreplayable steps advance with their oracle state in both modes.
    """

    def __init__(self, steps: list[dict], opt_bin: Path, work_dir: Path,
                 target: str | None = None, edited: bool = False,
                 file_prefix: str = "advance"):
        self.steps = steps
        self.opt_bin = opt_bin
        self.work = Path(work_dir)
        self.target = target
        self.edited = edited
        self.prefix = file_prefix

    def run(self, state_text: str, from_step: int, to_step: int) -> tuple[str, dict | None]:
        """Replay steps from_step+1..to_step.  Returns (state, failed) with
        failed=None on success, else the failing step's index/arg/error."""
        self.work.mkdir(parents=True, exist_ok=True)
        state = state_text
        history: list[str] = []  # inputs of the last applied steps (newest last)
        for meta in self.steps:
            idx = meta["index"]
            if idx <= from_step or idx > to_step:
                continue
            if meta.get("unreplayable"):
                state = meta["oracle_state"]
                history = []
                continue
            window = meta.get("replay_group") or [idx]
            if len(window) > 1:
                if not self.edited:
                    state = meta["oracle_state"]
                    history = []
                    continue
                start = window[0]
                depth = idx - start  # history entries needed to reach the window start
                if len(history) < depth:
                    return "", {"failed_at": idx, "arg": meta["arg"],
                                "error": "group replay reached the group start cold"}
                window_metas = [m for m in self.steps if start <= m["index"] <= idx]
                inp = self.work / f"{self.prefix}-group-in.mlir"
                inp.write_text(history[-depth])
                out = self.work / f"{self.prefix}-out.mlir"
                ok, error = run_opt_window(self.opt_bin, inp, window_metas,
                                           meta["level"], out, self.target)
                if not ok:
                    return "", {"failed_at": idx, "arg": meta["arg"],
                                "error": (error or "")[-400:]}
                history.append(state)
                state = out.read_text()
                continue
            inp = self.work / f"{self.prefix}-in.mlir"
            inp.write_text(state)
            out = self.work / f"{self.prefix}-out.mlir"
            ok, error = run_opt(self.opt_bin, inp, meta["arg"], meta["opts"],
                                meta["level"], out, self.target)
            if not ok:
                return "", {"failed_at": idx, "arg": meta["arg"],
                            "error": (error or "")[-400:]}
            history.append(state)
            # Re-anchor on the genuine pipeline state after each step (the
            # capture does the same): pass outputs are semantically equal to
            # the oracle dumps but textually different, and some passes are
            # spelling-sensitive (observed SIGSEGV on the chained-output
            # spelling).  Only the UNEDITED base lineage may re-anchor — an
            # edited lineage must chain pass outputs or the re-anchoring would
            # silently discard the edits.
            if not self.edited and meta.get("oracle_state"):
                state = meta["oracle_state"]
            else:
                state = normalize_target_attr(out.read_text(), self.target)
        return state, None


def candidates_for(arg: str, options_table: dict[str, list[str]] | None = None,
                   occurrence: int = 0, hint: str | None = None) -> list[str]:
    """Option candidates for the occurrence-th invocation of the pass: the
    expansion hint (the driver's actual form) first, then the table's
    occurrence-indexed variant, then EVERY table variant, then bare, then
    the semantic repairs.

    The table variants (assembled-pipeline occurrences or reproducer
    variants) are a SUPERSET of the dump-bearing occurrences — a pass may
    run without changing anything, so the occurrence index alone cannot
    pick the right one; the replay scores each candidate and the dump
    comparison picks.  The occurrence-indexed variant leads only because
    when the index does align it breaks early on score 0."""
    variants = (options_table or {}).get(arg, [])
    primary = variants[min(occurrence, len(variants) - 1)] if variants else ""
    candidates = []
    for opts in (hint or "", primary, *variants, "",
                 *REPAIR_CANDIDATES.get(arg, ())):
        if opts not in candidates:
            candidates.append(opts)
    return candidates


def parse_reproducer(text: str) -> dict[str, list[str]]:
    """Extract {pass_arg: [option variants in execution order]} from a
    crash-reproducer pipeline string."""
    match = re.search(r'pipeline: "(.*?)",', text, re.S)
    if not match:
        match = re.search(r"pipeline: '(.*?)',", text, re.S)
    if not match:
        return {}
    ordered = []
    s = match.group(1)
    i, n = 0, len(s)

    def read_name(i):
        m = re.match(r"[A-Za-z0-9_.-]+", s[i:])
        return m.group(0), i + len(m.group(0))

    def parse_block():
        nonlocal i
        while i < n:
            c = s[i]
            if c in " \n\t,":
                i += 1
                continue
            if c == ")":
                i += 1
                return
            name, i = read_name(i)
            if i < n and s[i] == "(":
                i += 1
                parse_block()
                continue
            opts = ""
            if i < n and s[i] == "{":
                j = s.index("}", i)
                opts = s[i + 1:j].strip()
                i = j + 1
            ordered.append((name, opts))

    parse_block()
    table: dict[str, list[str]] = {}
    for name, opts in ordered:
        variants = table.setdefault(name, [])
        if opts not in variants:
            variants.append(opts)
    return table


def capture_options(command: list[str], input_bytes: bytes, artifacts_dir: Path,
                    timeout_s: int = 1800) -> dict[str, str]:
    """Recover the driver's per-pass option construction.

    Runs the captured command with a crash-reproducer flag and an induced
    failure (zero AI-core count cannot satisfy the blockify budget); the
    reproducer then contains the failing pass manager's full pipeline string
    with every pass option.  Kernel-independent: the string is the driver's
    fixed assembly for the captured flag set.  Returns {} when the induction
    does not crash.
    """
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    input_path = artifacts_dir / "kernel.ttadapter.mlir"
    input_path.write_bytes(input_bytes)
    patched = patch_compiler_cmd(command, input_path, artifacts_dir / "kernel.o",
                                 artifacts_dir / "save-temps")
    patched[:] = [arg for arg in patched if arg != "--mlir-print-ir-after-failure"]
    repro = artifacts_dir / "reproducer.yaml"
    insert_at = patched.index("-o")
    patched.insert(insert_at, f"--mlir-pass-pipeline-crash-reproducer={repro}")
    for k, arg in enumerate(patched):
        if arg.startswith("--custom-aic-number="):
            patched[k] = "--custom-aic-number=0"
    (artifacts_dir / "cmd.induced.txt").write_text(shlex.join(patched) + "\n")
    env = os.environ.copy()
    env["PATH"] = str(Path(patched[0]).parent) + os.pathsep + env["PATH"]
    try:
        subprocess.run(patched, capture_output=True, text=True, timeout=timeout_s,
                       env=env, cwd=str(artifacts_dir))
    except subprocess.TimeoutExpired:
        pass
    if not repro.is_file():
        return {}
    table = parse_reproducer(repro.read_text(errors="replace"))
    # the reproducer describes the INDUCED run: reconcile the perturbed flag
    # values (custom-aic-number=0) with the genuine captured command's
    for key in ("custom-aic-number", "custom-aiv-number", "target"):
        genuine = next((arg.split("=", 1)[1] for arg in command
                        if arg.startswith(f"--{key}=")), None)
        if genuine is None:
            continue
        for name, variants in table.items():
            table[name] = [re.sub(rf"{key}=\S*", f"{key}={genuine}", v)
                           if re.search(rf"{key}=\S+", v) else v for v in variants]
    (artifacts_dir / "options.json").write_text(json.dumps(table, indent=1))
    return table


@dataclass
class ChainStep:
    index: int          # 1-based; state after this invocation
    arg: str
    opts: str
    level: int
    score: int | None   # canonical diff vs the oracle dumps (0 = faithful);
                        # None for inserted passes (no oracle)
    status: str = "accepted"   # accepted | review | edited
    oracle_files: list[str] = field(default_factory=list)
    inserted: bool = False
    unreplayable: bool = False
    oracle_state: str = ""     # the genuine state after an unreplayable step
    replay_group: list[int] | None = None  # [N-1, N]: replayed as a group
                                           # with the previous step's pass

    def meta(self) -> dict:
        meta = {
            "index": self.index, "arg": self.arg, "opts": self.opts,
            "level": self.level, "score": self.score, "status": self.status,
            "oracle_files": self.oracle_files, "inserted": self.inserted,
            "unreplayable": self.unreplayable,
        }
        if self.oracle_state:
            meta["oracle_state"] = self.oracle_state
        if self.replay_group:
            meta["replay_group"] = self.replay_group
        meta["via"] = ("oracle" if self.unreplayable
                       else f"group[{self.replay_group[0]}-{self.replay_group[-1]}]"
                       if self.replay_group else "standalone")
        return meta


def run_capture(command: list[str], input_bytes: bytes, artifacts_dir: Path,
                timeout_s: int = 1800) -> str:
    """Re-run the captured compiler with IR-print/statistics flags added.

    The flags are byte-neutral for the emitted object (verified separately);
    their combined stdout+stderr carries the per-pass dump sections.
    """
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    input_path = artifacts_dir / "kernel.ttadapter.mlir"
    input_path.write_bytes(input_bytes)
    patched = patch_compiler_cmd(command, input_path, artifacts_dir / "kernel.o",
                                 artifacts_dir / "save-temps")
    # --mlir-print-ir-after-failure suppresses the after-all instrumentation
    patched[:] = [arg for arg in patched if arg != "--mlir-print-ir-after-failure"]
    insert_at = patched.index("-o")
    for flag in reversed(OPT_PRINT_FLAGS):
        patched.insert(insert_at, flag)
    (artifacts_dir / "cmd.captured.txt").write_text(shlex.join(command) + "\n")
    (artifacts_dir / "cmd.patched.txt").write_text(shlex.join(patched) + "\n")
    env = os.environ.copy()
    env["PATH"] = str(Path(patched[0]).parent) + os.pathsep + env["PATH"]
    proc = subprocess.run(patched, capture_output=True, text=True, timeout=timeout_s,
                          env=env, cwd=str(artifacts_dir))
    (artifacts_dir / "capture.stdout.txt").write_text(proc.stdout)
    (artifacts_dir / "capture.stderr.txt").write_text(proc.stderr)
    if not BANNER_RE.search(proc.stdout + proc.stderr):
        raise RuntimeError(
            f"capture produced no per-pass dumps (compiler exit {proc.returncode}); "
            f"see {artifacts_dir / 'capture.stderr.txt'}")
    return proc.stdout + proc.stderr


GROUP_WINDOW_MAX = 2  # extra predecessors tried: pair [n-1, n], then triple [n-2, n-1, n]


FUNC_DEF_RE = re.compile(r"(?:func|llvm)\.func(?:\s+\w+)*\s+(@[A-Za-z0-9_]+)")


def _revert_untouched_funcs(our_text: str, input_text: str,
                            invocation: dict) -> str:
    """Revert the bodies of functions this invocation's occurrences did not
    process (see _occurrence_keep_set): functions a replayed func-level
    pass may still have rewritten although the driver's occurrences never
    reached them — where a pass's effect is not confluent with the passes
    between occurrences, those rewrites are IR the driver never had at
    that point (observed: normalize-to-tensor's alloc_tensor copies landing
    on mix_aiv two occurrences early and derailing the whole bufferization
    chain).  Non-void functions cannot be stubbed for the run, so this
    output-side revert is their only guard; stubbed functions are restored
    by the caller either way."""
    keep = _occurrence_keep_set(invocation)
    if keep is None:
        return our_text
    blocks = {}
    for match in FUNC_DEF_RE.finditer(input_text):
        sym = match.group(1)
        if sym in keep:
            continue
        body = extract_func(input_text, sym)
        if body is not None:
            blocks[sym] = body
    if not blocks:
        return our_text
    return restore_functions(our_text, input_text, blocks)


def _occurrence_keep_set(invocation: dict) -> set[str] | None:
    """The functions the driver's occurrences for this invocation processed:
    the func-level (level 2) dump set.  None when the scope cannot be
    determined (module-level, inserted, or a dump without a symbol)."""
    if invocation.get("level") != 2 or invocation.get("inserted"):
        return None
    dumps = invocation.get("dumps") or []
    if not dumps:
        return None
    keep = set()
    for d in dumps:
        sym = func_symbol(strip_ir(d["text"]))
        if sym is None:
            return None
        keep.add(sym)
    return keep


def _replay_standalone(opt_bin, state_path, invocation, options_table, occurrence,
                       out_path, target):
    """Strategy 1 — isolated replay at both nestings, trying the reproducer
    variant, bare and the semantic repairs.  Returns (best, error) with
    best=(score, opts, our_text) or None.

    For func-level (level 2) invocations each candidate runs in TWO
    contexts, best score wins: the full module (some passes read sibling
    functions — e.g. mark-stride-align marks an alloc whose evidence sits
    behind a call), and the op-major scope (every non-dumped function
    stubbed for the run — the driver's occurrence never touches them, and
    their not-yet-ready IR can fail or crash passes the driver only feeds
    them at a later occurrence, the analyze-vector-layout class)."""
    best = None
    error = None
    hint = invocation.get("opts") or None
    state_text = state_path.read_text()
    keep = _occurrence_keep_set(invocation)
    contexts = [(state_path, {})]
    if keep is not None:
        stubbed, pre_blocks = stubbed_view(state_text, [invocation["arg"]],
                                           keep=keep)
        if pre_blocks:
            pre_path = out_path.parent / (out_path.name + ".occ-in.mlir")
            pre_path.write_text(stubbed)
            contexts.append((pre_path, pre_blocks))
    for opts in candidates_for(invocation["arg"], options_table, occurrence,
                               hint):
        done = False
        for run_state_path, pre_blocks in contexts:
            ok, error = run_opt(opt_bin, run_state_path, invocation["arg"],
                                opts, invocation["level"], out_path, target)
            if not ok:
                continue
            our_text = out_path.read_text()
            if pre_blocks:
                our_text = restore_functions(our_text, state_text, pre_blocks)
            our_text = _revert_untouched_funcs(our_text, state_text, invocation)
            score = (None if invocation.get("inserted")
                     else invocation_score(our_text, invocation,
                                           alias_defs(state_text)))
            if best is None or score is None or (best[0] is not None and score < best[0]):
                best = (score, opts, our_text)
            if score == 0 or score is None:
                # An inserted pass has no dumps to score against: its FIRST
                # working form (the expansion hint = the driver's actual
                # options) is the one the pipeline ran — letting later
                # candidates overwrite it replays the bare form and silently
                # diverges the lineage (wrong target/core-count downstream).
                done = True
                break
        if done:
            break
    return best, error


def _replay_group_search(opt_bin, steps, steps_dir, n, invocation, options_table,
                         occurrence, out_path, target, input_text):
    """Strategy 2 — the driver runs pass sequences as GROUPS inside one
    -pass-pipeline; some passes (the analyze-vector-layout class) only succeed
    there: their analysis depends on in-pass-manager state the group preserves
    and an isolated replay loses.  Grow the window backwards while every
    member replayed at the same level: pair [n-1, n], then triple
    [n-2, n-1, n], each run as ONE pipeline over the state that fed its first
    pass.  Returns (best, window, error): best=(score, opts, our_text) or None,
    window=[start..n] indices or None."""
    best = None
    error = None
    for size in range(1, GROUP_WINDOW_MAX + 1):
        start = n - size
        if start < 1:
            break
        members = [m for m in steps if start <= m.index < n]
        if len(members) != size:
            continue
        if any(m.unreplayable or m.inserted or m.level != invocation["level"]
               for m in members):
            continue
        if start == 1:
            start_text = input_text
        else:
            state_file = steps_dir / f"{start - 1:03d}-state.mlir"
            if not state_file.is_file():
                continue
            start_text = state_file.read_text()
        window_in = steps_dir / f"{start - 1:03d}-window-in.mlir"
        window_in.write_text(start_text)
        for opts in candidates_for(invocation["arg"], options_table, occurrence):
            metas = ([{"arg": m.arg, "opts": m.opts} for m in members]
                     + [{"arg": invocation["arg"], "opts": opts}])
            ok, error = run_opt_window(opt_bin, window_in, metas,
                                       invocation["level"], out_path, target)
            if not ok:
                continue
            our_text = out_path.read_text()
            score = invocation_score(our_text, invocation, alias_defs(start_text))
            if best is None or score < best[0]:
                best = (score, opts, our_text)
            if score == 0:
                break
        if best is not None:
            return best, list(range(start, n + 1)), error
    return None, None, error


def _command_flag(command: list[str], name: str) -> str | None:
    """Value of --name=VALUE in the captured compiler command, else None."""
    prefix = name + "="
    for arg in command:
        if arg.startswith(prefix):
            return arg[len(prefix):]
    return None


def _invisible_occurrences(invocations: list[dict],
                           stage_pipelines: dict[str, list[dict]] | None
                           ) -> dict[str, bool]:
    """{pass arg: the pipelines run it more often than the dumps show} —
    the extra occurrences change no IR (no dump banner) and the structural
    insertions exist to reproduce their effects.  The m1024 pipeline runs
    hivm-infer-func-core-type twice with no dump of its own (the
    INSERT_BEFORE rule fires), but hacc-append-device-spec exactly once,
    matching its dump — so the HFusionToHIVM re-append rule must NOT add a
    second occurrence before convert-hfusion-to-hivm (the S8-era kernels
    it was written for show an invisible re-append there)."""
    pipeline_counts: dict[str, int] = {}
    for stage in (stage_pipelines or {}).values():
        for elem in stage:
            pipeline_counts[elem["arg"]] = pipeline_counts.get(elem["arg"], 0) + 1
    dump_counts: dict[str, int] = {}
    for invocation in invocations:
        dump_counts[invocation["arg"]] = dump_counts.get(invocation["arg"], 0) + 1
    return {arg: count > dump_counts.get(arg, 0)
            for arg, count in pipeline_counts.items()}


def _expand_invocations(invocations: list[dict],
                        command: list[str],
                        stage_pipelines: dict[str, list[dict]] | None = None
                        ) -> list[dict]:
    """Expand with the driver's invisible passes (no dumps of their own).

    Beyond the static INSERT_BEFORE rules, the HFusionToHIVM stage re-appends
    the device spec with the command's core counts and runs the conversion in
    macro-instr mode when the driver compiled triton kernels — a bare
    standalone replay of the conversion keeps the raw hacc.target and lowers
    matmul to hir.matmul instead of hir.mmadL1.

    Option handling: when stage_pipelines is given (captures run with
    --bishengir-print-pass-pipeline), every pass's option candidates come
    from the driver's assembled pipelines via pipeline_options_table — the
    per-pass hints below are NOT applied, so the replay follows the driver's
    construction kernel-agnostically instead of per-kernel guesses.  The
    CAVEAT_CXX_OPTION_PASSES are the exception: their printed values are
    CLI defaults, so their hand hints stay unconditional.  Without
    stage_pipelines (captures predating the flag) the hints run as the
    legacy fallback.
    """
    expanded = []
    # not just None: a capture without pipeline lines (pre-flag binary or a
    # fake toolchain) parses to {} and must keep the legacy behavior too
    legacy_hints = not stage_pipelines
    invisible = _invisible_occurrences(invocations, stage_pipelines)
    device_spec_opts = None
    target = _command_flag(command, "--target")
    if target:
        parts = [f"target={target}"]
        aic = _command_flag(command, "--custom-aic-number")
        aiv = _command_flag(command, "--custom-aiv-number")
        if aic:
            parts.append(f"custom-aic-number={aic}")
        if aiv:
            parts.append(f"custom-aiv-number={aiv}")
        device_spec_opts = " ".join(parts)
    macro_mode = (_command_flag(command, "--enable-triton-kernel-compile")
                  in ("true", "True", "1"))
    mark_core_type_occurrence = 0
    decompose_occurrence = 0
    anchors_occurrence = 0
    for idx, invocation in enumerate(invocations):
        rule = INSERT_BEFORE.get(invocation["arg"])
        if rule and (legacy_hints or invisible.get(rule[0])):
            expanded.append({"arg": rule[0], "opts": rule[1], "level": 1,
                             "dumps": [], "inserted": True})
        if legacy_hints and invocation["arg"] == "hivm-mark-real-core-type":
            # The regbase pipeline always calls this pass in marking/cleanup
            # PAIRS (markCoreTypeOpts then markCoreTypeOpts(remove=true) —
            # four pairs in HIVMRegbasePipelines).  Odd occurrences are the
            # cleanups: replaying them bare runs the marking form instead and
            # leaves every stamp the driver's dump has stripped.
            # Legacy fallback — the assembled pipeline carries the true
            # per-occurrence values (the constructor mirrors them).
            if mark_core_type_occurrence % 2 == 1:
                invocation = dict(invocation)
                prior = invocation.get("opts") or ""
                hint = "remove-core-type-attrs=true"
                if hint not in prior:
                    invocation["opts"] = (prior + " " + hint).strip()
            mark_core_type_occurrence += 1
        if invocation["arg"] == "hacc-append-device-spec" and device_spec_opts:
            # The driver's own spec passes run with the command's resolved
            # target and core counts; a bare replay keeps the pipeline input's
            # raw hacc.target (e.g. Ascend950PR_9579) where the driver wrote
            # the resolved value — a canon-invisible drift that derails
            # target-sensitive passes downstream.
            invocation = dict(invocation)
            prior = invocation.get("opts") or ""
            if "target=" not in prior:
                invocation["opts"] = (prior + " " + device_spec_opts).strip()
        if device_spec_opts and invocation["arg"] == "convert-hfusion-to-hivm" \
                and (legacy_hints or invisible.get("hacc-append-device-spec")):
            # Legacy: the driver's HFusionToHIVM stage re-appends the device
            # spec before the conversion (S8-era kernels) and the conversion
            # runs in macro-instr map mode.  Pipeline mode: the re-append
            # only fires when the pipelines show more device-spec instances
            # than the dumps do; mm-map-mode=macro_instr arrives through the
            # options table instead (the pipeline prints it).
            expanded.append({"arg": "hacc-append-device-spec",
                             "opts": device_spec_opts, "level": 1,
                             "dumps": [], "inserted": True})
            if macro_mode:
                invocation = dict(invocation)
                prior = invocation.get("opts") or ""
                invocation["opts"] = (prior + " mm-map-mode=macro_instr").strip()
        if legacy_hints and (invocation["arg"] == "hivm-cross-core-gss"
                and idx + 1 < len(invocations)
                and invocations[idx + 1]["arg"] == "hivm-insert-anchors-and-backup"):
            # The delayed cross-core flow's STEP 1 runs the solver with the
            # CV patterns off (HIVMRegbasePipelines:
            # crossCoreGSSOptions.enableCVPatterns = false); a bare replay
            # leaves the default on and generates multi-buffer counter math
            # the driver's dump never contains.
            # Legacy fallback — the assembled pipeline carries
            # enable-cv-patterns=false (constructor-mirrored).
            invocation = dict(invocation)
            prior = invocation.get("opts") or ""
            hint = "enable-cv-patterns=false"
            if hint not in prior:
                invocation["opts"] = (prior + " " + hint).strip()
        if invocation["arg"] == "tensor-copy-insertion":
            # CAVEAT_CXX_OPTION_PASSES: the printed pipeline shows the CLI
            # defaults here, not the effective values (the constructor takes
            # the shared OneShotBufferizationOptions without mirroring them
            # into the tblgen members), so this hint stays unconditional.
            # The driver's bufferization pipeline constructs
            # OneShotBufferizationOptions with allowReturnAllocsFromLoops,
            # allowUnknownOps and bufferizeFunctionBoundaries = true and
            # AnalysisHeuristic::TopDown (HIVMBufferizationPipeline.cpp);
            # the pass defaults differ (false/false/false/bottom-up), which
            # moves where RaW-conflict copies land — our replay inserted
            # alloc_tensor copies before scf.for iter_args the driver left
            # in place.
            invocation = dict(invocation)
            prior = invocation.get("opts") or ""
            hint = ("allow-return-allocs-from-loops=true allow-unknown-ops=true "
                    "bufferize-function-boundaries=true analysis-heuristic=top-down")
            if hint not in prior:
                invocation["opts"] = (prior + " " + hint).strip()
        if legacy_hints and invocation["arg"] == "convert-vector-to-hivmave":
            # The AVE pipeline wires ConvertVectorToHIVMAVEOptions
            # .enableTritonCompile =
            # hivmAVEPipelineOptions.enableTritonKernelCompile
            # (HIVMAVEPipelines.cpp); the pass default is false, and the
            # flag changes the RMW-reduction conversion (step 137: ours
            # emitted a vload <BRC_B32> + cast chain feeding the reduction,
            # the driver's a direct reduction + masked_store <ONEPT_B32>).
            # Legacy fallback — the assembled pipeline carries the true
            # value (constructor-mirrored).
            invocation = dict(invocation)
            prior = invocation.get("opts") or ""
            triton = _command_flag(command, "--enable-triton-kernel-compile")
            hint = f"enable-triton-compile={(triton or 'true').lower()}"
            if hint not in prior:
                invocation["opts"] = (prior + " " + hint).strip()
        if legacy_hints and invocation["arg"] == "hivm-insert-anchors-and-backup":
            # The driver runs the pass twice: the first occurrence stamps
            # anchors and creates the backup; the second runs in the
            # self-inverse cleanup mode that erases both artifacts before
            # lowering (InsertAnchorsAndBackup.cpp).  A bare replay of the
            # second occurrence re-inserts anchors instead (step 109,
            # score 549).
            # Legacy fallback — the assembled pipeline carries cleanup=true
            # on the cleanup occurrence (constructor-mirrored).
            if anchors_occurrence >= 1:
                invocation = dict(invocation)
                prior = invocation.get("opts") or ""
                hint = "cleanup=true"
                if hint not in prior:
                    invocation["opts"] = (prior + " " + hint).strip()
            anchors_occurrence += 1
        if legacy_hints and invocation["arg"] == "hivm-aggregated-decompose-op":
            # The driver's post-bufferization pipeline runs this pass once
            # per DecomposePhase (HIVMPipelines.cpp: before-hivm-align,
            # after-recognize-deinterleave, after-recognize-broadcast,
            # after-hivm-align, after-infer-hivm-data-layout); each op
            # carries its own phase and only the matching occurrence
            # decomposes it (ND2NZOp::getDecomposePhase =
            # after-infer-hivm-data-layout).  A bare replay runs
            # NO_CONSTRAINT, which decomposes only no-constraint ops — the
            # nd2nz init_condition extraction never happens.  Only the
            # dump-bearing occurrences are visible in the stream; this
            # kernel's mapping is [before-hivm-align,
            # after-infer-hivm-data-layout].
            # Legacy fallback — the assembled pipeline carries the true
            # phase of EVERY occurrence (constructor-mirrored), including
            # the invisible ones this occurrence-indexed guess cannot see.
            invocation = dict(invocation)
            prior = invocation.get("opts") or ""
            phase = ("before-hivm-align" if decompose_occurrence == 0
                     else "after-infer-hivm-data-layout")
            hint = f"decompose-phase={phase}"
            if hint not in prior:
                invocation["opts"] = (prior + " " + hint).strip()
            decompose_occurrence += 1
        if invocation["arg"] == "bufferize-module-op":
            # CAVEAT_CXX_OPTION_PASSES: the printed pipeline shows the CLI
            # defaults here, not the effective values (same shared
            # OneShotBufferizationOptions, not mirrored), so this hint
            # stays unconditional.
            # The same OneShotBufferizationOptions object feeds
            # bufferize-module-op: setFunctionBoundaryTypeConversion(
            # IdentityLayoutMap) (HIVMBufferizationPipeline.cpp) maps to the
            # CLI spelling below; the pass default infer-layout-map
            # manufactures dynamic layout maps at function boundaries.
            invocation = dict(invocation)
            prior = invocation.get("opts") or ""
            hint = "function-boundary-type-conversion=identity-layout-map"
            if hint not in prior:
                invocation["opts"] = (prior + " " + hint).strip()
        if legacy_hints and invocation["arg"] == "hivm-bind-workspace-arg":
            # The driver's hivmWorkspacePipeline constructs the pass with
            # options.enableSubWorkspace = true (HIVMRegbasePipelines) —
            # the sub-workspace argument insertion the dumps show.  The
            # pass's own default is false, so a bare replay inserts
            # nothing and every later workspace consumer diverges.
            # Legacy fallback — the assembled pipeline carries the true
            # per-occurrence value (constructor-mirrored): the early
            # BiShengHIR occurrence runs {false}, the workspace-stage one
            # {true}.
            invocation = dict(invocation)
            prior = invocation.get("opts") or ""
            hint = "enable-sub-workspace=true"
            if hint not in prior:
                invocation["opts"] = (prior + " " + hint).strip()
        if legacy_hints and invocation["arg"] == "hivm-mark-multi-buffer":
            # Legacy fallback — the assembled pipeline carries the true
            # per-occurrence options (constructor-mirrored); this command-
            # derived reconstruction predates the pipeline dump.
            hint_parts = []
            auto = _command_flag(command, "--enable-auto-multi-buffer")
            if auto is not None:
                hint_parts.append("enable-auto=" + auto.lower())
            limit = _command_flag(command, "--limit-auto-multi-buffer-of-local-buffer")
            if limit is not None:
                hint_parts.append(
                    f"limit-auto-multi-buffer-of-local-buffer={limit}")
            # The regbase driver constructs the pass with pipeline-option
            # values whose defaults differ from the pass's own defaults:
            # limit-mix-auto-multi-buffer-buffer=no-limit,
            # set-workspace-multibuffer=2 (A5 double-buffer), and
            # enable-preload=true (the A5 preload mode) — the pass defaults
            # are only-cube / 4 / false, which skips the preload buffer marks
            # and derails the sync-solver stages that read them.
            mix = _command_flag(command, "--limit-auto-multi-buffer-buffer")
            hint_parts.append(f"limit-mix-auto-multi-buffer-buffer={mix or 'no-limit'}")
            ws = _command_flag(command, "--set-workspace-multibuffer")
            hint_parts.append(f"set-workspace-multibuffer={ws or '2'}")
            preload = _command_flag(command, "--enable-preload") or "true"
            hint_parts.append(f"enable-preload={preload.lower()}")
            mode = _command_flag(command, "--multibuffer-mode")
            if mode:
                hint_parts.append(f"multibuffer-mode={mode}")
            invocation = dict(invocation)
            prior = invocation.get("opts") or ""
            invocation["opts"] = (prior + " " + " ".join(hint_parts)).strip()
        expanded.append(invocation)
    return expanded


def capture_chain(work_dir: Path, command: list[str], input_bytes: bytes,
                  opt_bin: Path, target: str | None = None) -> dict:
    """Build the checkpoint chain: replay every invocation, keep the genuine
    (oracle-advanced) state after each, score our replay against the oracles."""
    artifacts = work_dir / "optchain-build"
    options_table = capture_options(command, input_bytes, artifacts / "options-probe")
    output = run_capture(command, input_bytes, artifacts)
    # the driver's assembled per-stage pipelines (ground truth for option
    # candidates; also stripped from the stream by split_dumps)
    stage_pipelines = parse_stage_pipelines(output)
    pipeline_table = pipeline_options_table(stage_pipelines)
    # pipeline variants first per pass: they are the driver's actual
    # construction; the reproducer-derived variants stay as fallback
    for arg, variants in pipeline_table.items():
        known = options_table.get(arg, [])
        options_table[arg] = variants + [v for v in known if v not in variants]
    dumps = split_dumps(output)
    invocations = collapse(dumps)
    if not invocations:
        raise RuntimeError("no pass invocations found in the capture output")
    # expand with the driver's invisible passes (no dumps of their own)
    invocations = _expand_invocations(invocations, command, stage_pipelines)

    steps_dir = artifacts / "steps"
    steps_dir.mkdir(parents=True, exist_ok=True)
    state = input_bytes.decode(errors="replace")
    steps: list[ChainStep] = []
    occurrences: dict[str, int] = {}
    for n, invocation in enumerate(invocations, start=1):
        state_path = steps_dir / f"{n:03d}-in.mlir"
        state_path.write_text(state)
        out_path = steps_dir / f"{n:03d}-out.mlir"
        occurrence = occurrences.get(invocation["arg"], 0)
        occurrences[invocation["arg"]] = occurrence + 1
        best, error = _replay_standalone(opt_bin, state_path, invocation,
                                         options_table, occurrence, out_path, target)
        group_meta = None
        if best is None and not invocation.get("inserted"):
            best, group_meta, error = _replay_group_search(
                opt_bin, steps, steps_dir, n, invocation, options_table,
                occurrence, out_path, target,
                input_bytes.decode(errors="replace"))
        if best is not None:
            score, opts, _ = best
            state = normalize_target_attr(best[2], target)
            steps.append(ChainStep(
                index=n, arg=invocation["arg"], opts=opts,
                level=invocation["level"], score=score,
                oracle_files=[d["arg"] for d in invocation["dumps"]],
                inserted=bool(invocation.get("inserted")),
                unreplayable=False, oracle_state=state,
                replay_group=group_meta,
            ))
            (steps_dir / f"{n:03d}-state.mlir").write_text(state)
            if group_meta:
                print(f"[aof] step {n} ({invocation['arg']}): replayed via group "
                      f"[{group_meta[0]}-{group_meta[-1]}]")
            continue
        if not invocation.get("inserted"):
            # Strategy 3 — oracle advance: the driver runs some passes through
            # internal context plain bishengir-opt cannot reproduce (e.g.
            # hivm-split-mix-kernel's AIC/AIV split crashes standalone even on
            # the genuine state).  Record the step as unreplayable and advance
            # with the genuine dump.
            for dump in invocation["dumps"]:
                if invocation["level"] == 1:
                    state = strip_ir(dump["text"])
                else:
                    state = apply_fragment(state, dump["text"])
            (steps_dir / f"{n:03d}-state.mlir").write_text(state)
            steps.append(ChainStep(
                index=n, arg=invocation["arg"], opts="", level=invocation["level"],
                score=None, oracle_files=[d["arg"] for d in invocation["dumps"]],
                inserted=False, unreplayable=True, oracle_state=state,
            ))
            print(f"[aof] step {n} ({invocation['arg']}): unreplayable via bishengir-opt "
                  f"({str(error)[:120]}); oracle-advanced")
            continue
        raise RuntimeError(
            f"step {n} ({invocation['arg']}): every option candidate failed; "
            f"last error: {error}")

    chain = {
        "input_sha256": hashlib.sha256(input_bytes).hexdigest(),
        "steps": [step.meta() for step in steps],
        "snapshot_step": snapshot_step(steps),
        "command": command,
        "options_source": ("pipeline+reproducer" if stage_pipelines else
                           "reproducer") if options_table else "bare+repairs",
        "module_attrs": _final_module_attrs(dumps),
    }
    return chain


def _final_module_attrs(dumps: list[dict]) -> str | None:
    """The genuine final module-attributes line, harvested from the capture.

    The hivm.*_bitcode link attributes are assigned by driver configuration
    (no pass materializes them standalone), so the hivmc-entry snapshot is
    completed with the genuine line before the finishing compile.
    """
    for dump in reversed(dumps):
        if dump_scope(dump["text"]) != 1 or "hivm.aiv_bitcode" not in dump["text"]:
            continue
        for line in dump["text"].splitlines():
            if line.startswith("module attributes {"):
                return line
    return None


def ensure_module_attrs(state: str, module_attrs: str | None) -> str:
    """Complete the snapshot's module header with the genuine link attributes."""
    if not module_attrs or "hivm.aiv_bitcode" in state:
        return state
    lines = state.splitlines()
    for k, line in enumerate(lines):
        if line.startswith("module attributes {"):
            lines[k] = module_attrs
            break
    return "\n".join(lines)


def snapshot_step(steps: list[ChainStep]) -> int:
    """The 1-based step whose state hivmc accepts as the handoff module."""
    for step in reversed(steps):
        if step.arg in HIVMC_ENTRY_ARGS:
            return step.index
    return steps[-1].index if steps else 0


def _state_bytes(store, name: str) -> bytes:
    return store.read_any(name)


def validate_step(work_dir: Path, store, step_index: int, *, opt_bin: Path,
                  hivmc_cmd: list[str], stock_sha256: str, timeout_s: int = 600) -> dict:
    """Finish the compilation from a checkpoint state and compare the object.

    Replays the remaining invocations from the checkpoint's state, advancing
    with our own outputs (no oracles), then compiles the hivmc-entry snapshot
    with the recorded hivmc command.
    """
    chain = store.read_any("optchain/chain")
    steps = chain["steps"]
    if step_index < 0 or step_index > len(steps):
        raise SystemExit(f"step {step_index} out of range (0..{len(steps)})")
    artifacts = work_dir / "optchain-validate" / f"step-{step_index:03d}"
    artifacts.mkdir(parents=True, exist_ok=True)
    state = _state_bytes(store, f"optchain/step-{step_index:03d}.mlir").decode(errors="replace")
    _state, failed = Replayer(steps, opt_bin, artifacts, edited=True,
                              file_prefix="state").run(state, step_index, len(steps))
    failed_at = failed["failed_at"] if failed else None
    error = f"bishengir-opt failed at step {failed['failed_at']} ({failed['arg']}): {failed['error']}" if failed else None
    verdict = {"step": step_index, "failed_at": failed_at, "error": error}
    if failed_at is not None:
        verdict["verdict"] = "invalid"
        store_current(work_dir, step_index, verdict)
        return verdict
    snapshot = ensure_module_attrs(state, chain.get("module_attrs"))
    snapshot_path = artifacts / "snapshot.mlir"
    snapshot_path.write_text(snapshot)
    result = _hivmc_compile(hivmc_cmd, snapshot_path, artifacts / "snapshot.o", timeout_s)
    verdict.update(result)
    if result["verdict"] == "failed":
        verdict["verdict"] = "invalid"
    elif result.get("sha256") == stock_sha256:
        verdict["verdict"] = "identity"
    else:
        verdict["verdict"] = "divergent"
    store_current(work_dir, step_index, verdict)
    return verdict


def advance_chain(steps: list[dict], state_text: str, from_step: int, to_step: int,
                  opt_bin: Path, work_dir: Path, target: str | None = None,
                  reanchor: bool = True) -> tuple[str, dict | None]:
    """Replay steps from_step+1..to_step from a lineage state (Replayer BASE
    mode when reanchor, EDITED mode otherwise).  Returns (state, failed) with
    failed=None on success, else the failing step's index/arg/error."""
    return Replayer(steps, opt_bin, work_dir, target, edited=not reanchor) \
        .run(state_text, from_step, to_step)


def finish_chain(steps: list[dict], state_text: str, from_step: int, module_attrs: str | None,
                 opt_bin: Path, hivmc_cmd: list[str], stock_sha256: str, work_dir: Path,
                 timeout_s: int = 900, target: str | None = None) -> dict:
    """THE acceptance criterion: replay the whole remainder from a candidate
    state, complete the module header, compile with hivmc and compare the
    object against the stock npubin."""
    crossed = [m["index"] for m in steps
               if m.get("unreplayable") and m["index"] > from_step]
    if crossed:
        return {"verdict": "invalid",
                "error": (f"candidate verification would cross unreplayable pass "
                          f"step {crossed[0]} ({next(m['arg'] for m in steps if m['index'] == crossed[0])}); "
                          f"edit boundaries must lie after it")}
    # Candidate replay: chain pass outputs (no oracle re-anchoring) so the
    # edit propagates through every remaining pass (Replayer EDITED mode).
    snapshot_text, failed = Replayer(steps, opt_bin, work_dir, target,
                                     edited=True, file_prefix="finish") \
        .run(state_text, from_step, len(steps))
    if failed is not None:
        return {"verdict": "invalid", **failed}
    snapshot = ensure_module_attrs(snapshot_text, module_attrs)
    work = Path(work_dir)
    snap = work / "finish-snapshot.mlir"
    snap.write_text(snapshot)
    result = _hivmc_compile(hivmc_cmd, snap, work / "finish.o", timeout_s)
    verdict = dict(result)
    if result["verdict"] == "failed":
        verdict["verdict"] = "invalid"
    elif result.get("sha256") == stock_sha256:
        verdict["verdict"] = "identity"
    else:
        verdict["verdict"] = "divergent"
    verdict["snapshot"] = str(snap)
    return verdict


def store_current(work_dir: Path, step_index: int, verdict: dict):
    """Persist the validation verdict next to the artifacts for inspection."""
    path = work_dir / "optchain-validate" / f"step-{step_index:03d}" / "verdict.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(verdict, indent=1))


def _hivmc_compile(hivmc_cmd: list[str], module_path: Path, output_path: Path,
                   timeout_s: int) -> dict:
    cmd = list(hivmc_cmd)
    cmd[1] = str(module_path)
    cmd[cmd.index("-o") + 1] = str(output_path)
    cmd += hivmc_bitcode_args(module_path.read_bytes())
    env = hivmc_back_end_env(os.environ)
    env["PATH"] = str(Path(cmd[0]).parent) + os.pathsep + env["PATH"]
    try:
        proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout_s)
    except subprocess.TimeoutExpired:
        return {"verdict": "failed", "error": f"hivmc timed out after {timeout_s}s"}
    except OSError as exc:
        return {"verdict": "failed", "error": f"could not execute hivmc: {exc}"}
    log = ((proc.stderr or "") + (proc.stdout or ""))[-4000:]
    if proc.returncode != 0 or not output_path.is_file() or output_path.stat().st_size == 0:
        return {"verdict": "failed", "error": f"hivmc failed (exit {proc.returncode})", "log": log}
    return {
        "verdict": "compiled",
        "sha256": hashlib.sha256(output_path.read_bytes()).hexdigest(),
        "log": log,
    }


def status_table(chain: dict) -> str:
    lines = ["step  arg                                    opts  score  status",
             "----  -------------------------------------  ----  -----  -------"]
    for meta in chain["steps"]:
        score = "-" if meta["score"] is None else str(meta["score"])
        mark = "*" if meta.get("inserted") else " "
        lines.append(f"{meta['index']:>4}  {meta['arg']:<37}  "
                     f"{'yes' if meta['opts'] else '-':<4}  "
                     f"{score:>5}  {meta['status']}{mark}")
    lines.append(f"\nsnapshot step: {chain['snapshot_step']} "
                 f"(hivmc entry; {len(chain['steps'])} steps total; "
                 "* = driver pass invisible to the dumps, inserted)")
    return "\n".join(lines)

def sync_gate(base_text: str, candidate_text: str) -> dict:
    """Static synchronization-structure gate for an edited state.

    Compares the sync-op multiset of the candidate against the base state it
    was derived from, across both sync spellings (the hivm.hir forms used
    before lowering and the hivm.intr.* forms after it):

    - verdict "stall": the candidate increased orphaned-wait potential
      (a WAIT whose SET counterpart is gone spins forever — the edit must
      be fixed or retracted);
    - verdict "removed": the candidate lost sync operations that still have
      their guarded device op (naked removal — race risks; the edit must
      be fixed or retracted);
    - verdict "coupled": the candidate lost sync operations whose guarded
      device op was eliminated by the same edit ("sync dies with its op" —
      allowed, annotated for device validation of the replacement dataflow);
    - verdict "hold": the sync structure is preserved or strengthened.

    The per-key multiset comparison is delta-only: keys that the GENUINE
    pipeline itself keeps unbalanced (e.g. one SET consumed by several
    loop-carried WAITs) are judged by the candidate-vs-base delta, not by
    absolute balance, so genuine pipeline forms do not false-positive.

    Guarded-op coupling (anti-false-positive): a hir sync op guards the
    nearest device op — a hivm.hir.<m> line that is not itself a sync op,
    or a func.call site (late-pipeline states outline device ops into
    always_inline helpers) — pipe_barrier and sync_block_set order the
    preceding op, set_flag, wait_flag and sync_block_wait guard the
    following op.  A removed sync key counts as coupled iff EVERY removed
    occurrence's guarded op lost instances in the candidate; keys with no
    discoverable guard or partially-coupled removals stay conservative
    (naked).
    """
    from collections import Counter, defaultdict

    hir_sync = {"sync_block_set", "sync_block_wait", "pipe_barrier",
                "set_flag", "wait_flag"}

    def _norm(bracket: str) -> str:
        # SSA event ids (%22, %54, ...) are renamed by restructuring; key on
        # the shape, not the name.
        return re.sub(r"%\d+", "%", bracket)

    def scan(text: str, occ: list | None = None) -> Counter:
        """Sync-op profile; optionally append (lineno, key|None, guard|None)."""
        c: Counter = Counter()
        for ln_no, ln in enumerate(text.splitlines(), 1):
            m = re.search(r"hivm\.hir\.(sync_block_set|sync_block_wait)\s*(\[[^\]]*\])", ln)
            if m:
                flag = re.search(r"flag = (\d+)", ln)
                key = ("hir", m.group(1), m.group(2), flag.group(1) if flag else "")
                c[key] += 1
                if occ is not None:
                    occ.append((ln_no, key, None))
                continue
            m = re.search(r"hivm\.hir\.pipe_barrier\s*(\[[^\]]*\])", ln)
            if m:
                key = ("hir", "pipe_barrier", m.group(1), "")
                c[key] += 1
                if occ is not None:
                    occ.append((ln_no, key, None))
                continue
            m = re.search(r"hivm\.hir\.(set_flag|wait_flag)\s*(\[[^\]]*\])", ln)
            if m:
                key = ("hir", m.group(1), _norm(m.group(2)), "")
                c[key] += 1
                if occ is not None:
                    occ.append((ln_no, key, None))
                continue
            m = re.search(r'"hivm\.intr\.[^"]+"\(\) <\{([^}]*)\}>', ln)
            if m:
                body = m.group(1)
                kind = ("SET" if "SET." in ln else "WAIT" if "WAIT." in ln
                        else "BARRIER" if "BARRIER" in ln else None)
                if kind in ("SET", "WAIT"):
                    eid = re.search(r"event_id = (\d+)", body)
                    sp = re.search(r"set_pipe = (\d+)", body)
                    wp = re.search(r"wait_pipe = (\d+)", body)
                    sid = re.search(r"sync_id = (\d+)", body)
                    pipe = re.search(r"pipe = (\d+)", body)
                    if eid and sp and wp:
                        key = ("ev", kind, eid.group(1), sp.group(1), wp.group(1))
                    elif sid and pipe:
                        key = ("intra", kind, sid.group(1), pipe.group(1))
                    else:
                        key = ("ev?", kind, body[:48])
                    c[key] += 1
                    if occ is not None:
                        occ.append((ln_no, key, None))
                    continue
                if kind == "BARRIER":
                    pipe = re.search(r"pipe = (\d+)", body)
                    key = ("barrier", pipe.group(1) if pipe else body[:40])
                    c[key] += 1
                    if occ is not None:
                        occ.append((ln_no, key, None))
                    continue
            d = re.search(r"hivm\.hir\.(\w+)", ln)
            if d and d.group(1) not in hir_sync and occ is not None:
                occ.append((ln_no, None, d.group(1)))
                continue
            # late-pipeline states outline device ops into always_inline
            # helpers; their call sites are the guarded ops then
            dc = re.search(r"func\.call\s+@(\w+)", ln)
            if dc and occ is not None:
                occ.append((ln_no, None, "call:" + dc.group(1)))
        return c

    occ: list = []
    base = scan(base_text, occ)
    cand = scan(candidate_text)

    removed = []
    for key in sorted(base, key=str):
        if cand.get(key, 0) < base[key]:
            removed.append(key)

    # orphaned-wait potential per pairing group (everything but the kind)
    def group_counts(counter):
        g = defaultdict(lambda: {"SET": 0, "WAIT": 0})
        for key, n in counter.items():
            if key[0] == "ev" and key[1] in ("SET", "WAIT"):
                g[(key[2], key[3], key[4])][key[1]] += n
            elif key[0] == "intra" and key[1] in ("SET", "WAIT"):
                g[(key[2], key[3])][key[1]] += n
            elif key[0] == "hir" and key[1] in ("sync_block_set", "sync_block_wait"):
                g[("hir",) + key[2:]]["SET" if key[1].endswith("set") else "WAIT"] += n
        return g

    gb, gc = group_counts(base), group_counts(cand)
    orphans = []
    for gkey in sorted(set(gb) | set(gc), key=str):
        wb, sb = gb.get(gkey, {"SET": 0, "WAIT": 0})["WAIT"], gb.get(gkey, {"SET": 0, "WAIT": 0})["SET"]
        wc, sc = gc.get(gkey, {"SET": 0, "WAIT": 0})["WAIT"], gc.get(gkey, {"SET": 0, "WAIT": 0})["SET"]
        if (wc - sc) > (wb - sb):
            orphans.append({"group": str(gkey), "base_wait_minus_set": wb - sb,
                            "candidate_wait_minus_set": wc - sc})

    def guarded_map(occurrences) -> defaultdict:
        """Per sync-op occurrence: the guarded device op (nearest preceding
        device op for pipe_barrier/sync_block_set, nearest following for
        set_flag/wait_flag/sync_block_wait)."""
        dev = [(ln, m) for ln, k, m in occurrences if m is not None]
        gm: defaultdict = defaultdict(list)
        for ln, k in ((ln, k) for ln, k, m in occurrences if k is not None):
            if k[1] in ("pipe_barrier", "sync_block_set"):
                prev = [m for dln, m in dev if dln < ln]
                gm[k].append(prev[-1] if prev else None)
            else:
                nxt = [m for dln, m in dev if dln > ln]
                gm[k].append(nxt[0] if nxt else None)
        return gm

    verdict = "hold"
    naked: list = []
    coupled: list = []
    if orphans:
        verdict = "stall"
        naked = [{"key": str(key), "base": base[key], "candidate": cand.get(key, 0)}
                 for key in removed]
    elif removed:
        gm = guarded_map(occ)
        dev_base = Counter(m for _, _, m in occ if m is not None)
        dev_cand = Counter()
        for m in re.findall(r"hivm\.hir\.(\w+)", candidate_text):
            if m not in hir_sync:
                dev_cand[m] += 1
        for name in re.findall(r"func\.call\s+@(\w+)", candidate_text):
            dev_cand["call:" + name] += 1
        for key in removed:
            entry = {"key": str(key), "base": base[key], "candidate": cand.get(key, 0)}
            guards = [g for g in gm.get(key, []) if g]
            if guards and all(dev_cand.get(g, 0) < dev_base.get(g, 0) for g in guards):
                entry["guarded_ops"] = sorted(set(guards))
                coupled.append(entry)
            else:
                naked.append(entry)
        if naked:
            verdict = "removed"
        else:
            verdict = "coupled"
    return {"verdict": verdict, "removed": naked[:8], "coupled": coupled[:8],
            "orphans": orphans[:8]}
