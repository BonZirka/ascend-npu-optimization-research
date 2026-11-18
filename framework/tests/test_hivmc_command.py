import unittest
from pathlib import Path

from aof.roundtrip import build_hivmc_command

CAPTURED = [
    "/wheel/bishengir/bin/bishengir-compile",
    "/work/dump/HASH/kernel.ttadapter.mlir",
    "--save-temps=/work/dump/HASH",
    "--target=Ascend950",
    "--enable-optimized-metaop=True",
    "--custom-aic-number=28",
    "--custom-aiv-number=4",
    "--append-bisheng-options=-cce-link-aicore-ll-module /wheel/lib/libdevice.10.bc",
    "--enable-triton-kernel-compile=true",
    "--enable-auto-multi-buffer=true",
    "-o", "/work/cache/HASH/mul_kernel.npubin",
]


class HivmcCommandTest(unittest.TestCase):
    def test_filter_table(self):
        argv = build_hivmc_command(CAPTURED, Path("/in/module.hivm.opt.mlir"), Path("/out/kernel.o"))
        self.assertEqual(argv, [
            "/wheel/bishengir/bin/hivmc",
            "/in/module.hivm.opt.mlir",
            "--target=Ascend950",
            "--append-bisheng-options=-cce-link-aicore-ll-module /wheel/lib/libdevice.10.bc",
            "--enable-triton-kernel-compile=true",
            "-o", "/out/kernel.o",
        ])

    def test_unknown_flags_do_not_leak(self):
        argv = build_hivmc_command(CAPTURED, Path("/in/module.hivm.opt.mlir"), Path("/out/kernel.o"))
        for flag in ("--custom-aic-number=28", "--custom-aiv-number=4",
                     "--enable-optimized-metaop=True", "--enable-auto-multi-buffer=true"):
            self.assertNotIn(flag, argv)
        self.assertNotIn("--save-temps=/work/dump/HASH", argv)
        self.assertEqual(argv[0].rsplit("/", 1)[-1], "hivmc")

    def test_append_bisheng_stays_single_element(self):
        argv = build_hivmc_command(CAPTURED, Path("/in/module.hivm.opt.mlir"), Path("/out/kernel.o"))
        appends = [a for a in argv if a.startswith("--append-bisheng-options=")]
        self.assertEqual(len(appends), 1)
        self.assertIn(" ", appends[0])


if __name__ == "__main__":
    unittest.main()
