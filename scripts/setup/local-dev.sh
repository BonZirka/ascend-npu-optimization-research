#!/usr/bin/env bash
# AOF local development environment — NO NPU required.
#
# Sets up, on a plain x86_64 linux box:
#   1. prerequisites (git, python>=3.10, cmake, ninja, a C/C++ compiler, mold)
#   2. the compiler-toolchain sources: AscendNPU-IR pinned to the proven commit
#      (with its llvm/shmem/torch-mlir submodules) and mlir-scripts (autodump)
#   3. the toolchain build: bishengir-opt + bishengir-compile (ninja, mold)
#   4. the framework: PYTHONPATH-based install + a sourceable aof.env
#   5. verification: the framework test suite + real toolchain smoke
#
# Usage:
#   scripts/setup/local-dev.sh [--root DIR] [--jobs N] [--skip-build]
#                              [--verify-only] [--npuir-local PATH]
# Environment:
#   AOF_GIT_SSL_NO_VERIFY=1   for TLS-intercepting proxies
#   AOF_NPU_IR_LOCAL=PATH     use an existing AscendNPU-IR clone as reference
set -euo pipefail

SETUP_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(setup_root_of "$0")"
source "$SETUP_DIR/common.sh"
load_pins "$SETUP_DIR/pins.env"

WORK_ROOT="$ROOT/.aof-local"
JOBS="$(nproc 2>/dev/null || echo 8)"
DO_BUILD=1
VERIFY_ONLY=0
NPU_IR_LOCAL="${AOF_NPU_IR_LOCAL:-}"
while [ $# -gt 0 ]; do
    case "$1" in
        --root)        WORK_ROOT="$2"; shift 2;;
        --jobs)        JOBS="$2"; shift 2;;
        --skip-build)  DO_BUILD=0; shift;;
        --verify-only) VERIFY_ONLY=1; DO_BUILD=0; shift;;
        --npuir-local) NPU_IR_LOCAL="$2"; shift 2;;
        *) die "unknown flag: $1";;
    esac
done
mkdir -p "$WORK_ROOT"

inf "local-dev setup: root=$WORK_ROOT jobs=$JOBS"

# ---- 1. prerequisites ---------------------------------------------------------
inf "checking prerequisites"
need_cmd git; need_cmd python3; need_cmd cmake; need_cmd ninja
CXX_PAIR="$(pick_compiler)"; set -- $CXX_PAIR; CC="$1"; CXX="$2"
command -v "$CC" >/dev/null 2>&1 || die "no C compiler found (tried clang-15/clang/cc)"
CMAKE_V="$(cmake --version | head -1 | grep -oE '[0-9]+\.[0-9]+')"
version_ge "$CMAKE_V" "$AOF_CMAKE_MIN" || die "cmake >= $AOF_CMAKE_MIN required, found $CMAKE_V"
PY_BIN="${AOF_PYTHON:-python3}"
python_ok "$PY_BIN" "$AOF_PYTHON_MIN" || die "python >= $AOF_PYTHON_MIN required ($( $PY_BIN --version 2>&1))"
ok "prerequisites: $(git --version | cut -d' ' -f1-3), $(${PY_BIN} --version), cmake $CMAKE_V, $CC"

# ---- 2. sources ----------------------------------------------------------------
NPU_IR="$WORK_ROOT/AscendNPU-IR"
MLIR_SCRIPTS="$WORK_ROOT/mlir-scripts"
if [ "$VERIFY_ONLY" = 0 ] || [ -d "$NPU_IR/.git" ]; then
    ensure_source "$AOF_NPU_IR_REMOTE" "$AOF_NPU_IR_REF" "$AOF_NPU_IR_COMMIT" \
                  "$NPU_IR" "$NPU_IR_LOCAL"
    init_submodules "$NPU_IR" $AOF_NPU_IR_SUBMODULES
    ensure_source "$AOF_MLIR_SCRIPTS_REMOTE" "$AOF_MLIR_SCRIPTS_REF" "" "$MLIR_SCRIPTS"
fi

