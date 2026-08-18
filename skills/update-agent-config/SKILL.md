---
name: update-agent-config
description: Use only when the user explicitly asks to audit or refresh an existing
  AGENTS.md/CLAUDE.md/REVIEW.md hierarchy after code drift.
metadata:
  disable-model-invocation: 'true'
---

# Update Agent Config

Refresh a **mature** AGENTS.md hierarchy that has drifted from current code. Audit first, in evidence. Then dispatch parallel writers fed by the audit. Add files only for code-bearing folders that genuinely lack one. Preserve voice, structure, length — patch, do not rewrite.

This skill assumes the AGENTS hierarchy already exists. For greenfield creation,
use `writing-for-agents` and inspect the repository directly; this updater does
not depend on a separate initialization skill.

## When to use

- *"audit our AGENTS.md / CLAUDE.md / REVIEW.md files"*
- *"the AGENTS docs are stale after the recent refactor — refresh them"*
- *"verify every `file:line` reference in `src/AGENTS.md` is correct"*
- *"recompute the color / font-size / spacing frequency tables in `src/AGENTS.md`"*
- *"the doc claims X but the code now says Y — sweep the drift across all docs"*
- *"find every code folder without an `AGENTS.md` and write one"* (expect mostly skips — see Phase 0 selection test)
- *"show me which folders have AGENTS.md coverage and how big each file is"*
- *"the schema version changed; sweep all docs that quote the old literal"*
- *"docs marked `NOT YET LANDED` for files that now exist — fix the manifest tables"*

## Do NOT use for

- **Greenfield setup** (root + folder AGENTS.md from scratch) → use
  `writing-for-agents`
- **PR review** → use `code-review`
- **Skill creation/maintenance** → use `writing-for-agents`
- **One-off doc fix** where the audit overhead doesn't pay off (e.g., correct a single typo)
- **Native review adapter generation** (Copilot/Devin/Greptile) when AGENTS is
  already accurate — handle as a separate platform-configuration task

## File responsibilities (same contract as init)

| Surface | Purpose | Update-mode concern |
|---|---|---|
| `AGENTS.md` | How agents should work, where code lives, what local boundaries exist | Refresh refs, recount tables, drop "NOT YET LANDED" stubs that landed |
| `CLAUDE.md` | Optional Claude compatibility companion → `AGENTS.md` | Verify existing companions; create new ones only when Claude support is in scope |
| `REVIEW.md` | What diffs should be flagged, protected, or held to a higher bar | Update severity refs; drop trigger phrases for rules that became false |
| Folder `AGENTS.md` | Local delta only — never restate root | Same; add for newly-discovered code-bearing folders |

## Non-negotiables

Hard guardrails — read every run.

1. **Audit before editing.** Always. The Quality Report ships before any Edit/Write call.
2. **Falsifiable claims only.** Every statement that names `file:line`, a function/symbol/CLI flag, or a count is verified by `grep -n` / `sed -n` / `wc -l` against the current worktree before correction. Drift is a fact, not a guess.
3. **Auditors, then writers.** Keep a hard boundary: auditors do not edit;
   writers receive the evidence-backed brief and re-check only the exact claims
   they change. Use parallel subagents only when the platform provides them and
   file ownership is disjoint; otherwise run the groups sequentially.
4. **Preserve voice, structure, length.** Patch in place. Don't rewrite a 313-line file into 280 lines because the new wording is "cleaner". The goal is accurate, not prettier.
5. **Internal consistency.** When fixing §1, check §8 doesn't contradict. When the manifest table says "Y is a stub", check the prose later doesn't already describe Y as landed.
6. **Gap folders get new files patterned after the closest sibling.** No greenfield template. The closest sibling `AGENTS.md` is the model — its tone, density, and section structure transfer.
7. **Companion integrity follows requested platform scope.** Verify every
   existing `CLAUDE.md`. Create a companion for new gap folders only when the
   user requested Claude support. Use an `@AGENTS.md` wrapper only when
   symlinks are forbidden, and report the fallback.
8. **Re-audit before declaring done.** The resolved
   `scripts/audit-agents-md.sh` runs once before edits and once after. Diff the
   surface counts.
9. **Preserve existing section structure.** Updating ≠ expanding. Scope new
   sections in existing files as a separate `writing-for-agents` authoring
   pass; new gap-folder files follow their closest sibling's structure.
