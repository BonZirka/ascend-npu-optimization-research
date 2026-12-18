#!/usr/bin/env bash
# Bundle the INSTALLED triton-ascend package from a proven device host into a
# self-contained tarball, installable on other device hosts by
# device-host.sh --triton-wheel.
#
# Run ON the proven host (the one whose kernel compiles are known good):
#   scripts/setup/export-device-wheel.sh --conda-env A5VK-aof --out ~/aof-triton.tar.gz
# Then transfer the tarball to the target host (it contains compiled binaries).
set -euo pipefail
SETUP_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SETUP_DIR/common.sh"

CONDA_ENV=""
OUT=""
while [ $# -gt 0 ]; do
    case "$1" in
        --conda-env) CONDA_ENV="$2"; shift 2;;
        --venv)      VENV="$2"; shift 2;;
        --out)       OUT="$2"; shift 2;;
        *) die "unknown flag: $1";;
    esac
done
if [ -n "$CONDA_ENV" ]; then
    PY="$(conda info --base 2>/dev/null || echo "$HOME/miniconda3")/envs/$CONDA_ENV/bin/python3"
elif [ -n "${VENV:-}" ]; then
    PY="$VENV/bin/python3"
else
    die "pass --conda-env NAME or --venv PATH"
fi
[ -x "$PY" ] || die "python not found: $PY"
SITE="$($PY -c 'import site; print(site.getsitepackages()[0])')"
[ -d "$SITE/triton" ] || die "no installed triton package at $SITE/triton"

VER="$("$PY" -c 'import triton; print(getattr(triton, "__version__", "unknown"))')"
PYV="$($PY -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
OUT="${OUT:-$HOME/aof-triton-ascend-$VER-py$PYV.tar.gz}"
inf "packaging $SITE/triton (triton_ascend $VER, python $PYV)"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
cp -a "$SITE/triton" "$STAGE/triton"
cp -a "$SITE"/triton_ascend*.dist-info "$STAGE/" 2>/dev/null || true
printf 'triton_ascend_version=%s\npython=%s\nhost_packaged=%s\n' "$VER" "$PYV" "$(hostname)" > "$STAGE/MANIFEST.txt"
DISTINFOS="$(cd "$STAGE" && ls -d triton_ascend*.dist-info 2>/dev/null || true)"
# shellcheck disable=SC2086
tar -czf "$OUT" -C "$STAGE" triton MANIFEST.txt $DISTINFOS
ok "wheel bundle: $OUT ($(du -h "$OUT" | cut -f1))"
warn "transfer constraint: same python minor ($PYV) on the target host"
