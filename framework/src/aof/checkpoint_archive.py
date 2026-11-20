"""Portable experiment snapshots: full checkpoint history plus runtime bindings."""
import json
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import Protocol
from zipfile import ZIP_DEFLATED, ZipFile

from .checkpoints import CheckpointStore

DATABASE = "checkpoints.sqlite3"
FORMAT = "ascend-optimization-finder"


class ArchiveRuntime(Protocol):
    name: str

    def applies(self, store: CheckpointStore, revision: int) -> bool: ...
    def pack(self, archive: ZipFile, work: Path, store: CheckpointStore, revision: int) -> dict: ...
    def restore(self, stage: Path, dest: Path, store: CheckpointStore, revision: int, bindings: dict) -> None: ...


def safe_name(name):
    path = PurePosixPath(name)
    if (not name or path.is_absolute() or path.as_posix() != name or
            path == PurePosixPath(".") or ".." in path.parts or "\\" in name or ":" in name):
        raise ValueError(f"invalid archive path: {name!r}")
    return path


def materialize(store: CheckpointStore, revision: int, dest: Path):
    """Write a checkpoint's file entries and case.json (when present) into dest."""
    dest.mkdir(parents=True, exist_ok=True)
    if "case" in store.keys(revision):
        (dest / "case.json").write_text(json.dumps(store.read(revision, "case"), indent=1))
    for key in store.keys(revision):
        value = store.read(revision, key)
        if isinstance(value, bytes):
            out = dest / safe_name(key)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(value)


def _snapshot(db_path: Path, dest: Path):
    """Consistent copy of the whole checkpoint database."""
    with closing(sqlite3.connect(db_path)) as src, closing(sqlite3.connect(dest)) as dst:
        src.backup(dst)


def pack(work, output, fixture_root=None, *, runtimes: tuple = ()):
    work, output = work.resolve(), output.resolve()
    if output.suffix != ".aof":
        raise ValueError("use the .aof extension for the archive")
    database = work / DATABASE
    if not database.is_file():
        raise ValueError("work directory has no checkpoints.sqlite3")
    with TemporaryDirectory(dir=output.parent) as tmp, closing(sqlite3.connect(database)) as lock:
        lock.execute("BEGIN IMMEDIATE")
        snapshot = Path(tmp) / DATABASE
        _snapshot(database, snapshot)
        store = CheckpointStore(snapshot)
        history = store.history()
        if not history:
            raise ValueError("archive requires at least one committed checkpoint")
        revision = history[-1].id
        runtime = None
        for runtime_cls in runtimes:
            candidate = runtime_cls(fixture_root=fixture_root)
            if candidate.applies(store, revision):
                runtime = candidate
                break
        manifest = dict(format=FORMAT, version=3, checkpoint=revision,
                        runtime=runtime.name if runtime else None)
        result = Path(tmp) / "transfer.zip"
        with ZipFile(result, "w", compression=ZIP_DEFLATED) as archive:
            archive.write(snapshot, DATABASE)
            if runtime is not None:
                manifest["bindings"] = runtime.pack(archive, work, store, revision)
            archive.writestr("manifest.json", json.dumps(manifest, indent=2))
        result.replace(output)


