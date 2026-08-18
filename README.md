# coding-setup

One operating contract and 80 skills, installed into whichever coding agents you
actually use — **Codex, Claude Code, Factory Droid, and Antigravity (`agy`)**.

```bash
curl -fsSL https://raw.githubusercontent.com/yigitkonur/coding-setup/main/install.sh | sh
```

That's it. It detects the agents you have, installs the skills once, and wires
each agent to them. Then start a fresh agent session — running clients cache
skill discovery.

## Not tied to any one agent

Skills live in exactly one place, `~/.agents/skills`. Every agent is a thin
adapter over that root, so installing for one never drags in another:

```bash
curl -fsSL .../install.sh | sh -s -- --only codex     # nothing else is touched
```

`--only codex` creates `~/.agents/skills` and `~/.codex/AGENTS.md`. It does not
create `~/.claude`. That is asserted by a test, not just claimed.

| Agent | Gets its contract at | Finds skills via |
|---|---|---|
| Codex | `~/.codex/AGENTS.md` | reads `~/.agents/skills` natively |
| Factory Droid | `~/.factory/AGENTS.md` | reads `~/.agents/skills` natively |
| Antigravity (`agy`) | `~/.gemini/GEMINI.md` | one entry in `~/.gemini/config/skills.json` |
| Claude Code | `~/.claude/CLAUDE.md` | one symlink per skill in `~/.claude/skills` |

Each row was verified by planting a uniquely-named probe skill and asking that
CLI what it could actually see — not inferred from documentation.

## Options

```
--only codex,claude,droid,gemini   install for exactly these
--all                              every agent, even ones not installed yet
--with-clis                        offer to install missing agent CLIs
--no-skills                        contract only, no skills
--dry-run                          print every change, make none
--yes                              never prompt
--prune-managed                    retire skills a past install left behind
--replace-links                    overwrite skills symlinked to another source
--home PATH                        target a different HOME (for testing)
```

With no flags and a terminal, you get a three-line menu. With no flags and no
terminal, it installs for the agents it detects.

## Installing the agent CLIs

`--with-clis` can install a missing agent for you. It runs official installers,
which means piping a third-party script into a shell — so it always prints the
exact command first and waits for an explicit `y`. Nothing runs unprompted.

| Agent | Command |
|---|---|
| Codex | `brew install --cask codex` (or `npm install -g @openai/codex`) |
| Claude Code | `curl -fsSL https://claude.ai/install.sh \| bash` |
| Factory Droid | `curl -fsSL https://app.factory.ai/cli \| sh` |
| Antigravity | `curl -fsSL https://antigravity.google/cli/install.sh \| bash` |

Prefer to do it yourself? Skip the flag and run those commands by hand.

## What lands on disk

```
~/.agents/skills/          the 80 skills — one copy, shared by every agent
~/MISSION_PROTOCOL.md      the parallel-agent mission protocol
~/.coding-setup/repo       this checkout (disposable; delete it any time)
~/.coding-setup/backups/   every file that was replaced, kept for rollback
```

Nothing is overwritten silently. Anything replaced is moved into a timestamped
backup first:

```bash
~/.coding-setup/repo/scripts/restore latest --dry-run
~/.coding-setup/repo/scripts/restore latest
```

The restore is itself recoverable — files it displaces go to a new backup.

Your own skills and registry entries are left alone. The installer refuses to
overwrite a real directory that happens to share a name with a shipped skill.

If one of your skills is a **symlink** to somewhere else — a plugin, a checkout
you develop in — that link is a statement that something else owns it. The
installer leaves it exactly as it is and tells you which ones it skipped, rather
than silently freezing a copy and cutting you off from upstream updates. Pass
`--replace-links` if you actually want the shipped version.

## Requirements

`git` and `python3`. Both are already there if you've installed Xcode command
line tools or any Linux build toolchain. No Node, no npm, no dependencies.

## Updating

Re-run the one-liner. It fast-forwards the checkout and re-installs; unchanged
files are left untouched and it prints `Already current` when there is nothing
to do.

## Maintaining a fork

```bash
scripts/generate-manifest   # re-pin hashes after editing skills or the contract
scripts/validate            # repo integrity: hashes, frontmatter, links, syntax
scripts/validate --home ~   # also verify what is installed
tests/run                   # the full suite
```

`instructions/AGENTS.md` is the single contract — there are no per-agent copies
to drift. Two things are genuinely per-agent and are applied at install time
rather than by forking the file:

- **The skill-invocation prefix.** Codex names skills `$tdd`; Claude, Droid and
  Antigravity use `/tdd`. The rewrite only touches backtick-quoted names that
  are actually in the manifest, so no unrelated text can be caught by it.
- **An optional `instructions/<agent>.extra.md` overlay**, appended verbatim.

`scripts/libsetup.py` holds the agent table; it is the only place routing,
prefixes and overlays are defined.

## Credits

The skills are mostly other people's work, redistributed under MIT with
provenance pinned per skill. See [NOTICE](NOTICE) — and go star the upstreams:
[obra/superpowers](https://github.com/obra/superpowers) and
[mattpocock/skills](https://github.com/mattpocock/skills).
