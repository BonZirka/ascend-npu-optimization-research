"""Versioned snapshots of named JSON records and binary artifacts."""

import hashlib
import json
import sqlite3
from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Checkpoint:
    id: int
    parent: int | None
    label: str


class Transaction:
    def __init__(self, db: sqlite3.Connection, checkpoint: Checkpoint):
        self._db = db
        self.checkpoint = checkpoint

    def _put(self, name: str, kind: str, data: bytes):
        digest = hashlib.sha256(data).hexdigest()
        self._db.execute("INSERT OR IGNORE INTO objects VALUES (?, ?)", (digest, data))
        self._db.execute("INSERT OR REPLACE INTO entries VALUES (?, ?, ?, ?)",
                         (self.checkpoint.id, name, kind, digest))

    def put(self, name: str, value):
        """Store any JSON value, including a scalar or null."""
        data = json.dumps(value, ensure_ascii=False, sort_keys=True,
                          allow_nan=False, separators=(",", ":")).encode("utf-8")
        self._put(name, "json", data)

    def file(self, name: str, source: Path):
        self._put(name, "file", source.read_bytes())

    def delete(self, name: str):
        """Deletion via tombstone: an entry of kind "deleted" is written for
        this revision, so read/read_any treat the name as absent from here on
        while the append-only history stays intact (a plain row delete would
        let read_any resurrect the value from an older checkpoint)."""
        self._put(name, "deleted", b"")


class CheckpointStore:
    def __init__(self, path: Path):
        self.path = Path(path)

    @contextmanager
    def transaction(self, label: str, *, fresh: bool = False, carry: tuple[str, ...] = ()):
        """Publish all changes together on normal exit.

        A fresh transaction starts empty; otherwise the parent's entries are
        carried over: all of them, or — when carry names are given — only the
        exact keys and ``prefix/`` name prefixes listed there.
        """
        with closing(sqlite3.connect(self.path, isolation_level=None)) as db, db:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("BEGIN IMMEDIATE")
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                db.execute("CREATE TABLE commits (id INTEGER PRIMARY KEY, parent INTEGER REFERENCES commits, label TEXT NOT NULL)")
                db.execute("CREATE TABLE objects (digest TEXT PRIMARY KEY, data BLOB NOT NULL)")
                db.execute("""CREATE TABLE entries (
                    checkpoint INTEGER REFERENCES commits, name TEXT NOT NULL,
                    kind TEXT NOT NULL, digest TEXT NOT NULL REFERENCES objects,
                    PRIMARY KEY (checkpoint, name))""")
                db.execute("PRAGMA user_version = 1")
            elif version != 1:
                raise ValueError(f"unsupported checkpoint store version {version}")
            parent = db.execute("SELECT MAX(id) FROM commits").fetchone()[0]
            revision = db.execute("INSERT INTO commits (parent, label) VALUES (?, ?)",
                                  (parent, label)).lastrowid
            if parent is not None and not fresh:
                if carry:
                    conds, params = [], []
                    for item in carry:
                        if item.endswith("/"):
                            conds.append("substr(name, 1, ?) = ?")
                            params += [len(item), item]
                        else:
                            conds.append("name = ?")
                            params.append(item)
                    where = " AND (" + " OR ".join(conds) + ")"
                    chain, cursor = [], parent
                    while cursor is not None:
                        chain.append(cursor)
                        row = db.execute("SELECT parent FROM commits WHERE id = ?", (cursor,)).fetchone()
                        cursor = row[0] if row else None
                    seen = set()
                    for ancestor in chain:
                        for name, kind, digest in db.execute(
                                "SELECT name, kind, digest FROM entries "
                                "WHERE checkpoint = ?" + where, (ancestor, *params)):
                            if name not in seen:
                                db.execute("INSERT INTO entries VALUES (?, ?, ?, ?)",
                                           (revision, name, kind, digest))
                                seen.add(name)
                else:
                    db.execute("""INSERT INTO entries SELECT ?, name, kind, digest
                                  FROM entries WHERE checkpoint = ?""", (revision, parent))
            yield Transaction(db, Checkpoint(revision, parent, label))

    @contextmanager
    def _reader(self):
        uri = self.path.resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            if db.execute("PRAGMA user_version").fetchone()[0] != 1:
                raise ValueError("unsupported checkpoint store format")
            yield db

    def history(self) -> list[Checkpoint]:
        with self._reader() as db:
            return [Checkpoint(*row) for row in db.execute("SELECT id, parent, label FROM commits ORDER BY id")]

    def keys(self, revision: int) -> list[str]:
        """Names this revision provides (tombstoned names excluded — they read
        as absent; read_any walks kinds() to honor that)."""
        with self._reader() as db:
            if db.execute("SELECT 1 FROM commits WHERE id = ?", (revision,)).fetchone() is None:
                raise KeyError(revision)
            return [row[0] for row in db.execute(
                "SELECT name FROM entries WHERE checkpoint = ? AND kind != 'deleted' "
                "ORDER BY name", (revision,))]

    def diff(self, revision: int) -> dict[str, list[str]]:
        """List changed entry names relative to the parent, using metadata only."""
        with self._reader() as db:
            row = db.execute("SELECT parent FROM commits WHERE id = ?", (revision,)).fetchone()
            if row is None:
                raise KeyError(revision)
            parent = row[0]
            entries = {revision: {}, parent: {}}
            for checkpoint, name, kind, digest in db.execute(
                "SELECT checkpoint, name, kind, digest FROM entries WHERE checkpoint IN (?, ?)",
                (revision, parent),
            ):
                entries[checkpoint][name] = (kind, digest)
        # tombstones mean absence: drop them from their side so a delete
        # surfaces as "removed" and a re-add as "added"
        current = {n: v for n, v in entries[revision].items() if v[0] != "deleted"}
        previous = {n: v for n, v in entries[parent].items() if v[0] != "deleted"}
        return {
            "added": sorted(current.keys() - previous.keys()),
            "changed": sorted(name for name in current.keys() & previous.keys() if current[name] != previous[name]),
            "removed": sorted(previous.keys() - current.keys()),
        }

    def read_any(self, name: str):
        """Read an entry from the newest checkpoint that carries it.  A
        tombstone (kind "deleted") stops the walk: the name is absent from
        that revision on, even if older checkpoints still hold real data."""
        for checkpoint in reversed(self.history()):
            kinds = self.kinds(checkpoint.id)
            if name in kinds:
                if kinds[name] == "deleted":
                    raise KeyError(name)
                return self.read(checkpoint.id, name)
        raise KeyError(name)

    def kinds(self, revision: int) -> dict[str, str]:
        """Name → entry kind for a revision ("json" | "file" | "deleted")."""
        with self._reader() as db:
            if db.execute("SELECT 1 FROM commits WHERE id = ?", (revision,)).fetchone() is None:
                raise KeyError(revision)
            return dict(db.execute(
                "SELECT name, kind FROM entries WHERE checkpoint = ?", (revision,)))

    def read(self, revision: int, name: str):
        """Recover a JSON value or the original file bytes after checking its digest."""
        with self._reader() as db:
            row = db.execute("""SELECT kind, digest, data FROM entries JOIN objects USING (digest)
                                WHERE checkpoint = ? AND name = ?""", (revision, name)).fetchone()
        if row is None:
            raise KeyError((revision, name))
        kind, digest, data = row
        if kind == "deleted":
            raise KeyError((revision, name))  # tombstone: absent from here on
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"checksum mismatch for {name!r} at checkpoint {revision}")
        return json.loads(data) if kind == "json" else data