# ---- 3. toolchain build ---------------------------------------------------------
BUILD_DIR="$NPU_IR/build-aof"
OPT_BIN="$BUILD_DIR/bin/bishengir-opt"
COMPILE_BIN="$BUILD_DIR/bin/bishengir-compile"
if [ "$DO_BUILD" = 1 ]; then
    inf "configuring the toolchain build (Release, $CC, LLVM_ENABLE_PROJECTS=$AOF_LLVM_ENABLE_PROJECTS)"
    LDFLAGS="$(linker_flags)"
    EXTRA_LD=()
    [ -n "$LDFLAGS" ] && EXTRA_LD=(-DCMAKE_EXE_LINKER_FLAGS="$LDFLAGS"
                                   -DCMAKE_SHARED_LINKER_FLAGS="$LDFLAGS"
                                   -DCMAKE_MODULE_LINKER_FLAGS="$LDFLAGS")
    cmake -G Ninja -S "$NPU_IR" -B "$BUILD_DIR" \
        -DCMAKE_BUILD_TYPE=Release \
        -DCMAKE_C_COMPILER="$(command -v "$CC")" \
        -DCMAKE_CXX_COMPILER="$(command -v "$CXX")" \
        -DLLVM_ENABLE_PROJECTS="$AOF_LLVM_ENABLE_PROJECTS" \
        -DCMAKE_INSTALL_PREFIX="$BUILD_DIR/install" \
        "${EXTRA_LD[@]}" 2>&1 | tail -3
    inf "building bishengir-opt + bishengir-compile (-j$JOBS; first build takes a while)"
    ninja -C "$BUILD_DIR" -j "$JOBS" bishengir-opt bishengir-compile 2>&1 | tail -2
    ok "built: $OPT_BIN"
fi

# ---- 4. framework env -----------------------------------------------------------
inf "writing the framework environment"
VENV="$WORK_ROOT/venv"
if [ ! -d "$VENV" ]; then "$PY_BIN" -m venv "$VENV"; fi
ENV_FILE="$WORK_ROOT/aof.env"
cat > "$ENV_FILE" <<EOF
# source this file to use the AOF local environment
export AOF_LOCAL_ROOT="$WORK_ROOT"
export AOF_VAULT="$ROOT"
export PYTHONPATH="$ROOT/framework/src${PYTHONPATH:+:$PYTHONPATH}"
export AOF_OPT_BIN="$OPT_BIN"
export AOF_BISHENGIR_COMPILE="$COMPILE_BIN"
export AOF_TARGET="Ascend950"
export PATH="$VENV/bin:\$PATH"
EOF
ok "env file: $ENV_FILE  (source it, then: python3 -m aof.cli --help)"

# ---- 5. verify -------------------------------------------------------------------
inf "verifying (framework test suite + toolchain smoke)"
PY="$VENV/bin/python3"
TEST_OUT="$(cd "$ROOT/framework" && PYTHONPATH=src:tests "$PY" -m unittest discover -s tests -p "test_*.py" 2>&1 | tail -1)"
ok "framework tests: $TEST_OUT"
if [ -x "$OPT_BIN" ]; then
    V="$("$OPT_BIN" --version | head -1)"
    ok "bishengir-opt: $V"
    printf 'module attributes {} {\n  func.func @add(%a: i32, %b: i32) -> i32 {\n    %0 = arith.addi %a, %b : i32\n    return %0 : i32\n  }\n}\n' > "$WORK_ROOT/smoke.mlir"
    if "$OPT_BIN" "$WORK_ROOT/smoke.mlir" --mlir-disable-threading \
            -pass-pipeline='builtin.module(cse)' -o "$WORK_ROOT/smoke-out.mlir" >/dev/null 2>&1 \
            && [ -s "$WORK_ROOT/smoke-out.mlir" ]; then
        ok "pipeline smoke: cse on a toy module OK"
    else
        die "pipeline smoke failed — the built bishengir-opt cannot run a basic pipeline"
    fi
else
    warn "bishengir-opt not built (build skipped) — version smoke skipped"
fi

inf "done.  start with:  source $ENV_FILE"
