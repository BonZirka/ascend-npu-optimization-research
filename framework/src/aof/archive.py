"""Version 1 of the portable AOF experiment archive."""
import json
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from .checkpoints import CheckpointStore
from .roundtrip import capture

DATABASE = "checkpoints.sqlite3"
FORMAT = "ascend-optimization-finder"


def safe_name(name):
    path = PurePosixPath(name)
    if (not name or path.is_absolute() or path.as_posix() != name or
            path == PurePosixPath(".") or ".." in path.parts or "\\" in name or ":" in name):
        raise ValueError(f"invalid archive path: {name!r}")
    return path


def add_tree(archive, root, prefix, *, skip=None):
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"expected a directory: {root}")
    for path in sorted(root.rglob("*")):
        if path == skip:
            continue
        if path.is_symlink():
            raise ValueError(f"cannot package a symbolic link: {path}")
        if path.is_file():
            name = (PurePosixPath(prefix) / path.relative_to(root)).as_posix()
            safe_name(name)
            archive.write(path, name)


def relocate_command(command, recorded_root, work):
    relocated = []
    for arg in command:
        flag, sep, value = arg.partition("=") if arg.startswith("-") and "=" in arg else ("", "", arg)
        path = Path(value)
        if path.is_absolute() and path.is_relative_to(recorded_root):
            value = str(work / path.relative_to(recorded_root))
        relocated.append(flag + sep + value)
    return relocated


def pack(work, output, fixture_root=None):
    work, output = work.resolve(), output.resolve()
    if output.suffix != ".aof":
        raise ValueError("use the .aof extension for the archive")
    database = work / DATABASE
    if not database.is_file():
        raise ValueError("missing checkpoints.sqlite3; pack a prepared work directory")
    roots = [work / "cache", work / "dump", work / "fixture"]
    if fixture_root:
        roots.append(fixture_root.resolve())
    if any(output.is_relative_to(root) for root in roots):
        raise ValueError("choose an archive destination outside the packaged input trees")
    with TemporaryDirectory(dir=output.parent) as tmp, closing(sqlite3.connect(database)) as lock:
        # All phase writers take this same lock before changing the loose files.
        lock.execute("BEGIN IMMEDIATE")
        snapshot = Path(tmp) / DATABASE
        with closing(sqlite3.connect(database)) as src, closing(sqlite3.connect(snapshot)) as dst:
            src.backup(dst)
        store = CheckpointStore(snapshot)
        history = store.history()
        if not history or "prepare/command" not in store.keys(history[-1].id):
            raise ValueError("archive requires a completed prepare checkpoint")
        revision = history[-1].id
        case = store.read(revision, "case")
        binding = work / "continuation.json"
        prior = json.loads(binding.read_text()) if binding.exists() else {}
        recorded_root = Path(prior.get("recorded_root", work))
        stock_log = store.read(revision, "run-baseline/stdout.txt").decode()
        captured = capture(work, stock_log, case["kernel_name"], recorded_root=recorded_root)
        fixture = Path(case["user_file"])
        if prior:
            fixture = work / prior["fixture"]
            fixture_root = fixture_root or work / "fixture"
        root = fixture_root.resolve() if fixture_root else fixture.parent
        entry = "fixture/" + fixture.relative_to(root).as_posix()
        safe_name(entry)
        manifest = dict(format=FORMAT, version=1, checkpoint=revision, fixture=entry,
                        recorded_root=str(recorded_root), packed_root=str(work))
        result = Path(tmp) / "transfer.zip"
        with ZipFile(result, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("manifest.json", json.dumps(manifest, indent=2))
            archive.write(snapshot, DATABASE)
            archive.writestr(entry, store.read(revision, "prepare/fixture.py"))
            if fixture_root:
                add_tree(archive, root, "fixture", skip=fixture)
            add_tree(archive, work / "dump", "dump")
            add_tree(archive, work / "cache", "cache", skip=captured.npubin)
            archive.writestr(captured.npubin.relative_to(work).as_posix(),
                             store.read(revision, "prepare/kernel.npubin"))
        result.replace(output)


def relocate_groups(cache, old_cache, new_cache):
    # Triton versions using absolute paths in __grp__ metadata need local children.
    for path in cache.rglob("__grp__*.json"):
        group = json.loads(path.read_text())
        children = group.get("child_paths")
        if isinstance(children, dict):
            for name, child in children.items():
                p = Path(child)
                if p.is_absolute():
                    children[name] = str(new_cache / p.relative_to(old_cache))
            path.write_text(json.dumps(group))


def unpack(source, dest):
    dest = dest.parent.resolve() / dest.name
    if dest.is_symlink() or (dest.exists() and (not dest.is_dir() or any(dest.iterdir()))):
        raise ValueError(f"destination must be new or empty: {dest}")
    with TemporaryDirectory(dir=dest.parent) as tmp, ZipFile(source) as archive:
        stage = Path(tmp) / "work"
        stage.mkdir()
        seen = set()
        for info in archive.infolist():
            path = safe_name(info.filename)
            if info.filename in seen:
                raise ValueError(f"duplicate archive member: {path}")
            seen.add(info.filename)
            if info.filename not in ("manifest.json", DATABASE) and (
                    path.parts[0] not in ("fixture", "cache", "dump") or len(path.parts) < 2):
                raise ValueError(f"unexpected archive member: {path}")
            out = stage / path
            out.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(info) as src, out.open("xb") as dst:
                shutil.copyfileobj(src, dst)
            if info.external_attr >> 16 & 0o111:
                out.chmod(out.stat().st_mode | 0o100)
        manifest = json.loads((stage / "manifest.json").read_text())
        if manifest["format"] != FORMAT or manifest["version"] != 1:
            raise ValueError("unsupported AOF archive format or version")
        fixture = safe_name(manifest["fixture"])
        if fixture.parts[0] != "fixture" or fixture.as_posix() not in seen:
            raise ValueError("missing fixture entry point")
        store = CheckpointStore(stage / DATABASE)
        rev = manifest["checkpoint"]
        if store.history()[-1].id != rev:
            raise ValueError("manifest checkpoint disagrees with database")
        case = store.read(rev, "case")
        if (stage / fixture).read_bytes() != store.read(rev, "prepare/fixture.py"):
            raise ValueError("fixture differs from the prepare checkpoint")
        (stage / "case.json").write_text(json.dumps(case, indent=1))
        for key in store.keys(rev):
            if key.startswith(("inputs/", "agent/", "run-baseline/")):
                output = stage / safe_name(key)
            elif key in ("evaluate/baseline/report.md", "evaluate/candidate/report.md"):
                output = stage / f"report-{key.split('/')[1]}.md"
            else:
                continue
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(store.read(rev, key))
        recorded_root = Path(manifest["recorded_root"])
        captured = capture(stage, (stage / "run-baseline/stdout.txt").read_text(),
                           case["kernel_name"], recorded_root=recorded_root)
        if captured.npubin.read_bytes() != store.read(rev, "prepare/kernel.npubin"):
            raise ValueError("cache binary differs from the prepare checkpoint")
        captured.npubin.with_suffix(".npubin.baseline").unlink(missing_ok=True)
        relocate_groups(stage / "cache", Path(manifest["packed_root"]) / "cache", dest / "cache")
        (stage / "manifest.json").rename(stage / "continuation.json")
        stage.replace(dest)
