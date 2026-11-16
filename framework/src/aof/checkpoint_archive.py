"""Portable checkpoint histories with optional runtime-specific working files."""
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
    directories: tuple[str, ...]

    def applies(self, work: Path, store: CheckpointStore, revision: int) -> bool: ...
    def pack(self, archive: ZipFile, work: Path, output: Path, store: CheckpointStore, revision: int) -> dict: ...
    def restore(self, stage: Path, dest: Path, store: CheckpointStore, revision: int, bindings: dict) -> None: ...


def safe_name(name):
    path = PurePosixPath(name)
    if (not name or path.is_absolute() or path.as_posix() != name or
            path == PurePosixPath(".") or ".." in path.parts or "\\" in name or ":" in name):
        raise ValueError(f"invalid archive path: {name!r}")
    return path


def pack(work, output, *, runtime: ArchiveRuntime | None = None):
    work, output = work.resolve(), output.resolve()
    if output.suffix != ".aof":
        raise ValueError("use the .aof extension for the archive")
    database = work / DATABASE
    if not database.is_file():
        raise ValueError("work directory has no checkpoints.sqlite3")
    with TemporaryDirectory(dir=output.parent) as tmp, closing(sqlite3.connect(database)) as lock:
        # Phase writers acquire this lock before changing loose runtime files.
        lock.execute("BEGIN IMMEDIATE")
        snapshot = Path(tmp) / DATABASE
        with closing(sqlite3.connect(database)) as src, closing(sqlite3.connect(snapshot)) as dst:
            src.backup(dst)
        store = CheckpointStore(snapshot)
        history = store.history()
        if not history:
            raise ValueError("archive requires at least one committed checkpoint")
        revision = history[-1].id
        manifest = dict(format=FORMAT, version=2, checkpoint=revision, runtime=None)
        result = Path(tmp) / "transfer.zip"
        with ZipFile(result, "w", compression=ZIP_DEFLATED) as archive:
            archive.write(snapshot, DATABASE)
            if runtime is not None and runtime.applies(work, store, revision):
                manifest["runtime"] = runtime.name
                manifest["bindings"] = runtime.pack(archive, work, output, store, revision)
            archive.writestr("manifest.json", json.dumps(manifest, indent=2))
        result.replace(output)


def unpack(source, dest, *, runtimes: tuple[ArchiveRuntime, ...] = ()):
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
        if manifest.get("format") != FORMAT or manifest.get("version") not in (1, 2):
            raise ValueError("unsupported AOF archive format or version")
        if manifest["version"] == 1:
            # The first published format always carried Triton bindings at top level.
            name, bindings = "triton", manifest
        else:
            name, bindings = manifest["runtime"], manifest.get("bindings", {})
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
        revision = manifest["checkpoint"]
        history = store.history()
        if not history or history[-1].id != revision:
            raise ValueError("manifest checkpoint disagrees with database")
        if runtime is not None:
            runtime.restore(stage, dest, store, revision, bindings)
        stage.replace(dest)
