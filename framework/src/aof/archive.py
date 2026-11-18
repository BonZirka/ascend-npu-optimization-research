"""Pack and unpack AOF experiment snapshots."""
from . import checkpoint_archive
from .triton_archive import TritonRuntime

RUNTIMES = (TritonRuntime,)


def pack(work, output, fixture_root=None):
    checkpoint_archive.pack(work, output, fixture_root, runtimes=RUNTIMES)


def unpack(source, dest, checkpoint=None, everything=False):
    checkpoint_archive.unpack(source, dest, checkpoint=checkpoint,
                              everything=everything, runtimes=RUNTIMES)
