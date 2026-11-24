#!/usr/bin/env python3
"""Dump-chain replay: run bishengir-opt ONLY for invocations that changed
something (the autodump corpus = the exact per-invocation oracle).

Modes:
  --advance genuine : continue from the GENUINE dump after each invocation
                      (per-invocation reproducibility matrix; failures are
                      tooling, not state cascade)
  --advance ours    : continue from our best output (the real chain),
                      hivmc-gated at the reconcile-unrealized-casts state.

Usage:
  replay_dumps.py <index.tsv> <steps6.tsv> <outdir> [--advance genuine|ours]
                  [--limit N] [variant.tsv ...]
"""
import difflib
import hashlib
import re
import subprocess
import sys
from pathlib import Path

OPT = Path.home() / ".conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt"
HIVMC = OPT.parent / "hivmc"
LIBDEVICE = OPT.parents[2] / "lib" / "libdevice.10.bc"

pos, advance, limit = [], "genuine", None
argv = sys.argv[1:]
i = 0
while i < len(argv):
    if argv[i] == "--advance":
        advance = argv[i + 1]
        i += 2
    elif argv[i] == "--limit":
        limit = int(argv[i + 1])
        i += 2
    else:
        pos.append(argv[i])
        i += 1
index_tsv, steps6_tsv, outdir = map(Path, pos[:3])
variant_paths = [Path(p) for p in pos[3:]]
dump_dir = index_tsv.parent
outdir.mkdir(parents=True, exist_ok=True)
steps_dir = outdir / "steps"
steps_dir.mkdir(exist_ok=True)

TOK_RE = re.compile(r"(%arg\d+|%\d+|\^bb\d+|#loc\d+|#map\d+)")
ALIAS_DEF_RE = re.compile(r"^#([A-Za-z_]\w*)\d*\s*=\s*(.+)$")
FUNC_SYM_RE = re.compile(r"(?:func|llvm)\.func(?:\s+\w+)*\s+(@[A-Za-z0-9_]+)")


def strip_banner(text):
    lines = []
    for l in text.splitlines():
        if l.strip().startswith("//"):
            continue
        if l.startswith("===---"):  # pass-statistics report begins here
            break
        lines.append(l)
    return "\n".join(lines)


def func_block(lines, start):
    """End line of the op opened at lines[start]: the first line that is
    exactly '}' at the same indentation. (Brace counting fails on MLIR's
    '} {attr}' region-closer lines.)"""
    ind = len(lines[start]) - len(lines[start].lstrip())
    k = start + 1
    while k < len(lines):
        s = lines[k]
        if s.strip() == "}" and (len(s) - len(s.lstrip())) == ind:
            return k
        k += 1
    return len(lines) - 1


def alias_defs(text):
    """Top-of-module alias definitions (#map = affine_map<...>, #loc = ...)."""
    defs = {}
    for l in text.splitlines():
        s = l.strip()
        m = ALIAS_DEF_RE.match(s)
        if m:
            defs[m.group(1)] = m.group(2)
        elif s.startswith("module"):
            break
    return defs


def inline_aliases(lines, aliases):
    if not aliases:
        return lines
    names = sorted(aliases, key=len, reverse=True)
    for _ in range(10):
        changed = False
        new_lines = []
        for s in lines:
            orig = s
            for n in names:
                s = re.sub(rf"#{re.escape(n)}(?![\w])", aliases[n], s)
            new_lines.append(s)
            changed = changed or s != orig
        lines = new_lines
        if not changed:
            break
    return lines


def canon(text, extra_aliases=None):
    lines = [l.strip() for l in text.splitlines()]
    lines = [l for l in lines if l]
    aliases = {}
    body_start = 0
    for j, s in enumerate(lines):
        if s.startswith("module"):
            body_start = j
            break
        m = ALIAS_DEF_RE.match(s)
        if m:
            aliases[m.group(1)] = m.group(2)
        else:
            body_start = j
            break
    lines = lines[body_start:]
    if extra_aliases:
        for k, v in extra_aliases.items():
            aliases.setdefault(k, v)
    lines = inline_aliases(lines, aliases)
    ranks = {}

    def sub(m):
        t = m.group(1)
        if t not in ranks:
            ranks[t] = len(ranks)
        return f"<{'a' if t.startswith('%arg') else t[0]}{ranks[t]}>"

    return [TOK_RE.sub(sub, s) for s in lines]