10. **Bind the audit to one repository root.** Resolve the selected directory
    with `git rev-parse --show-toplevel` before treating any scan as evidence.
    The helper rejects non-Git directories and Git subdirectories so a parent
    collection cannot silently blend multiple repositories.

## Anti-derail guardrails

| Derail | Correction |
|---|---|
| Editing the doc before the audit completes | Audit-first is the contract; the Quality Report ships first |
| Rewriting from memory ("I recall the file changed") | Always re-grep / re-sed; cite line numbers from the actual file |
| Auditor agent also edits | Auditors produce findings only; writers act |
| Writer agent re-runs the audit | Writers trust the brief; re-grep only for the specific recount they're applying |
| Frequency tables left untouched because "they're roughly right" | Recount every numbered table via grep — the cascade of additions silently shifts counts |
| "NOT YET LANDED" stub claims left in place | `ls` the alleged-missing files; if they exist, document them and remove the stub line |
| Internal contradictions silently surviving (§1 row vs §8 prose) | Cross-check the rule in §N against every later reference to the same symbol/file |
| Voice rewrite ("I made it more readable") | Patch in place; if you can't make a surgical edit, the change isn't ready |
| Auditing only headlines, missing prose claims | Every paragraph with a `file.ext:line` token is in scope |
| Adding new sections during update | Update mode patches drift; scope any substantial expansion as a separate authoring pass |
| One AGENTS.md per directory ("coverage looks thorough") | Most folders are skips; a file needs invariants, not just code. 2–4 new files per pass is healthy |
| Paging through build noise in the tree scan | Use treezip (or prune by hand), find where real source resumes, read that — never script around it |
| Verifying claims inside a stale worktree / vendored copy | Resolve every path against the repo's live source tree before grepping |

## Scripts

Resolve script paths relative to this skill directory.

| Script | Use when | Mutates |
|---|---|---|
| `scripts/audit-agents-md.sh` | Phase 0 inventory + post-edit re-audit: existing surfaces, line counts, companion symlink status, folder coverage map (src-files / LOC / AGENTS.md per code folder), duplicate-source risk. See `scripts/audit-agents-md.sh.md`. | No |

The init-only `scaffold-agents-md.sh` was dropped — update-mode never emits greenfield skeletons.

## The Six Phases

```
mature AGENTS hierarchy with drift after code churn
                            │
       Phase 0 — Scan + Gap detection + Last-edit churn signal
                            │
       Phase 1 — Preliminary scope report (inventory only; ask user)
                            │
       Phase 2 — Auditor pass (parallel when available; falsifiable claims)
                            │
       Phase 3 — Evidence-backed Quality Report + fix confirmation
                            │
       Phase 4 — Writer pass (disjoint parallel groups or sequential fallback)
                            │
       Phase 5 — Post-edit re-audit + optional authorized delivery
                            │
                   refreshed hierarchy
```

Each phase has a gate. Do not skip forward. See `references/audit-and-update.md` for the per-phase detail and Quality Report format.

### Phase 0 — Scan + Gap detection + Churn signal

Four reads, no writes:

1. **Bind and scan one repository.** Resolve the intended target with
   `git -C <candidate> rev-parse --show-toplevel` and confirm it is the target
   the user placed in scope. Resolve `skill_dir` to the absolute directory
   containing this `SKILL.md`, then run:

   ```bash
   sh "$skill_dir/scripts/audit-agents-md.sh" "$resolved_root"
   ```

   Treat a root-validation failure as a stop, not partial
   evidence. The output lists every `AGENTS.md`, `CLAUDE.md` (with symlink
   target), `REVIEW.md`, native adapter, current line count, **and a folder
   coverage map**: each directory (depth ≤ 2) containing a configured source
   type, with its source-file count, source LOC, and whether it has its own
   `AGENTS.md` (with line count). The helper is a candidate generator, not an
   exhaustive definition of operational code; add an evidence-backed candidate
   manually when an uncounted file type carries real invariants.
   This table is the gap-detection input — read it, don't recompute it by hand.
