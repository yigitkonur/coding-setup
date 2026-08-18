# Audit and Update Guide

How to audit a mature AGENTS.md hierarchy for drift and apply the corrections — falsifiable claims, grep verification, in-place edits.

## The two-phase contract

```
audit (claims → grep → findings) → triage → write (in-place edits) → re-audit
```

Auditors do not edit. Writers do not re-audit. The boundary is load-bearing because:

- Auditors that edit get rushed; they stop verifying carefully when the next claim is one Edit call away.
- Writers that re-audit double the work and silently disagree with the auditor's findings, leading to half-applied corrections.

Keep the phases separate.

## Drift categories

Each audited result is either **VERIFIED ✓** or lands in one of the five
finding categories below. Use these exact statuses in the Quality Report.

| Category | Definition | Impact | Fix urgency |
|---|---|---|---|
| **STALE** | The reference still points at the right concept; just the line number / file path / count is wrong | Low – cosmetic, but accumulates | Batch with surrounding edits |
| **INCORRECT** | The claim itself is no longer true — the rule, the count, the architecture, the symbol's purpose has changed | High – misroutes future agents | Fix this pass |
| **MISSING** | A file / export / verb / section that now exists but the doc still says "NOT YET LANDED" or doesn't mention | Medium by default; High when safety, security, migration, or public-contract behavior is hidden | Fix this pass |
| **UNVERIFIED** | The auditor couldn't cheaply confirm or refute (e.g. deeply nested helper, requires reading 500 lines of code) | Variable – keep in the audit/open-question artifact | Defer or investigate; do not persist uncertainty in instructions |
| **INTERNAL CONTRADICTION** | Same doc says X in §1 and not-X in §8 | High – picks a side for the reader | Pick the truth, propagate |

## Falsifiable-claim discipline

A claim is **falsifiable** if a grep / sed / wc / ls call can prove or disprove
it. These are the only claims the auditor classifies. Everything else is
descriptive prose — leave it alone in update mode.

Falsifiable patterns to extract from a doc:

- `<file.ext>:<line>` or `<file.ext>:<line>-<line>` — line refs
- `` `<symbol>` `` in code-font where the symbol names a function, class, type, export, or constant
- "uses X" / "exports Y" / "imports Z" claims
- Numeric counts: "33 uses of `#hex`", "12 occurrences of `font-weight: 600`", "5 places call `formatDate`"
- Status claims: "NOT YET LANDED", "deferred", "removed in PR #N"
- Existence claims: "no test file exists", "no @vitejs/plugin-react"
- Schema literals: "`archive.compact.v1.1`" — sweep for the literal across multiple docs
- Verb / action enumerations: "data-action values: foo, bar, baz" — check for new verbs

For each, the auditor cites the exact verification command:

```bash
# line ref verification
sed -n '50,60p' src/services/audio-player.ts

# symbol existence
grep -n "function pickNextTrack" src/services/next-track.ts

# count recount
grep -oc "#3e463f" src/styles.css

# status check
ls src/services/leaderboard.ts 2>&1

# verb enumeration
rg -oN 'data-action="([^"]+)"' src/ui/ | sort -u
```

## Preliminary scope report

Before auditor dispatch, report only deterministic inventory, companion state,
coverage, churn signals, and proposed file groups. Ask the user to confirm any
unsettled audit-scope, exact gap-file paths (separating `AGENTS.md` from scoped
`REVIEW.md` authorization), and Claude-companion decisions. When the request
already settles every item, record those decisions as confirmation and proceed
without a redundant question; an audit-only request authorizes no writes.
Native-adapter choice comes only after the hierarchy and review-context
decisions are complete. Do not assign quality scores or claim drift at this
stage.

## Evidence-backed Quality Report format

Ships after auditors return and **before** any edit. Headline + per-file detail
+ decision request.

