"""Triton runtime bindings for experiment snapshots."""
import json
from pathlib import Path, PurePosixPath

from .checkpoint_archive import materialize, safe_name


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


class TritonRuntime:
    name = "triton"
    directories = ("fixture",)

    def __init__(self, fixture_root=None):
        self.fixture_root = fixture_root

    def applies(self, store, revision):
        # carry sets prune prepare-only keys from later checkpoints; the
        # prepare checkpoint itself is always present in a full-history archive
        root = store.history()[0].id
        keys = set(store.keys(revision)) | set(store.keys(root))
        return all(key in keys for key in (
            "case", "prepare/command", "prepare/fixture.py",
            "inputs/kernel.ttadapter.mlir", "run-baseline/stdout.txt",
        ))

    def pack(self, archive, work, store, revision):
        case = store.read_any("case")
        prior_path = work / "continuation.json"
        prior = json.loads(prior_path.read_text()) if prior_path.is_file() else {}
        fixture_root = self.fixture_root
        if fixture_root is None and prior and (work / "fixture").is_dir():
            fixture_root = work / "fixture"
        if fixture_root is None:
            fixture = Path(case["user_file"])
            if not fixture.is_file():
                raise ValueError(
                    f"fixture {fixture} is not accessible on this host; "
                    "pass --fixture-root or pack in a restored directory"
                )
            root = fixture.parent
            entry = "fixture/" + fixture.relative_to(root).as_posix()
        else:
            root = Path(fixture_root).resolve()
            entry = prior.get("fixture") or "fixture/" + Path(case["user_file"]).relative_to(root).as_posix()
        safe_name(entry)
        archive.writestr(entry, store.read_any("prepare/fixture.py"))
        if fixture_root is not None:
            skip = root / PurePosixPath(entry).relative_to("fixture")
            add_tree(archive, root, "fixture", skip=skip)
        return dict(fixture=entry, recorded_root=case.get("work_root") or str(work))

    def restore(self, stage, dest, store, revision, bindings):
        fixture = safe_name(bindings["fixture"])
        if fixture.parts[0] != "fixture" or not (stage / fixture).is_file():
            raise ValueError("missing fixture entry point")
        if (stage / fixture).read_bytes() != store.read_any("prepare/fixture.py"):
            raise ValueError("fixture differs from the prepare checkpoint")
        materialize(store, revision, stage)
        for key in store.keys(revision):
            parts = key.split("/")
            if len(parts) == 3 and parts[0] == "evaluate" and parts[2] == "report.md":
                result = store.read(revision, f"evaluate/{parts[1]}/result")
                if result.get("verdict") == "COMPILE_FAIL" and result.get("report") != key:
                    # a failure inherits no report: this one belongs to a preceding run
                    continue
                (stage / f"report-{parts[1]}.md").write_bytes(store.read(revision, key))
        (stage / "continuation.json").write_text(json.dumps(dict(bindings), indent=1))