2. **Tree scan.** Prefer `treezip .` (compressed, AI-readable tree; `npm i -g treezip`) over raw `tree` — it brace-groups siblings and hardcodes an aggressive noise filter (VCS dirs, `node_modules`, venvs, caches, `DerivedData`, worktrees under `.claude/`), so the structure fits in context without hand-filtering. Fall back to `tree -dL 2 .` (`-dL 3` for monorepos) when treezip isn't installed. Either way, **budget the read**: if the output is dominated by one noisy subtree (vendored deps, build products, checked-in worktrees), locate where the real source tree resumes and read that section — never page through build noise, and never write a one-off script to parse the tree.
3. **Gap folders — select, don't enumerate.** From the coverage map, a folder is a gap **candidate** only when all of these hold:
   - **Code-bearing:** it has real source files (the map's SRC-FILES column), not just data, assets, generated output, or planning artifacts.
   - **Substantial:** rough floor ~10 source files or ~1,500 LOC. Below that, a folder earns a file only if it holds a genuinely dangerous invariant.
   - **Invariant-dense:** it owns rules an agent can't infer from the code — protocol facts, ordering contracts, "never do X" traps, local test gotchas. A folder of conventional glue (small utility helpers, thin view wrappers, generated bindings, test scaffolding) gets **no file no matter its size** — the root doc plus code reading covers it.
   - **Not already covered:** its nearest ancestor `AGENTS.md` doesn't already carry the folder's rules. Prefer one file at the subsystem root (e.g. `src/transcription/`) over one per leaf (`cloud/`, `engine/`, `streaming/`).

   Expect to **skip most folders.** A healthy pass on a mid-size repo adds 2–4 folder files, not one per directory. In the preliminary scope report, list skipped candidates with a one-line reason each ("conventional UI code", "covered by root") so the user can veto.
4. **Churn signal — the steering trick.** For each tracked existing doc,
   resolve the last commit that changed it:
   ```bash
   doc="path/to/AGENTS.md"
   doc_commit=$(git log -1 --format=%H -- "$doc")
   ```
   Then, for the source files that doc references (anything matching
   `\b[\w./-]+\.[a-z]+:\d+\b` in the doc), list commits strictly after that
   boundary:
   ```bash
   referenced_file="path/to/source-file"
   git log --oneline "$doc_commit..HEAD" -- "$referenced_file"
   ```
   This excludes the doc's own baseline commit, including source changes made
   in that same commit. If the doc has no committed baseline (for example, it
   is untracked), mark it **highest-risk / current-worktree-only**: do not
   report zero churn, and audit every referenced claim against the current
   worktree because historical prioritization is unavailable.
   Also inspect staged, unstaged, and untracked paths before lowering priority:

   ```bash
   git status --short
   git diff --name-only
   git diff --cached --name-only
   git ls-files --others --exclude-standard
   ```

   **This steers the audit; it does not prove drift.** Commits, staged changes,
   unstaged changes, or file growth make references higher risk. Appends after
   a cited line may leave that line valid, so verify every cited claim against
   the current worktree. Files with no committed or working-tree churn can be
   lower-priority.

### Phase 1 — Preliminary scope report

Output inventory and proposed audit scope only. Do not assign scores or claim
drift before auditors verify the underlying statements. Include:

| Surface | Count | Scan status | Churn / risk notes |
|---|---|---|---|
| `AGENTS.md` | N | inventoried | … |
| `CLAUDE.md` companions | N | ✅ / ⚠ | … |
| `REVIEW.md` | N | inventoried | … |
| Gap candidates | N | selected | List |
| Native adapters | N | inventoried | List |

Then the **coverage table** — every folder returned by the Phase 0 map, plus
any manually identified operational folder the configured source types missed,
so the user sees what exists, how big it is, and what you propose:

| Folder | Src files | Src LOC | AGENTS.md decision | Scoped REVIEW.md decision |
|---|---|---|---|---|
| `src/api/` | 41 | 7,200 | audit existing (65 lines) | audit existing |
| `src/transcription/` | 29 | 4,800 | **author** (invariant-dense) | propose author: distinct protocol risks |
| `src/components/` | 76 | 13,000 | skip: conventional UI, covered by root | skip: root review policy covers it |
| `src/utils/` | 8 | 400 | skip: small utility folder | skip: no distinct review risks |

Every skipped row carries its one-line reason. Ask the user for any scope item
the request did not already settle:

1. Which files to audit (default: all instruction files in scope, prioritized by churn)
2. Which gap-folder `AGENTS.md` files to author and, separately, which exact
   scoped `REVIEW.md` paths are authorized (default: invariant-dense AGENTS
   candidates only; no new scoped REVIEW files without evidence and explicit
   path-level approval)
3. Whether Claude companions are in scope for newly authored files

If the request explicitly fixes all three decisions—for example, an all-files
read-only audit with no gap authoring—record that as the Phase 1 confirmation
and continue without a redundant question. Never infer write authorization
from an audit-only request.

### Phase 2 — Auditor pass

After the user confirms scope, assign up to **3–5 independent auditors**, one
per logical group of files. Run them in parallel only when subagents and enough
capacity are available; otherwise audit the same groups sequentially. Sample
grouping for a typical repo:

- Auditor A: root `AGENTS.md` + `REVIEW.md` + `scripts/AGENTS.md` + `scripts/REVIEW.md` (orchestration + pipeline)
- Auditor B: `src/AGENTS.md` + `src/REVIEW.md` (design system / styles)
- Auditor C: `src/services/AGENTS.md` + `src/stores/AGENTS.md` + their `REVIEW.md` (TypeScript code refs)
- Auditor D: `src/ui/AGENTS.md` + `src/ui/REVIEW.md` (UI module contract)

Each auditor follows the **falsifiable-claim discipline** — see `references/agent-dispatch.md` Auditor section. They:

- Quote each statement that names `file:line` / symbol / count
- Verify with `grep -n` / `sed -n` / `wc -l` / `ls`
- Report **VERIFIED ✓** / **STALE: <actual>** / **INCORRECT: <reality>** /
  **MISSING: <new content>** / **UNVERIFIED: <reason>** /
  **INTERNAL CONTRADICTION: <conflicting claims>**
- Anchor an absent-content finding without a source claim line as
  `- [coverage] <path/scope> — MISSING: <new content>`
- Do **not** edit. They return a findings list only.

Use the churn signal from Phase 0 to focus their attention.

### Phase 3 — Evidence-backed Quality Report + triage

After auditors return, publish the Quality Report from
`references/audit-and-update.md`. Use verified-claim and finding counts, never
subjective scores. Include each evidence-backed finding and its command, then
classify the returned findings:

- **High impact** — rule is now wrong (e.g., "every `$playback.set` must live in audio-player.ts" is no longer true). These are dangerous; future agents will misroute work.
- **Medium impact by default** — content missing (new files, new exports, new
  verbs not in the manifest). Raise to high when the omission hides a safety,
  security, migration, or public-contract rule.
- **Low impact** — line numbers shifted but semantic content correct. Cosmetic; batch these.
- **Internal contradiction** — same doc says X in §1 and not-X in §8. Pick the truth, propagate.

Decide which to fix this pass vs. defer. Default: fix high + medium; fix low
only in surrounding edits. Name every proposed new `AGENTS.md` and scoped
`REVIEW.md` path separately, and obtain fix-scope confirmation before
dispatching writers.

For a read-only/dry-run request, or when no fixes are accepted, stop on the
no-write terminal path after this report: state that no writer ran, no files
changed, and Phase 5's post-edit and adapter-generation steps are not
applicable. A repeated helper snapshot may prove the live tree stayed
unchanged, but do not call it a post-edit re-audit.

### Phase 4 — Writer pass

Assign writers with the same disjoint grouping. Use parallel writers only when
the platform supports them and no two writers can touch the same file;
otherwise patch the groups sequentially.

**Existing-file correction writers** get:

- Target file paths
- The auditor's findings list for that group
- Instructions to **preserve voice, structure, length** (see Non-negotiable #4)
- Permission to re-grep for recounts (frequency tables) but not re-audit
They apply Edit calls in place, add no new sections, and report touched paths
plus a 3-line summary per file.

**Authorized gap-file authors** get the exact approved `AGENTS.md` path, the
separate scoped-`REVIEW.md` authorization decision, and the closest sibling
used as the structural model. They may create only those authorized new files;
an unapproved scoped review need returns as a recommendation, not a write.
See the separate writer scaffolds in `references/agent-dispatch.md`.

### Phase 5 — Post-edit re-audit + optional delivery

1. Re-run `sh "$skill_dir/scripts/audit-agents-md.sh" "$repo_root"` — diff
   against the Phase 0 snapshot. Surface counts should match (or +N for gap
   folders newly created). No new orphan symlinks.
2. Spot-check 2–3 high-impact corrections via grep — confirm the new ref points where the doc claims.
3. Report the verified diff and dirty-tree state. Create commits only when the
   user explicitly authorized commits for this run; keep concerns separable.
4. After the AGENTS hierarchy is refreshed and the `REVIEW.md` decision is
   recorded, ask which native review adapters to generate: Copilot, Devin,
   Greptile, or none. Skip the question when the user explicitly bounded the
   run to audit-only/no adapters. Generate only the explicitly selected
   adapters, validate them against the completed hierarchy, and do not reopen
   the writer pass.
5. Push or trigger remote CI only when separately authorized. Otherwise hand
   back the local changes and exact verification evidence.

## Creative steering signals

These are the under-used patterns. Reach for them when the audit feels generic.

- **`git log <doc-commit>..HEAD`** (Phase 0) — prioritizes the order of a full
  falsifiable-claim pass toward files that changed strictly after the doc's
  committed baseline. It never removes a confirmed-scope claim from the audit.
  An untracked doc has no baseline and remains highest-risk/current-worktree-only.
- **File-size delta as drift risk.** If a referenced file grew 2× since the
  doc's last edit, prioritize its references, then verify them individually;
  growth after a cited location does not necessarily shift that location.
- **`ls` against "NOT YET LANDED" stubs.** A doc's stub-table is a falsifiable claim too. `ls` each alleged-missing file; if it exists, the stub is wrong.
- **Frequency-table auto-recount.** Every numbered table in the doc (colors, font-sizes, spacing, escape-html call counts) is recountable via `grep -c`. Recount before correcting.
- **Cross-doc consistency.** If two docs independently cite the same symbol's location, both must agree. A pre-edit grep finds the surviving stale one.
- **Symbol rename detector.** If the auditor finds "function `foo` no longer exists at the cited line", run `git log -S 'foo' -- <file>` to find the rename commit. Update to the new name.
- **Stub-graduation sweep.** Any line containing "NOT YET LANDED" / "not yet built" / "deferred" is a candidate for an `ls`-based audit.
- **Test-file existence cross-check.** Manifest tables that claim "Tests: none" can be falsified by `ls <module>.test.*`.
- **Coverage-map thresholds as a conversation, not a law.** The ~10-file / ~1,500-LOC floor filters candidates; the invariant-density test decides. A 4-file folder holding a wire protocol earns a file; a 40-file folder of CRUD forms doesn't.
- **Mine merged-PR descriptions and review findings for gap-file content.** The invariants worth writing down usually surfaced somewhere: adversarial review rounds, PR descriptions, fix commits (`git log --grep=fix -- <folder>`). Verify each against HEAD before encoding it — a review finding may have been fixed differently than described.

## Reference routing

Read the smallest reference set that unblocks the current decision.

| Need | Reference |
|---|---|
| Quality Report format, drift categories, post-edit verification, falsifiable-claim discipline | `references/audit-and-update.md` |
| Auditor + writer prompt scaffolds | `references/agent-dispatch.md` |
| AGENTS authoring, folder scoping, WHAT/WHY/HOW filter (applies to in-place edits too) | `references/agents-md-format.md` |
| Companion `CLAUDE.md` symlinks, native review adapter rules, cross-agent surfaces | `references/agent-entrypoints.md` |
| `REVIEW.md` purpose, root/scoped split, severity tagging | `references/review-context.md` |

### Quick-start mapping

| Situation | Start with | Then read |
|---|---|---|
| Big refactor just landed; sweep all docs | `references/audit-and-update.md` | `references/agent-dispatch.md` |
| Just need to refresh frequency tables | `references/audit-and-update.md` (recount section) | — |
| Add AGENTS.md for newly-discovered code folder | `references/agents-md-format.md` | `references/agent-entrypoints.md` |
| REVIEW.md needs severity refresh after rule changes | `references/review-context.md` | `references/audit-and-update.md` |

## Final output expectations

When you finish a run, return:

1. **Phase 0 scan** — initial surface counts and gap folders identified
2. **Preliminary scope report** — inventory, coverage, churn, and audit scope
3. **Quality Report** — pre-edit verified-claim counts and drift findings
4. **Triage decision** — which findings landed this pass, which deferred
5. **Files edited + files authored** — explicit list with line-count deltas,
   or `none` on the no-write path
6. **Companion symlink status** — existing companions verified; new ones only
   when Claude support was requested
7. **Re-audit diff** — Phase 5 output vs Phase 0 after writes; for a no-write
   run, state `not applicable` and optionally report an unchanged snapshot
8. **Delivery state** — uncommitted local changes, or authorized commit SHAs /
   push / CI status
9. **Unresolved unknowns** — keep these in the audit response/open-question
   artifact, not in durable instruction files