```markdown
## Agent Instructions Quality Report

### Summary

| Surface | Files | Verified claims | Findings | Notes |
|---|---|---|---|---|
| `AGENTS.md` | 6 | 118 | 47 | Line refs drifted post-refactor |
| `CLAUDE.md` companions | 6 | 6 | 0 | All resolve correctly |
| `REVIEW.md` | 6 | 42 | 12 | Severity references need correction |
| Gap folders | 1 | 1 | 1 | `functions/` lacks local AGENTS.md |
| Native adapters | 0 | 0 | 0 | None present |

### File-by-file

#### `src/services/AGENTS.md` (246 lines)
**Claims:** 31 verified, 4 findings, 1 unverified

Findings:
- L9 "wraps HTMLAudioElement" — **INCORRECT**: now Web Audio (`AudioContext` + `AudioBufferSourceNode`); class at L140
- L62 "playTrack (:49)" — **STALE**: actual L204
- [coverage] `src/services/` outbound HTTP clients — **MISSING**: media-cdn.ts, leaderboard-api.ts, profile-cloud.ts added since
- §11 "Zero AbortController in src/" — **INCORRECT**: now used in 4 files

Drift driver: refactor commits `<sha-1>`, `<sha-2>` after the doc baseline `<doc-sha>`.

#### `src/ui/AGENTS.md` (266 lines)
**Claims:** 24 verified, 2 findings, 0 unverified

...

### Recommended scope

- **Fix this pass (high/medium impact):** invalidated rules, missing content, internal contradictions — `src/services/AGENTS.md` §3 + §11, `src/AGENTS.md` §2 frequency table.
- **Batch with surrounding edits (low):** stale line refs that don't change meaning.
- **Author new (gap folders):** `functions/AGENTS.md`, patterned after `src/services/AGENTS.md`.
- **Scoped review authorization:** propose `functions/REVIEW.md` because the subtree owns public request-validation risks; do not create unless approved by exact path.

### Awaiting user
1. Approve scope above? [y/n/edit]
2. Author `functions/REVIEW.md` as proposed? [y/n/edit]
```

After the user confirms the fix scope, dispatch writers with only the accepted
findings. Auditor dispatch already occurred after the preliminary scope report.
For a read-only/dry-run request or an accepted scope with no writes, stop here:
report no writers, no changed files, and no post-edit or adapter-generation
step. A second read-only inventory can demonstrate an unchanged live tree but
is not a post-edit re-audit.

## Prioritizing audit order from git churn

Use churn to order the work, not to shrink confirmed scope. Extract and verify
every falsifiable claim in the selected instruction files; start with claims
whose referenced code moved after the doc baseline.

```bash
# Last commit that changed the doc
DOC=src/services/AGENTS.md
DOC_COMMIT=$(git log -1 --format=%H -- "$DOC")

# Files referenced by the doc (line-ref patterns)
REFS=$(grep -oE '\b[\w./-]+\.[a-z]+(:[0-9]+)?' "$DOC" | awk -F: '{print $1}' | sort -u)

# Source files that changed strictly after the doc's baseline commit
if [ -n "$DOC_COMMIT" ]; then
  for f in $REFS; do
    COUNT=$(git log --oneline "$DOC_COMMIT..HEAD" -- "$f" 2>/dev/null | wc -l)
    [ "$COUNT" -gt 0 ] && echo "$COUNT commits  $f"
  done | sort -rn
else
  echo "highest-risk/current-worktree-only  $DOC (no committed baseline)"
fi
```

The commit range excludes the baseline commit itself, so source changes made
in the same commit as the doc do not masquerade as later churn. A doc with no
committed baseline—especially an untracked doc—cannot be ranked historically:
treat it as highest risk and verify every referenced claim against the current
worktree.

Files at the top of that list are where the auditor focuses. Also include
staged, unstaged, and untracked referenced paths from `git status --short`,
`git diff --name-only`, `git diff --cached --name-only`, and
`git ls-files --others --exclude-standard`. Zero committed churn does not lower
priority when the current worktree changed the path.

For a single doc: pair this with `wc -l` then-vs-now on the largest referenced
files. Large growth raises drift risk but does not prove every reference stale;
an append after a cited line leaves that location unchanged. Verify each cited
claim against the current worktree.

## Recounting frequency tables

Any numbered table in a doc (color frequencies, font-size frequencies, gap frequencies, escapeHtml call counts) is auto-recountable.

```bash
# Color hex counts in styles.css
for HEX in '#3e463f' '#9da89a' '#d8e6cd' '#98c684' '#2a2f29' '#5e7d56'; do
  COUNT=$(grep -oc "$HEX" src/styles.css)
  echo "$HEX  $COUNT"
done

# font-size counts
for SIZE in 9 10 11 12 13 14 15 16 18 24 28 40; do
  COUNT=$(grep -c "font-size: ${SIZE}px" src/styles.css)
  echo "${SIZE}px  $COUNT"
done

# escapeHtml call counts per UI module
for f in src/ui/*.ts; do
  [ -f "$f" ] && echo "$(grep -c escapeHtml "$f")  $f"
done | sort -rn
```

