#!/usr/bin/env python3
"""Step-by-step bishengir-opt replay with per-step flag inference.

For every step (from steps3.tsv / steps3.map), try candidate option sets
(bare first, then each variant seen in the reproducer strings) and keep the
first whose output matches the genuine dump (canonically renumbered compare).
The winner's flags are recorded — that is the inferred flag table.
"""
import difflib
import re
import subprocess
import sys
from pathlib import Path

OPT = Path.home() / ".conda/envs/A5VK-aof/lib/python3.11/site-packages/triton/backends/ascend/bishengir/bin/bishengir-opt"
steps_tsv = Path(sys.argv[1])       # steps3.tsv
map_file = Path(sys.argv[2])        # steps3.map
dump_dir = Path(sys.argv[3])        # autodump dir
input_mlir = Path(sys.argv[4])      # input.mlir
outdir = Path(sys.argv[5])          # run dir
extra_variants = [Path(p) for p in sys.argv[6:]]  # additional steps*.tsv for option variants

(steps_dir := outdir / "steps").mkdir(parents=True, exist_ok=True)

TOK_RE = re.compile(r"(%arg\d+|%\d+|\^bb\d+|#loc\d+|#map\d+)")


ALIAS_DEF_RE = re.compile(r"^#([A-Za-z_]\w*)\d*\s*=\s*(.+)$")


def canon(text):
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("//"):
            continue
        lines.append(s)
    # inline top-level alias definitions (#map1 = affine_map<...>, #loc = ...)
    aliases = {}
    body_start = 0
    for i, s in enumerate(lines):
        if s.startswith("module"):
            body_start = i
            break
        m = ALIAS_DEF_RE.match(s)
        if m:
            aliases[m.group(1)] = m.group(2)
        else:
            body_start = i
            break
    lines = lines[body_start:]
    if aliases:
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
    ranks = {}
    out = []
    for s in lines:
        def sub(m):
            t = m.group(1)
            if t not in ranks:
                ranks[t] = len(ranks)
            return f"<{'a' if t.startswith('%arg') else t[0]}{ranks[t]}>"
        out.append(TOK_RE.sub(sub, s))
    return out


def extract_func(text, sym):
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if re.search(rf"(?:func|llvm)\.func[^\n]*{re.escape(sym)}\(", l)]
    if not starts:
        return None
    i = starts[0]
    depth = 0
    body = []
    while i < len(lines):
        l = lines[i]
        body.append(l)
        depth += l.count("{") - l.count("}")
        if depth == 0 and len(body) > 1:
            break
        i += 1
    return "\n".join(body)


def diff_score(ours_text, dump_paths, level):
    total = 0
    for f in dump_paths:
        gtext = (dump_dir / f).read_text()
        if level == "1":
            ours_part = ours_text
        else:
            gsym_m = re.search(r"(?:func|llvm)\.func(?:\s+\w+)*\s+(@[A-Za-z0-9_]+)", gtext)
            ours_part = (extract_func(ours_text, gsym_m.group(1)) or "") if gsym_m else ours_text
        a, b = canon(ours_part), canon(gtext)
        sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != "equal":
                total += max(i2 - i1, j2 - j1)
    return total


def matches(ours_text, dump_paths, level):
    for f in dump_paths:
        gtext = (dump_dir / f).read_text()
        if level == "1":
            ours_part = ours_text
        else:
            gsym_m = re.search(r"(?:func|llvm)\.func(?:\s+\w+)*\s+(@[A-Za-z0-9_]+)", gtext)
            ours_part = (extract_func(ours_text, gsym_m.group(1)) or "") if gsym_m else ours_text
        if canon(ours_part) != canon(gtext):
            return False
    return True


variants = {}
for p in extra_variants:
    for line in p.read_text().splitlines():
        _, _, name, opts = line.split("\t")
        variants.setdefault(name, [])
        if opts not in variants[name]:
            variants[name].append(opts)

state_path = input_mlir
flags_table = []
mismatches = []
for line_no, line in enumerate(steps_tsv.read_text().splitlines()):
    idx, level, name, default_opts = line.split("\t")
    idx = idx if idx.endswith("x") else f"{int(idx):03d}"
    map_row = map_file.read_text().splitlines()[line_no].split("\t")
    dump_files = map_row[1].split(",") if len(map_row) > 1 else []
    candidates = [""] + variants.get(name, [])
    if default_opts and default_opts not in candidates:
        candidates.append(default_opts)
    dump_files = [f for f in dump_files if f]
    chosen, chosen_text, ran_any = None, None, False
    best_score, best = None, None
    if not dump_files:
        best_score = 0  # no oracle (inserted helper pass): accept the first run
    for opts in candidates:
        body = name
        if opts:
            body = f"{name}{{{opts}}}" if level == "1" else f"func.func({name}{{{opts}}})"
        elif level == "2":
            body = f"func.func({name})"
        out = steps_dir / f"{idx}-{name}.mlir"
        err = steps_dir / f"{idx}-{name}.err"
        cmd = [str(OPT), str(state_path),
               f"-pass-pipeline=builtin.module({body})", "-o", str(out)]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if res.returncode != 0 and "restricted to" in (res.stderr or ""):
            # wrong nesting level: retry with the pass wrapped at the other level
            if level == "1" and not body.startswith("func.func("):
                alt = f"-pass-pipeline=builtin.module(func.func({body}))"
            elif body.startswith("func.func("):
                alt = f"-pass-pipeline=builtin.module({body[len('func.func('):-1]})"
            else:
                alt = None
            if alt:
                res2 = subprocess.run([str(OPT), str(state_path), alt, "-o", str(out)],
                                      capture_output=True, text=True, timeout=600)
                if res2.returncode == 0:
                    res = res2
        if res.returncode != 0:
            err.write_text(res.stdout + res.stderr)
            continue
        ran_any = True
        if chosen_text is None:
            chosen_text, chosen = out.read_text(), (opts, err)
        score = diff_score(out.read_text(), dump_files, level) if dump_files else 0
        if best_score is None or score <= best_score:
            best_score, best = score, (opts, out.read_text())
        if score == 0:
            break
    if not ran_any:
        print(f"step {idx:>3} {name}: ALL CANDIDATES FAILED - SKIPPED")
        flags_table.append((idx, name, "<SKIPPED>"))
        continue
    if best_score == 0:
        chosen, chosen_text = best
        print(f"step {idx:>3} {name}: match with {chosen or '<bare>'}")
    else:
        chosen, chosen_text = best
        mismatches.append((idx, name, dump_files, best_score))
        print(f"step {idx:>3} {name}: NO MATCH (used {chosen or '<bare>'}, "
              f"diff-score {best_score})")
    nxt = steps_dir / f"{idx}-{name}.mlir"
    if not nxt.exists() or nxt.read_text() != chosen_text:
        nxt.write_text(chosen_text)
    state_path = nxt

final = outdir / "final.mlir"
final.write_text(state_path.read_text())
print(f"\nfinal -> {final}")

flag_path = outdir / "flags.tsv"
flag_path.write_text("".join(f"{i}\t{n}\t{o}\n" for i, n, o in flags_table))
print(f"flags -> {flag_path}")
print(f"mismatches: {len(mismatches)}")
for idx, name, files, score in mismatches:
    print("  ", idx, name, "vs", ",".join(files), "score", score)
