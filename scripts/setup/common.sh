# Shared helpers for the AOF setup scripts.  Source, do not execute.
# shellcheck shell=bash

AOF_OK=0; AOF_FAIL=1
inf() { printf '\033[36m[aof-setup]\033[0m %s\n' "$*"; }
ok()  { printf '\033[32m[aof-setup]\033[0m %s\n' "$*"; }
warn(){ printf '\033[33m[aof-setup]\033[0m %s\n' "$*"; }
die() { printf '\033[31m[aof-setup] FAIL:\033[0m %s\n' "$*" >&2; exit 1; }

need_cmd() { command -v "$1" >/dev/null 2>&1 || die "missing prerequisite: $1 (install it and re-run)"; }

version_ge() {  # version_ge 3.20 3.28.3
    [ "$1" = "$(printf '%s\n%s' "$1" "$2" | sort -V | head -1)" ]
}

setup_root_of() {  # the vault root = two levels up from this file
    cd "$(dirname "${BASH_SOURCE[1]:-$0}")/../.." && pwd
}

load_pins() {
    local pins="$1"
    [ -f "$pins" ] || die "pins file not found: $pins"
    # shellcheck disable=SC1090
    . "$pins"
}

git_ssl_opts() {
    # gitcode hosts commonly sit behind TLS-intercepting proxies; the working
    # hosts carry GIT_SSL_NO_VERIFY=1 — honor it for our fetches only.
    if [ "${AOF_GIT_SSL_NO_VERIFY:-0}" = "1" ]; then
        printf ' -c http.sslVerify=false'
    fi
}

ensure_source() {  # ensure_source <remote> <ref> <commit> <dest> [<reference-repo>]
    local remote="$1" ref="$2" commit="$3" dest="$4" reference="${5:-}"
    local ssl; ssl="$(git_ssl_opts)"
    if [ -d "$dest/.git" ]; then
        inf "source present: $dest (fetching updates)"
        git -C "$dest" fetch --all --tags --prune $ssl >/dev/null 2>&1 || warn "fetch failed (offline?) — using the local state"
    else
        mkdir -p "$(dirname "$dest")"
        local clone_args=" --filter=blob:none"
        [ -n "$reference" ] && clone_args="$clone_args --reference $reference"
        inf "cloning $remote -> $dest"
        git clone $ssl $clone_args --no-checkout "$remote" "$dest" >/dev/null 2>&1 \
            || die "clone failed: $remote (set AOF_GIT_SSL_NO_VERIFY=1 if the host intercepts TLS)"
    fi
    git -C "$dest" checkout -q -B "$ref" "$(git -C "$dest" rev-parse "origin/$ref^{commit}" 2>/dev/null || echo "$ref")" 2>/dev/null \
        || die "checkout failed: $ref in $dest"
    if [ -n "$commit" ]; then
        git -C "$dest" checkout -q "$commit" || die "checkout failed: $commit in $dest"
    fi
    ok "source pinned: $(basename "$dest") @ $(git -C "$dest" rev-parse --short HEAD)"
}

init_submodules() {  # init_submodules <tree> <space-separated paths>
    local tree="$1"; shift
    local ssl; ssl="$(git_ssl_opts)"
    local sub
    for sub in "$@"; do
        inf "submodule: $sub"
        git -C "$tree" submodule update --init --depth 1 $ssl -- "$sub" >/dev/null 2>&1 \
            || die "submodule init failed: $sub (network?)"
    done
    ok "submodules pinned: $(git -C "$tree" submodule status | awk '{print $2}' | tr '\n' ' ')"
}

python_ok() {  # python_ok <python-bin> <min-version>
    local py="$1" min="$2"
    "$py" - <<EOF || return $AOF_FAIL
import sys; sys.exit(0 if sys.version_info >= tuple(int(x) for x in "$min".split(".")) else 1)
EOF
}

pick_compiler() {  # echo the preferred C/C++ compiler pair, prefer clang
    if command -v clang-15 >/dev/null 2>&1; then printf 'clang-15 clang++-15';
    elif command -v clang >/dev/null 2>&1; then printf 'clang clang++';
    else printf 'cc c++'; fi
}

linker_flags() {  # mold when available (bfd needs 15+ min on these binaries)
    if command -v mold >/dev/null 2>&1; then
        printf -- '-fuse-ld=%s' "$(command -v mold)"
    else
        warn "mold not found — falling back to the default linker (much slower)"
        printf ''
    fi
}

triton_env_block() {  # the env hygiene every device run needs
    cat <<'EOF'
export TRITON_DEBUG=1
export TRITON_CACHE_AUTOTUNING=0
export TRITON_ALWAYS_COMPILE=0      # cache hits are the ONLY reliable compile path
EOF
}