Run the recount, write the new numbers into the table. Do **not** "estimate" updated counts — that's the entire point of recounting.

## Internal-consistency checks

Within a single doc:

- Manifest tables in §1 must agree with later prose in §N. If §1 says "atom" and §8 says "persistentAtom", pick the truth.
- "Stub" / "NOT YET LANDED" entries must agree with `ls`. If the file exists, it's not a stub.
- Numbered count claims in prose (`"There are 4 breakpoints"`) must agree with code (`rg "@media \(max-width:"`).

Across docs:

- A symbol cited in `src/services/AGENTS.md` and again in `src/services/REVIEW.md` must have the same `file:line` in both.
- `i18n.ts` line numbers cited in `src/services/AGENTS.md` and in `src/services/REVIEW.md` must agree.

The auditor reports cross-doc disagreements; the writer picks the right one and propagates.

## Stub-graduation sweep

A common drift pattern: docs marked "NOT YET LANDED" for files that have since shipped. Sweep:

```bash
# Find stub claims
rg -nC1 'NOT YET LANDED|not yet built|deferred|will appear when' src/**/*.md AGENTS.md

# For each cited file in those stubs, check existence
ls src/services/leaderboard.ts src/services/profile-cloud.ts src/services/feedback.ts
```

Files that exist: remove the stub line, add a proper row in the manifest table.

## Symbol-rename detection

If the auditor reports "symbol `foo` no longer exists at the cited line":

```bash
# Was foo renamed? Find the commit that removed it
git log -S 'function foo' --oneline -- src/services/<file>.ts | head -5

# Find what replaced it
git diff <pre-rename-sha>..<post-rename-sha> -- src/services/<file>.ts | head -40
```

Update the doc to the new symbol name + line.

## Companion symlink checks

After writer edits, verify:

```bash
for AGENTS in $(find . -name AGENTS.md -not -path './node_modules/*'); do
  DIR=$(dirname "$AGENTS")
  CLAUDE="$DIR/CLAUDE.md"
  if [ -L "$CLAUDE" ]; then
    TARGET=$(readlink "$CLAUDE")
    [ "$TARGET" = "AGENTS.md" ] && echo "OK  $CLAUDE" || echo "BAD-LINK  $CLAUDE -> $TARGET"
  elif [ -f "$CLAUDE" ]; then
    grep -q '^@AGENTS.md' "$CLAUDE" && echo "WRAPPER  $CLAUDE" || echo "DRIFTED  $CLAUDE (not a symlink, not a wrapper)"
  else
    echo "MISSING  $CLAUDE"
  fi
done
```

For new gap folders: create the symlink (`ln -s AGENTS.md CLAUDE.md`) only when
the user requested Claude support.

## Re-audit gate (Phase 5)

Before declaring done:

1. Run the audit helper by its resolved skill-directory path against the exact
   repository root; confirm surface counts match Phase 0 (or +N for newly
   created gap files).
2. Run the falsifiable-claim verification on 2–3 of the auditor's highest-impact corrections. If the writer applied them correctly, the new ref/count/symbol passes its grep.
3. Confirm unresolved questions remain in the audit response/open-question
   artifact and were not introduced into durable instruction files.
4. Only now, after the AGENTS hierarchy and `REVIEW.md` decision are complete,
   ask whether to generate Copilot, Devin, Greptile, or no native adapters.
   Skip this question when the user explicitly requested audit-only/no adapter
   generation.

## What NOT to do

- Audit headlines only and miss prose claims.
- Invent quality scores that the verified claim and finding counts do not support.
- Rewrite sections in update mode because they "could be clearer". Update preserves voice.
- Move unresolved audit questions into instruction files. Keep them in the
  audit artifact until verified.
- Add new sections to capture new code. Treat new scope as a separate
  `writing-for-agents` authoring pass.

## Final rule

If the audit says a file is mostly correct, tighten only the drifted lines. The goal is fewer agent mistakes, not prettier diffs.
