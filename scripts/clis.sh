#!/bin/sh
# Optional installers for the agent CLIs themselves.
#
# These pipe third-party scripts into a shell. Nothing here ever runs on its own:
# `setup` prints the exact command and requires an explicit yes first. Official
# sources only, verified 2026-08.
#
#   sh clis.sh command <agent>   print the command that would run
#   sh clis.sh install <agent>   run it

set -eu

command_for() {
  case "$1" in
    codex)
      if [ "$(uname -s)" = "Darwin" ] && command -v brew >/dev/null 2>&1; then
        echo 'brew install --cask codex'
      else
        echo 'npm install -g @openai/codex'
      fi
      ;;
    claude) echo 'curl -fsSL https://claude.ai/install.sh | bash' ;;
    droid)  echo 'curl -fsSL https://app.factory.ai/cli | sh' ;;
    gemini) echo 'curl -fsSL https://antigravity.google/cli/install.sh | bash' ;;
    *)      return 1 ;;
  esac
}

action=${1:-}
agent=${2:-}
[ -n "$action" ] && [ -n "$agent" ] || { echo "usage: clis.sh command|install <agent>" >&2; exit 2; }

cmd=$(command_for "$agent") || { echo "unknown agent: $agent" >&2; exit 2; }

case "$action" in
  command) printf '%s\n' "$cmd" ;;
  install)
    printf 'running: %s\n' "$cmd"
    sh -c "$cmd" || { echo "installer for $agent failed; run it by hand: $cmd" >&2; exit 1; }
    # Both native installers land in ~/.local/bin, which is often not yet on PATH.
    case ":$PATH:" in
      *":$HOME/.local/bin:"*) ;;
      *) [ -x "$HOME/.local/bin/$agent" ] || [ -x "$HOME/.local/bin/agy" ] &&
           echo "note: add ~/.local/bin to PATH  (echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.zshrc)" ;;
    esac
    ;;
  *) echo "usage: clis.sh command|install <agent>" >&2; exit 2 ;;
esac
