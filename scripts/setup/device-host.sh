#!/usr/bin/env bash
# AOF device-host installation — for the machine WITH the NPU (CANN required).
#
# Complements local-dev.sh (which builds the toolchain and runs the framework
# tests without a device).  This script sets up, on the NPU host:
#   1. CANN detection (set_env.sh, ccec_compiler, the meta_op bitcodes)
#   2. the python env: torch + torch_npu + triton-ascend (the proven pins),
#      a triton_autodump install, the AOF framework deploy
#   3. the replay toolchain (bishengir-opt / bishengir-compile built by
#      local-dev.sh) placed and smoke-checked
#   4. the compile front-end repair (v3 wrapper over the vendor toolchain)
#   5. env hygiene: ~/aof/env.sh with TRITON_ALWAYS_COMPILE=0 and friends,
#      plus detection (and optional neutralization) of .bashrc poison
#   6. end-to-end verification: a vecadd kernel compiled, launched and
#      validated on the device
#
# Usage:
#   scripts/setup/device-host.sh [--conda-env NAME | --venv PATH]
#        [--triton-wheel PATH] [--toolchain-dir DIR] [--cann-root DIR]
#        [--framework-src DIR] [--npu N] [--fix-bashrc] [--verify-only]
# Notes:
#   * --triton-wheel takes the tarball produced by export-device-wheel.sh on a
#     proven host (or any triton_ascend wheel); without it, an already-installed
#     triton_ascend is used as-is.
#   * The toolchain binaries are built by local-dev.sh on the build host and
#     transferred here (scp/rsync); see export-device-wheel.sh output notes.
set -euo pipefail

SETUP_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SETUP_DIR/common.sh"
VAULT="$(setup_root_of "$0")"
load_pins "$SETUP_DIR/pins.env"

CANN_ROOT="${AOF_CANN_ROOT:-}"
CONDA_ENV=""
VENV_PATH="$HOME/aof-venv"
TRITON_WHEEL=""
TOOLCHAIN_DIR="${AOF_TOOLCHAIN_DIR:-$HOME/aof-toolchain}"
FRAMEWORK_SRC="$VAULT"
NPU_ID="${AOF_NPU:-0}"
FIX_BASHRC=0
VERIFY_ONLY=0
TORCH_NPU_SPEC="${AOF_TORCH_NPU_SPEC:-$AOF_TORCH_NPU_SPEC}"
while [ $# -gt 0 ]; do
    case "$1" in
        --conda-env)     CONDA_ENV="$2"; shift 2;;
        --venv)          VENV_PATH="$2"; shift 2;;
        --triton-wheel)  TRITON_WHEEL="$2"; shift 2;;
        --toolchain-dir) TOOLCHAIN_DIR="$2"; shift 2;;
        --cann-root)     CANN_ROOT="$2"; shift 2;;
        --framework-src) FRAMEWORK_SRC="$2"; shift 2;;
        --npu)           NPU_ID="$2"; shift 2;;
        --torch-npu-spec) TORCH_NPU_SPEC="$2"; shift 2;;
        --fix-bashrc)    FIX_BASHRC=1; shift;;
        --verify-only)   VERIFY_ONLY=1; shift;;
        *) die "unknown flag: $1";;
    esac
done

# ---- 1. CANN ------------------------------------------------------------------
inf "detecting CANN"
if [ -z "$CANN_ROOT" ]; then
    for c in "$HOME"/cann*/cann /usr/local/Ascend/latest /usr/local/Ascend/ascend-toolkit/latest; do
        [ -f "$c/set_env.sh" ] && CANN_ROOT="$c" && break
    done
fi
[ -n "$CANN_ROOT" ] && [ -f "$CANN_ROOT/set_env.sh" ] || die "CANN not found — pass --cann-root <dir-with-set_env.sh>"
AHOME="${ASCEND_HOME_PATH:-$(CANN_ROOT="$CANN_ROOT" bash -c 'source "$CANN_ROOT/set_env.sh" >/dev/null 2>&1; printf %s "$ASCEND_HOME_PATH"')}"
[ -n "$AHOME" ] || AHOME="$CANN_ROOT"
CCEC="$AHOME/x86_64-linux/ccec_compiler"
BC_AIC="$AHOME/tools/bishengir/lib/meta_op.aic.c310.O2.bc"
BC_AIV="$AHOME/tools/bishengir/lib/meta_op.aiv.c310.O2.bc"
for f in "$CCEC/bin/bisheng" "$CCEC/lib/libbisheng-llc.so" "$BC_AIC" "$BC_AIV"; do
    [ -e "$f" ] || die "CANN back-end piece missing: $f (is this the right CANN 9.x install?)"
done
ok "CANN: $CANN_ROOT (ASCEND_HOME_PATH=$AHOME)"

