#!/usr/bin/env python3
"""Parse an MLIR crash-reproducer pipeline string into an ordered step list.

Output: TSV rows (index, level, name, options) where level is 0 for
builtin.module-level passes and 1 for func.func-nested ones, and options is
the exact brace content from the pipeline string (empty for bare passes).
"""
import json
import re
import sys


def parse_pipeline_string(s: str):
    steps = []
    i = 0
    n = len(s)

    def read_name(i):
        m = re.match(r"[A-Za-z0-9_.-]+", s[i:])
        return m.group(0), i + len(m.group(0))

    def parse_block(level):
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
                parse_block(level + 1)
                continue
            opts = ""
            if i < n and s[i] == "{":
                j = s.index("}", i)
                opts = s[i + 1:j].strip()
                i = j + 1
            steps.append({"level": level, "name": name, "options": opts})

    parse_block(0)
    return steps


def main():
    yaml_path = sys.argv[1]
    out_path = sys.argv[2]
    text = open(yaml_path).read()
    m = re.search(r'pipeline: "(.*?)",', text, re.S)
    if not m:
        sys.exit("no pipeline string found")
    steps = parse_pipeline_string(m.group(1))
    with open(out_path, "w") as f:
        for k, st in enumerate(steps):
            f.write(f"{k}\t{st['level']}\t{st['name']}\t{st['options']}\n")
    print(f"{len(steps)} steps written to {out_path}")


if __name__ == "__main__":
    main()
