# Maintaining coding-setup

This repository is a pinned distribution, not a working copy. Editing it means
re-pinning it.

- `skills/` — 80 flat skill directories, each with `SKILL.md`. Never nest a
  discoverable `SKILL.md` deeper; validation rejects it.
- `instructions/AGENTS.md` — the one contract, installed verbatim to all four
  agents. Do not add per-agent copies. An agent needing extra lines gets
  `instructions/<agent>.extra.md`, appended at install time.
- `scripts/libsetup.py` — the `AGENTS` table is the single definition of
  routing. Adding an agent means adding a row there and nothing else.
- `manifests/skills.lock.json` — generated. Never hand-edit hashes; a hand-fixed
  `source` block is preserved across regeneration and is the one exception.

After changing any skill or the contract:

```bash
scripts/generate-manifest
scripts/validate
tests/run
```

Do not add real `.env` files, tokens, auth stores, or anything under a client's
config directory that may carry credentials. `scripts/validate` fails the build
if a non-example `.env` appears.

Use the `writing-for-agents` skill when editing agent-facing prose here.