# ---- 2. python env -------------------------------------------------------------
inf "resolving the python environment"
if [ -n "$CONDA_ENV" ]; then
    CONDA_BASE="$(conda info --base 2>/dev/null || echo "$HOME/miniconda3")"
    ENV_PREFIX="$CONDA_BASE/envs/$CONDA_ENV"
    [ -x "$ENV_PREFIX/bin/python3" ] || die "conda env not found: $ENV_PREFIX"
    PY="$ENV_PREFIX/bin/python3"
    SITE="$($PY -c 'import site; print(site.getsitepackages()[0])')"
else
    if [ ! -x "$VENV_PATH/bin/python3" ] && [ "$VERIFY_ONLY" = 0 ]; then
        python3 -m venv "$VENV_PATH"
    fi
    PY="$VENV_PATH/bin/python3"
    SITE="$($PY -c 'import site; print(site.getsitepackages()[0])')"
fi
python_ok "$PY" "$AOF_PYTHON_MIN" || die "python >= $AOF_PYTHON_MIN required in the env"
ok "env python: $PY"

if [ "$VERIFY_ONLY" = 0 ]; then
    # torch + torch_npu (skip when the right versions are already importable)
    if ! "$PY" -c 'import torch' >/dev/null 2>&1; then
        inf "installing torch ($AOF_TORCH_SPEC)"
        $PY -m pip install -q $AOF_TORCH_SPEC || die "torch install failed"
    fi
    if ! "$PY" -c 'import torch_npu' >/dev/null 2>&1; then
        inf "installing torch_npu ($TORCH_NPU_SPEC)"
        $PY -m pip install -q $TORCH_NPU_SPEC || die "torch_npu install failed (may need the org pypi index)"
    fi
    # triton-ascend
    if [ -n "$TRITON_WHEEL" ]; then
        inf "installing triton-ascend from $TRITON_WHEEL"
        case "$TRITON_WHEEL" in
            *.whl) "$PY" -m pip install -q "$TRITON_WHEEL" || die "wheel install failed";;
            *.tar.gz)
                "$PY" -c 'import triton, pathlib, sys; sys.exit(0)' 2>/dev/null && \
                    warn "triton already installed — the tarball install would overwrite it; removing the installed copy first"
                rm -rf "$SITE/triton" "$SITE"/triton_ascend*.dist-info
                tar -xzf "$TRITON_WHEEL" -C "$SITE" || die "tarball extract failed"
                ;;
            *) die "--triton-wheel must be a .whl or the export-device-wheel.sh .tar.gz";;
        esac
    elif ! "$PY" -c 'import triton' >/dev/null 2>&1; then
        die "triton-ascend is not installed — pass --triton-wheel (see export-device-wheel.sh) or install it first"
    fi
    TRITON_V="$("$PY" -c 'import triton; print(getattr(triton, "__version__", "?"))' 2>/dev/null || echo '?')"
    ok "triton-ascend: $TRITON_V"

    # triton_autodump (Compiler-RSI/mlir-scripts), installed into the env
    MLIR_SCRIPTS="$HOME/aof-mlir-scripts"
    ensure_source "$AOF_MLIR_SCRIPTS_REMOTE" "$AOF_MLIR_SCRIPTS_REF" "" "$MLIR_SCRIPTS"
    if ! grep -q "TRITON_AUTODUMP managed block" "$SITE/triton/__init__.py" 2>/dev/null; then
        inf "installing triton_autodump into the env"
        (cd "$MLIR_SCRIPTS" && "$PY" triton_autodump.py --install) \
            || warn "triton_autodump install failed (non-fatal — capture works without it)"
    else
        ok "triton_autodump: already installed"
    fi
fi

# ---- 3. replay toolchain --------------------------------------------------------
OPT_BIN="$TOOLCHAIN_DIR/bin/bishengir-opt"
COMPILE_V3="$TOOLCHAIN_DIR/bin/bishengir-compile-v3"
[ -x "$OPT_BIN" ] || OPT_BIN="$TOOLCHAIN_DIR/bishengir-opt"           # flat layout (oc-tmp style)
[ -x "$COMPILE_V3" ] || COMPILE_V3="$TOOLCHAIN_DIR/bishengir-compile-v3"
inf "replay toolchain: $TOOLCHAIN_DIR"
if [ -x "$OPT_BIN" ]; then
    ok "bishengir-opt: $("$OPT_BIN" --version | head -1)"
else
    warn "bishengir-opt not present at $OPT_BIN — transfer it from the build host"
    warn "  (local-dev.sh output: <root>/AscendNPU-IR/build-aof/bin/{bishengir-opt,bishengir-compile})"
    warn "  chain verification (optchain capture/replay/finish) will not run without it"
fi

