"""Pack and unpack AOF experiment snapshots."""
from . import checkpoint_archive
from .triton_archive import TritonRuntime

RUNTIMES = (TritonRuntime,)


def pack(work, output, fixture_root=None):
    checkpoint_archive.pack(work, output, fixture_root, runtimes=RUNTIMES)


def unpack(source, dest, checkpoint=None, at_label=None, everything=False):
    checkpoint_archive.unpack(source, dest, checkpoint=checkpoint, at_label=at_label,
                              everything=everything, runtimes=RUNTIMES)


def fork(source, dest, checkpoint=None, at_label=None):
    checkpoint_archive.fork(source, dest, checkpoint=checkpoint, at_label=at_label)
