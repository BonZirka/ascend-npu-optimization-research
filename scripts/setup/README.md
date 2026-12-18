# AOF environment setup

Two entry points, one pin file (`pins.env` — every remote and commit lives
there, all sources are the **Compiler-RSI** org forks):

## 1. Local development — no NPU needed

```bash
git clone <this vault> && cd ascend-npu-optimization-research
scripts/setup/local-dev.sh                 # sources + toolchain build + tests
# later:  scripts/setup/local-dev.sh --verify-only
```

Produces:
- `.aof-local/AscendNPU-IR` — pinned to the proven commit
  (`test/mcf-dev-fix-port` @ `6addb6394`, llvm submodule `01b690f56a15`),
  built `bishengir-opt` / `bishengir-compile` (ninja + mold, ~one coffee)
- `.aof-local/mlir-scripts` — triton_autodump / irdump tooling
- `.aof-local/venv` + `.aof-local/aof.env` — `source` it and the framework
  runs off `PYTHONPATH` with no package install

Verified by: the framework test suite (128 tests) and a real `-pass-pipeline`
smoke through the freshly built `bishengir-opt`.

Options: `--jobs N`, `--skip-build`, `--verify-only`, `--npuir-local PATH`
(reuse an existing clone as a git reference), `AOF_GIT_SSL_NO_VERIFY=1`.

## 2. Device host — the machine with the NPU (CANN required)

Run **from a clone of this vault on the device host**:

```bash
scripts/setup/device-host.sh --conda-env A5VK-aof --triton-wheel ~/aof-triton.tar.gz
# re-run any time (idempotent); --verify-only to just re-check
```

Produces:
- the conda/venv python env: torch (cpu build) + torch_npu + triton-ascend
  (+ triton_autodump installed into the package)
- `~/aof-toolchain/` — the replay toolchain transferred from the build host
  (`bishengir-opt`, `bishengir-compile-v3`)
- the **front-end repair**: the `bishengir-compile` wrapper inside the
  triton package re-written to exec the v3 compiler with the vendor CANN
  toolchain and the meta_op bitcode links
- `~/aof/src` — the deployed framework; `~/aof/env.sh` — the hygiene file
  (`TRITON_ALWAYS_COMPILE=0`, `TRITON_CACHE_AUTOTUNING=0`, CANN, `PYTHONPATH`,
  `ASCEND_RT_VISIBLE_DEVICES`)
- end-to-end verification: a vecadd kernel compiled, launched and validated
  on the device (`VALIDATION: PASS`)

It also **detects the `.bashrc` poison** (`TRITON_ALWAYS_COMPILE=1`) and
neutralizes it with `--fix-bashrc` (otherwise prints the exact manual fix).

## Moving binaries host → host

The toolchain binaries are built on the build host and transferred (the
device host does not need the 3 GB source tree):

```bash
# build host:
cd .aof-local/AscendNPU-IR/build-aof/bin
scp bishengir-opt bishengir-compile device-host:~/aof-toolchain/bin/
# rename the compile binary:  mv bishengir-compile ~/aof-toolchain/bin/bishengir-compile-v3
```

The triton-ascend package travels as a tarball made on a **proven** device
host (it contains compiled binaries and is python-minor-version bound):

```bash
scripts/setup/export-device-wheel.sh --conda-env A5VK-aof --out ~/aof-triton.tar.gz
```

## Pins (all Compiler-RSI)

| source | remote | pin |
|---|---|---|
| AscendNPU-IR | gitcode.com/Compiler-RSI/AscendNPU-IR | `test/mcf-dev-fix-port` @ `6addb6394` |
| triton-ascend | gitcode.com/Compiler-RSI/triton-ascend | `main` @ `86662e834` |
| mlir-scripts | gitcode.com/Compiler-RSI/mlir-scripts | `main` @ `d75d4919` |

`patches/triton-ascend/` documents the triton-ascend series (12 commits)
against the upstream base for provenance.
