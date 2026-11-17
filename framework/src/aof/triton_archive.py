"""Triton working files and path bindings for resuming an archived kernel."""
import json
from pathlib import Path, PurePosixPath

from .checkpoint_archive import safe_name
from .roundtrip import capture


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


def relocate_groups(cache, new_cache):
    # Triton records absolute sibling paths in __grp__ metadata; rebind them to
    # the restored tree using the group file's own location, so any origin path works.
    for group_path in cache.rglob("__grp__*.json"):
        group = json.loads(group_path.read_text())
        children = group.get("child_paths")
        if not isinstance(children, dict):
            continue
        relative_dir = group_path.parent.relative_to(cache)
        changed = False
        for name, child in children.items():
            p = Path(child)
            if p.is_absolute():
                children[name] = (new_cache / relative_dir / p.name).as_posix()
                changed = True
        if changed:
            group_path.write_text(json.dumps(group))


class TritonRuntime:
    name = "triton"
    directories = ("fixture", "cache", "dump")
    working_files = {
        "inputs/kernel.ttadapter.mlir",
        "run-baseline/stdout.txt", "run-baseline/stderr.txt", "run-baseline/exit.txt",
        "agent/case.json", "agent/agent-report.json", "agent/candidate.mlir", "agent/changes.diff",
        "agent/transcript.jsonl", "agent/references.md",
    }

    def __init__(self, fixture_root=None):
        self.fixture_root = fixture_root

    def applies(self, work, store, revision):
        keys = store.keys(revision)
        prepared = all(key in keys for key in (
            "case", "prepare/command", "prepare/fixture.py", "prepare/kernel.npubin",
            "inputs/kernel.ttadapter.mlir", "run-baseline/stdout.txt",
        )) and (work / "case.json").is_file()
        if self.fixture_root and not prepared:
            raise ValueError("--fixture-root requires a prepared Triton experiment")
        return prepared

    def pack(self, archive, work, output, store, revision):
        fixture_root = self.fixture_root
        roots = [work / "cache", work / "dump", work / "fixture"]
        if fixture_root:
            roots.append(fixture_root.resolve())
        if any(output.is_relative_to(root) for root in roots):
            raise ValueError("choose an archive destination outside the packaged input trees")
        case = store.read(revision, "case")
        binding = work / "continuation.json"
        prior = json.loads(binding.read_text()) if binding.exists() else {}
        recorded_root = Path(
            prior.get("recorded_root") or case.get("work_root") or work
        )
        stock_log = store.read(revision, "run-baseline/stdout.txt").decode()
        captured = capture(work, stock_log, case["kernel_name"], recorded_root=recorded_root)
        fixture = Path(case["user_file"])
        if prior:
            fixture = work / prior["fixture"]
            fixture_root = fixture_root or work / "fixture"
        root = fixture_root.resolve() if fixture_root else fixture.parent
        entry = "fixture/" + fixture.relative_to(root).as_posix()
        safe_name(entry)
        archive.writestr(entry, store.read(revision, "prepare/fixture.py"))
        if fixture_root:
            add_tree(archive, root, "fixture", skip=fixture)
        add_tree(archive, work / "dump", "dump")
        add_tree(archive, work / "cache", "cache", skip=captured.npubin)
        archive.writestr(captured.npubin.relative_to(work).as_posix(),
                         store.read(revision, "prepare/kernel.npubin"))
        return dict(fixture=entry, recorded_root=str(recorded_root), packed_root=str(work))

    def restore(self, stage, dest, store, rev, manifest):
        fixture = safe_name(manifest["fixture"])
        if fixture.parts[0] != "fixture" or not (stage / fixture).is_file():
            raise ValueError("missing fixture entry point")
        case = store.read(rev, "case")
        if (stage / fixture).read_bytes() != store.read(rev, "prepare/fixture.py"):
            raise ValueError("fixture differs from the prepare checkpoint")
        (stage / "case.json").write_text(json.dumps(case, indent=1))
        for key in store.keys(rev):
            if key in self.working_files:
                output = stage / key
            elif key in ("evaluate/baseline/report.md", "evaluate/candidate/report.md"):
                result = store.read(rev, key.removesuffix("report.md") + "result")
                if result.get("verdict") == "COMPILE_FAIL" and result.get("report") != key:
                    # Older failures could inherit a report from the preceding run.
                    continue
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
        relocate_groups(stage / "cache", dest / "cache")
        (stage / "continuation.json").write_text(json.dumps(manifest))
