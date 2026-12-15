#!/usr/bin/env bash
# Repair the broken Triton compile front-end on A5run: rewrite the
# bishengir-compile wrapper to exec the known-good v3 compiler (fix-branch
# build, native ELF) with the CANN 9.3.0 vendor toolchain and the meta_op
# aicore bitcode link flags. Idempotent; run on A5run.
# Field facts: research/opt-replay/RESULTS.md addenda 6-7;
# brief: .superpowers/sdd/2026-12-14-multi-regime/task-1-brief.md

set -euo pipefail

# ---- pinned A5run paths (constants; do not edit) ----
CONDA_ENV=/home/k84372247/.conda/envs/A5VK-aof
TRITON_ASCEND_DIR="$CONDA_ENV/lib/python3.11/site-packages/triton/backends/ascend"
BIN_DIR="$TRITON_ASCEND_DIR/bishengir/bin"
WRAPPER="$BIN_DIR/bishengir-compile"
STAGING="$BIN_DIR/bishengir-compile.wrapper.new"

V3_BIN=/home/k84372247/oc-tmp/bishengir-compile-v3
CANN_ROOT=/home/k84372247/cann93/cann-9.3.0
BC_AIC="$CANN_ROOT/tools/bishengir/lib/meta_op.aic.c310.O2.bc"
BC_AIV="$CANN_ROOT/tools/bishengir/lib/meta_op.aiv.c310.O2.bc"
BC_LIBDEVICE="$TRITON_ASCEND_DIR/lib/libdevice.10.bc"
LINK_AICORE_BITCODE="--link-aicore-bitcode=$BC_AIC,$BC_AIV,$BC_LIBDEVICE"

MARKER="# repaired 2026-12-14"

trap 'rm -f "$STAGING"' EXIT

# ---- idempotence: leave an already-repaired wrapper alone ----
if [[ -f "$WRAPPER" ]] && grep -qF -- "$MARKER" "$WRAPPER"; then
    echo "already repaired"
    exit 0
fi

# ---- pre-flight: everything the new wrapper references must be in place ----
if [[ ! -d "$BIN_DIR" ]]; then
    echo "error: missing triton backend bin dir: $BIN_DIR" >&2
    exit 1
fi
if [[ ! -f "$V3_BIN" ]]; then
    echo "error: v3 compiler not found: $V3_BIN" >&2
    exit 1
fi
if [[ ! -x "$V3_BIN" ]]; then
    echo "error: v3 compiler not executable: $V3_BIN" >&2
    exit 1
fi
for bc in "$BC_AIC" "$BC_AIV" "$BC_LIBDEVICE"; do
    if [[ ! -e "$bc" ]]; then
        echo "error: aicore bitcode not found: $bc" >&2
        exit 1
    fi
done

# ---- write the new wrapper atomically (staging file in the same dir + mv) ----
cat > "$STAGING" <<EOF
#!/usr/bin/env bash
$MARKER -- v3 compiler + vendor toolchain (written by scripts/repair-a5run-frontend.sh)
set -euo pipefail

export BISHENG_INSTALL_PATH="$CANN_ROOT"
export TRITON_ALWAYS_COMPILE=0

V3_BIN="$V3_BIN"
LINK_AICORE_BITCODE="$LINK_AICORE_BITCODE"

# keep the stock filter: drop every --enable-optimized-metaop=* arg
ARGS=()
for a in "\$@"; do
    if [[ \$a == --enable-optimized-metaop=* ]]; then
        continue
    fi
    ARGS+=("\$a")
done

# append the aicore bitcode link unless the caller already passed one
have_link=0
for a in "\${ARGS[@]}"; do
    if [[ \$a == --link-aicore-bitcode=* ]]; then
        have_link=1
        break
    fi
done
if [[ \$have_link -eq 0 ]]; then
    ARGS+=("\$LINK_AICORE_BITCODE")
fi

# plain exec: the v3 binary is a native ELF, no bundled loader needed
exec "\$V3_BIN" "\${ARGS[@]}"
EOF

chmod 0755 "$STAGING"
mv -f "$STAGING" "$WRAPPER"

echo "repaired wrapper: $WRAPPER"
echo "  compiler: $V3_BIN (direct exec, no loader)"
echo "  env: BISHENG_INSTALL_PATH=$CANN_ROOT TRITON_ALWAYS_COMPILE=0"
echo "  link: $LINK_AICORE_BITCODE"
