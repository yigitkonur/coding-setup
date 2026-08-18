# Agent Dispatch Scaffolds

Reusable prompt templates for the auditor and writer phases. Fill the
placeholders with repository evidence before dispatching. Use any capable
available agent; no vendor-specific model is required.

## Contents

- [Auditor Agent](#auditor-agent) — Phase 2
- [Writer Agent — In-Place Correction](#writer-agent--in-place-correction) — Phase 4
- [Writer Agent — Gap-Folder Author](#writer-agent--gap-folder-author) — Phase 4 (new files)

## Auditor Agent

The auditor reads existing AGENTS / REVIEW docs, extracts every falsifiable claim, verifies against current code, and returns a findings list. **It does not edit.**

Assign one auditor per logical group. Parallelize only disjoint groups when the
platform has capacity; otherwise run them sequentially.

```text
You are an auditor in a multi-phase AGENTS.md refresh. Your job is to find drift between the docs and the current code state. **Do not edit anything — just produce a list of inaccuracies.**

Repo: <absolute path>
Baseline HEAD: <SHA> (mature; current staged, unstaged, and untracked paths:
<git status summary>; significant recent changes: <one-line churn summary>)

## Files to audit

1. <absolute path to AGENTS.md #1> (<N> lines)
2. <absolute path to REVIEW.md #1> (<N> lines)
... up to ~4 files per auditor

## Drift hypotheses (from main agent's Phase 0 scan)

<paste the specific things you already know are stale, e.g.:>
- Schema version was bumped from v1.1 → v1.3 — sweep doc literal references
- styles.css grew 2,679 → 5,138 lines since these docs were last edited (commit <sha>) — every styles.css line ref is presumed stale
- Files marked "NOT YET LANDED" that may now exist: <list>
- Refactor commit <sha> moved every $playback.set out of audio-player.ts into stores/playback.ts action helpers

## Verification discipline

For each statement that names a specific `file:line`, `file:line-range`, a function/symbol/CLI flag, or a count, verify against current code:

- `grep -n "<symbol>" <file>` to confirm symbols still exist where claimed
- `sed -n 'L_START,L_ENDp' <file>` to confirm lines say what the doc claims
- `wc -l <file>` to confirm size claims
- `ls <file>` for existence claims (especially "NOT YET LANDED" stubs)
- `git log -S "<symbol>" --oneline -- <file>` if a symbol moved (rename/refactor)
- `grep -oc "<pattern>" <file>` to recount frequency-table entries
- For Make targets and npm scripts: check actual `Makefile` and `package.json`

For each falsifiable claim, report exactly one of:

- **VERIFIED ✓** — claim matches current code
- **STALE: <actual state with file:line>** — concept still right, location/count drifted
- **INCORRECT: <reality>** — claim itself is now wrong (rule invalidated, architecture changed, status flipped)
- **MISSING: <new content the doc should mention>** — code has something the doc doesn't acknowledge
- **UNVERIFIED: <why couldn't check>** — auditor couldn't cheaply confirm;
  keep it in the audit/open-question artifact rather than durable instructions
- **INTERNAL CONTRADICTION: <conflicting claims>** — the same instruction
  surface asserts incompatible facts; verify the truth and cite both claims

## Output format

```
## File: <path>
- L<N> "<exact quoted claim>" — VERIFIED ✓
- L<N> "<exact quoted claim>" — STALE: <actual state>
- L<N> "<exact quoted claim>" — INCORRECT: <reality + file:line evidence>
- L<N> "<exact quoted claim>" — UNVERIFIED: <why>
- L<N> "<exact quoted claim A>" / L<M> "<exact quoted claim B>" — INTERNAL CONTRADICTION: <verified truth>
- [coverage] <path/scope> — MISSING: <new fact absent from the docs>
```

Show the exact verification command for every finding. Commands for
`VERIFIED ✓` results may be grouped when one command proves several adjacent
claims. Skip statements that are evidently general guidance (no file:line, no
count, no symbol). Focus on the falsifiable ones.

End with a 3-bullet summary of the largest drifts found across all your files.

## Constraints

- **Read-only.** No Edit, no Write, no Bash mutations.
- **Be ruthless.** These files were authored months ago and the codebase has shifted. Default-suspect every line ref, every count.
- **Cite evidence, not opinion.** A claim is wrong because grep returned X, not because "it seems off".
- Aim for <800 words in the findings list. Don't audit prose that has no falsifiable content.
```

### What to vary per auditor

- **Files** — disjoint sets per auditor.
- **Drift hypotheses** — give each auditor the specific churn signals from Phase 0 that affect their files.
- **Domain hint** — if files are domain-specific (design system, audio engine, etc.), say so so the auditor knows which grep patterns matter.

## Writer Agent — In-Place Correction

The writer receives the auditor's findings and applies Edit calls in place. **It does not re-audit.**

Assign one writer per logical group, using the same grouping as auditors.

```text
Apply corrections to <N> files at <repo path>. Use the Edit tool. **Preserve voice, structure, and length** — do not aggressively rewrite. Re-grep / re-sed only to verify current line numbers in the current worktree before each edit. Baseline HEAD: <SHA>; known staged, unstaged, and untracked paths: <git status summary>.

## Files to update

1. <path #1> (<N> lines)
2. <path #2> (<N> lines)
...

## Audit findings to fix

<paste the auditor's findings list for these files verbatim>

For each finding:
- **STALE** → update the line number / file path / count to current
- **INCORRECT** → rewrite the rule/claim to match current reality, citing file:line evidence
- **MISSING** → add the new content where it belongs in the existing section structure (do not invent new sections)
- **UNVERIFIED** → do not encode uncertainty in the instruction file; leave the
  existing claim unchanged unless it is disproven, and return the question to
  the controller's unresolved-unknowns report
- **INTERNAL CONTRADICTION** → verify the truth, then propagate it through all
  conflicting locations in the assigned existing files

## Approach

For each file:
1. Read the current content.
2. Re-verify line refs and counts via `grep -n` / `sed -n` / `wc -l` before each edit — the auditor's findings may be slightly stale by now, and recount is cheap.
3. Apply Edit calls in place. One concern per Edit (don't bundle).
4. Preserve the existing section structure. Don't renumber. Don't reorder.
5. Length should stay within ±5% of original. If a single section grew substantially, you're rewriting, not patching — stop and reconsider.

## Frequency tables

When the audit flagged a frequency-table recount: re-grep against the current source file, fill in the new counts. Examples:

```bash
# Color counts
for HEX in <list>; do grep -oc "$HEX" src/styles.css; done

# escapeHtml call counts per UI module
for f in src/ui/*.ts; do grep -c escapeHtml "$f"; done
```

Write the new counts, not the auditor's numbers — recompute fresh.

## Internal consistency

If the audit flags a §1 row contradicting §8 prose: pick the truth (verify against code), edit both sections to match. Don't leave one stale while fixing the other.

## Stub graduation

For each "NOT YET LANDED" / "deferred" entry the audit flagged as now-shipped:
1. Add a proper row in the manifest table describing the file.
2. Remove the stub line.
3. If the doc has a §1 manifest table and a separate §N "Stubs" paragraph, edit both.

## Forbidden

- **No new sections.** Update mode only edits existing structure. Treat new
  scope as a separate `writing-for-agents` pass.
- **No voice rewrites.** Surgical edits only.
- **No "while I'm here" cleanups.** If the audit didn't flag it, don't touch it.
- **No commits/pushes.** The main agent handles git.

## Output

Report: 3-line summary per file of what shifted (e.g., "Updated 12 line refs, fixed §3 rule about HTMLAudioElement → Web Audio, dropped two stub-marked entries"). Then the absolute path list.
```

### What to vary per writer

- **Files** — same grouping as the corresponding auditor.
- **Audit findings** — feed the relevant subset of the auditor's report verbatim.
- **Stylistic constraints** — if the file has a known voice quirk (e.g., uses `**bold**` for verb names), call it out.

## Writer Agent — Gap-Folder Author

When the Phase 0 scan found a code-bearing folder without a local `AGENTS.md`. **Pattern after the closest sibling — no greenfield template.**

Give the author enough repository evidence to discover the local delta. The
output stays within the folder-file ceiling; prompt length is not a target for
the authored file.

```text
Write `<absolute path>/AGENTS.md` for the <folder name> folder.

Scoped `REVIEW.md` decision: <AUTHORIZED exact path / NOT AUTHORIZED>. If it is
authorized, create it only when verified distinct review risks justify it. If
it is not authorized, do not create it; return any evidence-backed need as a
recommendation to the controller. Do not create a `CLAUDE.md`; the controller
does so only when Claude support was requested.

## Context

The repo has a mature AGENTS hierarchy with files at: <list root + all existing folder AGENTS.md paths>. The folder at <gap path> is the only code-bearing folder without local guidance.

Code in this folder:

```
<paste `find <gap path> -type f -not -name '*.test.*' | head -20`>
```

## Style template — MIMIC this file

Read `<closest sibling AGENTS.md path>` BEFORE writing as the stylistic template. It sets the bar for:
- evidence-grounded prose (file:line refs everywhere)
- "Verified DON'Ts" closing section
- Density (information per line, table layouts where they fit)
- Tone (terse, no marketing, direct)

If distinct scoped review risks exist, read the closest applicable `REVIEW.md`
as the style model before drafting a scoped one.

## What to discover

Before writing, read the actual code in the target folder. Capture:

1. **Module manifest** — every file in the folder + its role + exports + tests
2. **Canonical handler/render/entry shape** — what's the common code skeleton?
3. **Cross-file conventions** — does it have a `_shared.ts` / `helpers.ts` pattern?
4. **Runtime / environment differences from parent** — e.g., Workers vs browser, server vs client
5. **Test pattern** — vitest? jest? in-band? fake-env?
6. **Error model / response shapes** — what status codes, what envelope, what failure modes
7. **Verified DON'Ts** — what mistakes would a coder make if these docs didn't exist?

## What to write

### `<path>/AGENTS.md` (local delta; ideal <40 lines, hard ceiling 80)

Section sketch (adapt to fit what the folder actually has):

1. Framing paragraph — what this folder owns, how it differs from src/
2. Module manifest (table)
3. Canonical handler/render shape (with file:line citation)
4. Common patterns (e.g., `_shared.ts` rule, D1 binding access, etc.)
5. Local dev incantation (exact CLI, verified against Makefile / package.json)
6. Testing pattern (from an actual test file)
7. Error model
8. The no-throw rule (or equivalent invariant)
9. Verified DON'Ts (only the locally necessary items supported by
   `file:line` evidence)
10. Return open questions to the controller; do not persist uncertainty in the file

### Optional `<path>/REVIEW.md`

Create this file only when its exact path was authorized and the folder owns
distinct auth, data, schema, migration, deployment, or public-contract review
risks. If the path was not authorized, report the evidence and recommendation
without writing it. If authorized but unjustified after inspection, report why
the root review policy is sufficient and skip the file.

Section sketch:

1. Framing — diff-scrutiny rules; operating guidance lives in `<path>/AGENTS.md`
2. Critical Areas (numbered list, each tagged **Block** or **Hold** with evidence)
3. Security (auth, validation, escaping)
4. Conventions
5. Patterns
6. Trigger words for deeper review (grep-able phrases)

## Style requirements

- **Concrete `file:line:column` references**, not "see the file".
- **Each statement is falsifiable** — reviewer can grep and confirm.
- **Verified claims only.** Return uncertainty in the response, not the file.
- **No marketing language.** Direct, terse.
- Include only verified local boundaries that prevent real mistakes; do not
  manufacture a fixed number of prohibitions.
- Treat the file as a child delta. The coder also receives ancestor
  instructions, so do not restate them.

## Constraints

- Do not write a `CLAUDE.md`; the controller owns the requested-platform decision.
- Do not create a scoped `REVIEW.md` without the controller's exact-path
  authorization from the confirmed fix scope.
- Do NOT modify any file outside the target folder.
- Do NOT invent claims — if the code doesn't show it, don't write it.
- Length should follow the local-delta ceiling even when the sibling is bloated.

## Output

Report: absolute paths created, the parent guidance intentionally not repeated,
whether a scoped `REVIEW.md` was justified, and unresolved questions kept out
of the files.
```

### What to vary per gap-folder dispatch

- **Closest sibling** — pick the AGENTS.md whose runtime/concerns are most similar. For a Pages Functions folder, `src/services/AGENTS.md` is closer than `src/ui/AGENTS.md`.
- **Code reading hints** — if the folder has unusual conventions (e.g., a `_shared.ts` per-subfolder pattern), call it out so the author looks for it.
- **Length target** — match the sibling's density.

## Why three scaffolds, not one

- The **auditor** must be cognitively committed to *reading and verifying*, not *fixing*. Mixing the role contaminates the audit.
- The **in-place writer** must trust the audit and stay surgical. If it re-audits, it second-guesses and rewrites.
- The **gap-folder author** is doing a different cognitive task: discovery and
  drafting rather than correction. Keep a different brief and degree of freedom.

Dispatch them as separate agents. Don't try to merge.
