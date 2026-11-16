"""Pack and unpack AOF work directories, including their runtime bindings."""
from . import checkpoint_archive
from .triton_archive import TritonRuntime


def pack(work, output, fixture_root=None, *, store_only=False):
    if store_only and fixture_root is not None:
        raise ValueError("--fixture-root requires a Triton runtime archive")
    runtime = None if store_only else TritonRuntime(fixture_root)
    checkpoint_archive.pack(work, output, runtime=runtime)


def unpack(source, dest):
    checkpoint_archive.unpack(source, dest, runtimes=(TritonRuntime(),))
