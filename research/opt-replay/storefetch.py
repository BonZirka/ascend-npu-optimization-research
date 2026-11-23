#!/usr/bin/env python3
"""Fetch a store entry to a file: storefetch.py <name> <out>"""
import sqlite3, sys
from pathlib import Path
db = sqlite3.connect(Path.home() / "aof-work/optchain-smoke/checkpoints.sqlite3")
name = sys.argv[1]
row = db.execute("select data from objects where digest = (select digest from entries where name=? order by checkpoint desc limit 1)", (name,)).fetchone()
Path(sys.argv[2]).write_bytes(row[0])
print(f"{name} -> {sys.argv[2]} ({len(row[0])} bytes)")