# ---- 4. front-end repair ----------------------------------------------------------
if [ "$VERIFY_ONLY" = 0 ] && [ -x "$COMPILE_V3" ]; then
    TRITON_ASCEND_DIR="$SITE/triton/backends/ascend"
    BIN_DIR="$TRITON_ASCEND_DIR/bishengir/bin"
    WRAPPER="$BIN_DIR/bishengir-compile"
    if [ ! -d "$BIN_DIR" ]; then
        warn "no triton backend bin dir at $BIN_DIR — front-end repair skipped"
    elif grep -qF "# repaired" "$WRAPPER" 2>/dev/null; then
        ok "front-end wrapper: already repaired"
    else
        inf "repairing the compile front-end (v3 wrapper over the vendor toolchain)"
        STAGING="$BIN_DIR/bishengir-compile.wrapper.new"
        LIBDEVICE="$TRITON_ASCEND_DIR/lib/libdevice.10.bc"
        trap 'rm -f "$STAGING"' EXIT
        cat > "$STAGING" <<EOF
#!/usr/bin/env bash
# repaired by device-host.sh -- v3 compiler + vendor toolchain
set -euo pipefail
export BISHENG_INSTALL_PATH="$AHOME"
export TRITON_ALWAYS_COMPILE=0
ARGS=()
for a in "\$@"; do
    [[ \$a == --enable-optimized-metaop=* ]] && continue
    ARGS+=("\$a")
done
have_link=0
for a in "\${ARGS[@]}"; do
    [[ \$a == --link-aicore-bitcode=* ]] && have_link=1 && break
done
[ \$have_link -eq 0 ] && ARGS+=("--link-aicore-bitcode=$BC_AIC,$BC_AIV${LIBDEVICE:+,$LIBDEVICE}")
exec "$COMPILE_V3" "\${ARGS[@]}"
EOF
        chmod 0755 "$STAGING" && mv -f "$STAGING" "$WRAPPER"
        trap - EXIT
        ok "front-end repaired: $WRAPPER -> $COMPILE_V3"
    fi
else
    [ "$VERIFY_ONLY" = 1 ] || warn "front-end repair skipped ($COMPILE_V3 missing — transfer bishengir-compile-v3 from the build host)"
fi

# ---- 5. framework deploy -----------------------------------------------------------
if [ "$VERIFY_ONLY" = 0 ]; then
    inf "deploying the framework to ~/aof/src"
    mkdir -p "$HOME/aof/src"
    rsync -a --delete "$FRAMEWORK_SRC/framework/src/aof/" "$HOME/aof/src/aof/" \
        || die "framework deploy failed"
    ok "framework deployed: $HOME/aof/src/aof"
fi

# ---- 6. env hygiene -----------------------------------------------------------------
ENV_FILE="$HOME/aof/env.sh"
mkdir -p "$HOME/aof"
cat > "$ENV_FILE" <<EOF
# AOF device-host environment — source this before ANY framework or fixture run
source "$CANN_ROOT/set_env.sh"
$(triton_env_block)
export TRITON_DUMP_DIR="\$HOME/aof-triton-dump"
export ASCEND_RT_VISIBLE_DEVICES="$NPU_ID"
export PYTHONPATH="$HOME/aof/src\${PYTHONPATH:+:\$PYTHONPATH}"
[ -d "$TOOLCHAIN_DIR/bin" ] && export PATH="$TOOLCHAIN_DIR/bin:\$PATH"
EOF
ok "env file: $ENV_FILE"
if grep -qE "^export TRITON_ALWAYS_COMPILE=1" "$HOME/.bashrc" 2>/dev/null; then
    if [ "$FIX_BASHRC" = 1 ]; then
        sed -i 's/^export TRITON_ALWAYS_COMPILE=1/# neutralized by device-host.sh: export TRITON_ALWAYS_COMPILE=0/' "$HOME/.bashrc"
        printf '\n# >>> AOF managed block >>>\nexport TRITON_ALWAYS_COMPILE=0\n# <<< AOF managed block <<<\n' >> "$HOME/.bashrc"
        ok ".bashrc poison neutralized (managed block appended)"
    else
        warn "YOUR ~/.bashrc EXPORTS TRITON_ALWAYS_COMPILE=1 — it breaks every seeded-cache run."
        warn "  fix: comment that line out, or re-run with --fix-bashrc"
    fi
fi

# ---- 7. verify -----------------------------------------------------------------------
inf "verification: imports, device vecadd end-to-end"
"$PY" -c 'import torch; import torch_npu; import triton; print("[aof-setup] imports OK: torch", torch.__version__, "| triton", triton.__version__)'
if "$PY" "$SETUP_DIR/verify-vecadd.py"; then
    ok "device vecadd: VALIDATION PASS"
else
    die "device vecadd FAILED — the compile/launch path is broken on this host"
fi
inf "done.  start with:  source $HOME/aof/env.sh"