def fork(source, dest, *, checkpoint=None, at_label=None):
    """Create a trimmed copy of an archive: history truncated at the fork point.

    Commits after the fork checkpoint are dropped together with their entries
    and any objects they alone referenced, so the fork carries no redundant
    data. Fixture members and runtime bindings are copied verbatim.
    """
    if (checkpoint is None) == (at_label is None):
        raise ValueError("fork requires exactly one of --checkpoint or --at")
    dest = dest.resolve()
    if dest.suffix != ".aof":
        raise ValueError("fork destination must be an .aof archive")
    if dest.exists():
        raise ValueError(f"destination exists: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp, ZipFile(source) as src:
        manifest = json.loads(src.read("manifest.json"))
        if manifest.get("format") != FORMAT or manifest.get("version") != 3:
            raise ValueError("unsupported AOF archive format or version")
        db_path = Path(tmp) / DATABASE
        with src.open(DATABASE) as f, open(db_path, "wb") as out:
            shutil.copyfileobj(f, out)
        history = CheckpointStore(db_path).history()
        if not history:
            raise ValueError("archive contains no checkpoints")
        if at_label is not None:
            matching = [entry for entry in history if entry.label == at_label]
            if not matching:
                raise ValueError(f"no checkpoint with label {at_label!r} in the archive")
            revision = matching[-1].id
        else:
            revision = checkpoint
        if revision not in {entry.id for entry in history}:
            raise ValueError(f"checkpoint {revision} is not in the archive")
        with closing(sqlite3.connect(db_path)) as db, db:
            db.execute("DELETE FROM entries WHERE checkpoint > ?", (revision,))
            db.execute("DELETE FROM commits WHERE id > ?", (revision,))
            db.execute("DELETE FROM objects WHERE digest NOT IN (SELECT digest FROM entries)")
        result = Path(tmp) / "fork.zip"
        with ZipFile(result, "w", compression=ZIP_DEFLATED) as out:
            out.write(db_path, DATABASE)
            for info in src.infolist():
                name = info.filename
                if name in (DATABASE, "manifest.json"):
                    continue
                safe_name(name)
                out.writestr(name, src.read(name))
            out.writestr("manifest.json", json.dumps(dict(manifest, checkpoint=revision), indent=2))
        result.replace(dest)
        return revision


def unpack(source, dest, *, checkpoint=None, at_label=None, everything=False, runtimes: tuple = ()):
    if everything and (checkpoint is not None or at_label is not None):
        raise ValueError("--all cannot be combined with --checkpoint or --at")
    if checkpoint is not None and at_label is not None:
        raise ValueError("--checkpoint and --at are mutually exclusive")
    dest = dest.parent.resolve() / dest.name
    if dest.is_symlink() or (dest.exists() and (not dest.is_dir() or any(dest.iterdir()))):
        raise ValueError(f"destination must be new or empty: {dest}")
    with TemporaryDirectory(dir=dest.parent) as tmp, ZipFile(source) as archive:
        stage = Path(tmp) / "work"
        stage.mkdir()
        members = {}
        for info in archive.infolist():
            name = safe_name(info.filename)
            if name in members:
                raise ValueError(f"duplicate archive member: {name}")
            members[name] = info
        if not {"manifest.json", DATABASE}.issubset(archive.namelist()):
            raise ValueError("missing archive manifest or checkpoint database")
        manifest = json.loads(archive.read("manifest.json"))
        if manifest.get("format") != FORMAT or manifest.get("version") != 3:
            raise ValueError("unsupported AOF archive format or version")
        name = manifest["runtime"]
        runtime = next((r for r in runtimes if r.name == name), None)
        if name is not None and runtime is None:
            raise ValueError(f"unsupported archive runtime: {name!r}")
        for path, info in members.items():
            if str(path) == "manifest.json":
                continue
            if str(path) != DATABASE and not (
                    runtime and len(path.parts) >= 2 and path.parts[0] in runtime.directories):
                raise ValueError(f"unexpected archive member: {path}")
            out = stage / path
            out.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info) as src, out.open("xb") as dst:
                shutil.copyfileobj(src, dst)
            if info.external_attr >> 16 & 0o111:
                out.chmod(out.stat().st_mode | 0o100)
        store = CheckpointStore(stage / DATABASE)
        history = store.history()
        if not history:
            raise ValueError("archive contains no checkpoints")
        if everything:
            for entry in history:
                label = entry.label.replace("/", "-")
                materialize(store, entry.id, stage / "checkpoints" / f"{entry.id:04d}-{label}")
            stage.replace(dest)
            return
        if at_label is not None:
            matching = [c for c in history if c.label == at_label]
            if not matching:
                raise ValueError(f"no checkpoint with label {at_label!r} in the archive")
            revision = matching[-1].id
        else:
            revision = checkpoint if checkpoint is not None else manifest["checkpoint"]
        if revision not in {entry.id for entry in history}:
            raise ValueError(f"checkpoint {revision} is not in the archive")
        if runtime is not None:
            runtime().restore(stage, dest, store, revision, manifest.get("bindings", {}))
        else:
            materialize(store, revision, stage)
        stage.replace(dest)