def extract_func(text, sym):
    lines = text.splitlines()
    starts = [k for k, l in enumerate(lines) if re.search(
        rf"(?:func|llvm)\.func[^\n]*{re.escape(sym)}\(", l)]
    if not starts:
        return None
    k0 = starts[0]
    k1 = func_block(lines, k0)
    return "\n".join(lines[k0:k1 + 1])


def apply_fragment(state_text, frag_text):
    frag = strip_banner(frag_text)
    m = FUNC_SYM_RE.search(frag)
    if not m:
        return state_text
    sym = m.group(1)
    lines = state_text.splitlines()
    start = None
    for k, l in enumerate(lines):
        if re.search(rf"(?:func|llvm)\.func(?:\s+\w+)*\s+{re.escape(sym)}\(", l):
            start = k
            break
    frag_lines = frag.splitlines()
    if start is None:
        end = len(lines) - 1
        while end >= 0 and not lines[end].strip():
            end -= 1
        lines = lines[:end] + [""] + frag_lines + [lines[end]]
        return "\n".join(lines)
    k1 = func_block(lines, start)
    return "\n".join(lines[:start] + frag_lines + lines[k1 + 1:])


# --- parse index.tsv -------------------------------------------------------
rows = []
for line in index_tsv.read_text().splitlines()[1:]:
    c = (line.split("\t") + [""] * 11)[:11]
    seq, fname, pass_name, arg, op, symbol, scope, attempt, sha1, same_as, notes = c
    rows.append(dict(seq=int(seq), fname=fname, arg=arg, scope=scope,
                     sha1=sha1, symbol=symbol))
stage_rows = [r for r in rows if r["scope"] == "stage"]
start_row = max(stage_rows, key=lambda r: r["seq"])
dumps = [r for r in rows if r["scope"] != "stage"]

# --- collapse into invocations (build_from_dumps rules) -------------------
invocations = []
for r in dumps:
    if r["scope"] == "module":
        if (invocations and invocations[-1]["scope"] == "module"
                and r["sha1"] == invocations[-1]["last_sha"]):
            continue  # fingerprint noise
        invocations.append(dict(arg=r["arg"], scope="module", level=1,
                                files=[r["fname"]], syms=set(),
                                last_sym=None, last_sha=r["sha1"]))
        continue
    gtext = (dump_dir / r["fname"]).read_text()
    m = FUNC_SYM_RE.search(strip_banner(gtext))
    sym = m.group(1) if m else (r["symbol"] or "?")
    if invocations and r["arg"] == invocations[-1]["arg"] \
            and invocations[-1]["scope"] == "nested":
        last = invocations[-1]
        if sym == last["last_sym"] and r["sha1"] == last["last_sha"]:
            continue  # fingerprint noise
        if sym not in last["syms"]:
            last["files"].append(r["fname"])
            last["syms"].add(sym)
            last["last_sym"] = sym
            last["last_sha"] = r["sha1"]
            continue
    invocations.append(dict(arg=r["arg"], scope="nested", level=2,
                            files=[r["fname"]], syms={sym},
                            last_sym=sym, last_sha=r["sha1"]))

if limit:
    invocations = invocations[:limit]

# --- steps6 (full 412 order) + variant option lookup -----------------------
steps6 = []
for line in steps6_tsv.read_text().splitlines():
    p = (line.split("\t") + [""] * 4)[:4]
    steps6.append((p[2], p[3]))

variants = {}
for p in variant_paths:
    for line in p.read_text().splitlines():
        parts = line.split("\t")
        if len(parts) >= 4:
            name, opts = parts[2], parts[3]
        elif len(parts) == 3:
            name, opts = parts[1], parts[2]
        else:
            continue
        if opts and opts not in variants.setdefault(name, []):
            variants[name].append(opts)

# two-pointer: dump args are a subsequence of the 412 executed steps
step_hit = []
si = 0
for inv in invocations:
    hit = None
    for j in range(si, len(steps6)):
        if steps6[j][0] == inv["arg"]:
            hit = j
            break
    if hit is None:
        for j in range(len(steps6)):
            if steps6[j][0] == inv["arg"]:
                hit = j
                break
    if hit is not None:
        si = max(si, hit + 1)
    step_hit.append(hit)


def candidates_for(inv, hit):
    cands = []
    if hit is not None and steps6[hit][1]:
        cands.append(steps6[hit][1])
    for v in variants.get(inv["arg"], []):
        if v not in cands:
            cands.append(v)
    if "" not in cands:
        cands.append("")
    return cands


