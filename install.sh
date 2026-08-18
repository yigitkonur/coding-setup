#!/bin/sh
# coding-setup bootstrap — the target of the one-liner.
#
#   curl -fsSL https://raw.githubusercontent.com/yigitkonur/coding-setup/main/install.sh | sh
#   curl -fsSL https://raw.githubusercontent.com/yigitkonur/coding-setup/main/install.sh | sh -s -- --only codex
#
# It does three things: check the two prerequisites, fetch the repo, hand off to
# scripts/setup. Everything else lives there.

set -eu

REPO_URL=${CODING_SETUP_REPO:-https://github.com/yigitkonur/coding-setup.git}
CHECKOUT=${CODING_SETUP_CHECKOUT:-$HOME/.coding-setup/repo}
BRANCH=${CODING_SETUP_BRANCH:-main}

die() { printf '\n%s\n' "$*" >&2; exit 1; }

need() {
  command -v "$1" >/dev/null 2>&1 && return 0
  printf '\ncoding-setup needs %s.\n  install it with: %s\n' "$1" "$2" >&2
  exit 1
}

need git 'xcode-select --install   (macOS)  |  apt install git   (Debian/Ubuntu)'
need python3 'xcode-select --install   (macOS)  |  apt install python3   (Debian/Ubuntu)'

# Running from a local checkout? Use it and skip the network entirely.
self_dir=$(CDPATH= cd -- "$(dirname -- "$0")" 2>/dev/null && pwd -P) || self_dir=""
if [ -n "$self_dir" ] && [ -x "$self_dir/scripts/setup" ]; then
  exec python3 "$self_dir/scripts/setup" "$@"
fi

if [ -d "$CHECKOUT/.git" ]; then
  printf 'updating %s\n' "$CHECKOUT"
  git -C "$CHECKOUT" fetch --quiet --depth 1 origin "$BRANCH" ||
    die "could not reach $REPO_URL — check your network, then re-run."
  git -C "$CHECKOUT" reset --quiet --hard "origin/$BRANCH"
else
  printf 'cloning %s -> %s\n' "$REPO_URL" "$CHECKOUT"
  rm -rf "$CHECKOUT"
  git clone --quiet --depth 1 --branch "$BRANCH" "$REPO_URL" "$CHECKOUT" ||
    die "could not clone $REPO_URL — check your network, then re-run."
fi

[ -x "$CHECKOUT/scripts/setup" ] || die "checkout looks incomplete: $CHECKOUT/scripts/setup is missing."
exec python3 "$CHECKOUT/scripts/setup" "$@"