def inv_score(our_text, inv):
    total = 0
    ours_aliases = alias_defs(our_text)  # module-level #map/#loc defs
    for f in inv["files"]:
        gtext = strip_banner((dump_dir / f).read_text())
        if inv["level"] == 1:
            ours_part = our_text
        else:
            m = FUNC_SYM_RE.search(gtext)
            ours_part = (extract_func(our_text, m.group(1)) or "") if m else our_text
        a = canon(ours_part, ours_aliases)
        b = canon(gtext, alias_defs(gtext))
        if a == b:
            continue
        sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != "equal":
                total += max(i2 - i1, j2 - j1)
    return total


state_text = strip_banner((dump_dir / start_row["fname"]).read_text())
state_path = outdir / "state.mlir"
snapshot = None  # state at reconcile-unrealized-casts (hivmc entry)
verdicts = {"match": 0, "nomatch": 0, "failed": 0}
report = []

for n, inv in enumerate(invocations):
    idx = f"{n:03d}"
    name = inv["arg"]
    best = None
    for opts in candidates_for(inv, step_hit[n]):
        body = name + (f"{{{opts}}}" if opts else "")
        if inv["level"] == 2:
            body = f"func.func({body})"
        state_path.write_text(state_text)
        out = steps_dir / f"{idx}-{name}.mlir"
        errf = steps_dir / f"{idx}-{name}.err"
        cmd = [str(OPT), str(state_path), f"-pass-pipeline=builtin.module({body})",
               "-o", str(out)]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if res.returncode != 0 and "restricted to" in (res.stderr or ""):
            alt_body = (body[len("func.func("):-1] if body.startswith("func.func(")
                        else f"func.func({body})")
            res = subprocess.run([str(OPT), str(state_path),
                                  f"-pass-pipeline=builtin.module({alt_body})",
                                  "-o", str(out)],
                                 capture_output=True, text=True, timeout=600)
        if res.returncode != 0:
            errf.write_text(res.stdout + res.stderr)
            continue
        our_text = out.read_text()
        score = inv_score(our_text, inv)
        if best is None or score < best[0]:
            best = (score, opts, our_text)
        if score == 0:
            break
    if best is None:
        verdicts["failed"] += 1
        report.append(f"inv {idx} {name}: FAILED (no candidate ran)")
        chosen = None
    elif best[0] == 0:
        verdicts["match"] += 1
        chosen = best[1] or "<bare>"
        report.append(f"inv {idx} {name}: MATCH ({chosen})")
    else:
        verdicts["nomatch"] += 1
        chosen = best[1] or "<bare>"
        report.append(f"inv {idx} {name}: NO-MATCH score={best[0]} ({chosen})")
        # keep the genuine input state for option probing
    (steps_dir / f"{idx}-in.mlir").write_text(state_text)
    (steps_dir / f"{idx}-oracle.txt").write_text("\n".join(inv["files"]))
    # advance
    if advance == "genuine" or best is None:
        for f in inv["files"]:
            gtext = (dump_dir / f).read_text()
            if inv["level"] == 1:
                state_text = strip_banner(gtext)
            else:
                state_text = apply_fragment(state_text, gtext)
    else:
        state_text = best[2]
    if name == "reconcile-unrealized-casts":
        snapshot = state_text

for r in report:
    print(r)
print(f"\nmode={advance} invocations={len(invocations)} "
      f"match={verdicts['match']} nomatch={verdicts['nomatch']} "
      f"failed={verdicts['failed']}")

final = outdir / "final.mlir"
final.write_text(state_text)
print(f"final -> {final}")

if snapshot is not None:
    snap_path = outdir / "snapshot-reconcile.mlir"
    snap_path.write_text(snapshot)
    print(f"hivmc entry snapshot -> {snap_path}")
    if advance == "ours":
        obj = outdir / "snapshot.o"
        cmd = [str(HIVMC), str(snap_path), "--target=Ascend950",
               "--enable-triton-kernel-compile=true",
               f"--append-bisheng-options=-cce-link-aicore-ll-module {LIBDEVICE}",
               "-o", str(obj)]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
        if res.returncode == 0:
            sha = hashlib.sha256(obj.read_bytes()).hexdigest()[:16]
            print(f"hivmc(snapshot) -> {sha}  (stock 61264dbec6abb385)")
        else:
            print("hivmc(snapshot) FAILED:", (res.stderr or res.stdout).strip()[-300:])
