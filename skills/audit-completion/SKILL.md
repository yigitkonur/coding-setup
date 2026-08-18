---
name: audit-completion
description: Use only when the user explicitly asks for an evidence-backed completion
  audit of a session, plan, branch, or PR; remediation requires separate explicit
  authorization.
metadata:
  disable-model-invocation: 'true'
---

# Check Completion

Audit claimed completion without trusting prior reports. **Phase 1 — Audit**
makes no intentional project or external writes: scan task/session/plan/branch claims, classify every item into
one of 22 statuses with cited evidence, and deliver a markdown table.
**Phase 2 — Remediate** runs only when the user separately and explicitly asks
this skill to fix the audited rows. An audit request alone never authorizes edits,
commits, external writes, or destructive cleanup.

## Qualifying explicit requests

The phrases below qualify only when the user explicitly invokes this skill or
asks for the full evidence-backed audit. They are examples, not permission for
the model to start this user-invoked workflow implicitly.

- *"are we done?" / "what's left?" / "did we actually finish X?"*
- *verifying a claimed-done session, plan, branch, or PR before declaring complete*
- *producing a status report on a multi-step task with evidence per item*
- *catching silent gaps — tasks that were started, assumed complete, deferred, or forgotten*
- *recovering from a crashed / interrupted / half-finished execution by enumerating what remains*
- *converting a casual "I think we're good" into a rigorous completion audit*
- *triaging a TodoList where statuses drifted from reality*

Do NOT use when:

- verifying a single claim before making it — use the Gate Function inline as a local verification gate, not the full audit
- evaluating reviewer comments, bot comments, or external review docs → use
  `receiving-code-review`
- planning *upcoming* work from GitHub issues → the `gh` CLI directly (the run-issue-tree skill was retired)
- reviewing someone else's PR or branch diff → use `code-review`
- debugging a runtime failure → use the repository's debugging workflow

## The 22-status taxonomy (load-bearing)

Every task gets exactly one status. If tempted to invent a 23rd, don't — pick the closest existing one and explain the borderline in the Evidence column. Full definitions, detection rules, evidence patterns, and borderline examples live in `references/status-taxonomy.md`.

| Status | Shape |
|---|---|
| `Implemented` | Fully complete, tested, working as intended (audit-terminal) |
| `Partially Implemented` | Core logic exists; edges / error-handling / sub-steps missing |
| `Implemented but Untested` | Written; never validated or run |
| `Implemented but Broken` | Was working; now failing due to regression / dependency change |
| `Implemented but Outdated` | Done against old specs; superseded by a requirement change |
| `Assumed Complete` | Marked done without actual verification — **treat as suspect** |
| `Incorrectly Implemented` | Done but wrong, misunderstood, or misaligned with requirements |
| `Stalled` | Started; hit a blocker; never resumed |
| `Timed Out` | Process abandoned or killed mid-execution |
| `Crashed` | Failed with an unhandled error |
| `Skipped` | Bypassed intentionally without a valid reason |
| `Forgotten` | In scope; never addressed; never flagged |
| `Blocked` | Cannot proceed — explicit unresolved dependency |
| `Deferred to Human` | Flagged for human input; never returned to (audit-terminal) |
| `Deprioritized` | Pushed back without a clear plan to return (audit-terminal) |
| `Superseded` | Replaced by another task — **verify the replacement is `Implemented`** (audit-terminal) |
| `Cancelled` | Explicitly removed from scope — confirm intentional (audit-terminal) |
| `Ambiguous` | Requirements were unclear — implementation may be wrong or missing |
| `Duplicate` | Same task exists elsewhere — identify canonical version, confirm complete |
| `Planned / Queued` | Scheduled but never started |
| `Not Planned` | Never scoped but clearly relevant — flag for inclusion |
| `Out of Scope` | Confirmed does not belong (audit-terminal) |

**Audit-terminal outcomes** (allowed in the Phase 2 completion report):
`Implemented`, `Deferred to Human`, `Deprioritized`, `Cancelled`, `Out of
Scope`, `Superseded` (replacement verified), and the exact Ended-column
qualifier `Blocked — unresolvable` (with dependency, owner, and next step).
Audit-terminal means the row is closed for this authorized audit; it does not
mean the underlying work was completed. Any other status in the completion
report is a failure of this skill.

## Non-negotiable rules

1. **Audit first, remediation only by separate authority.** Deliver the Phase 1
   table before any edit. If remediation was not explicitly requested, stop
   after the audit and ask no question that implies edits are already approved.
2. **Never default to `Implemented`.** Any doubt → not `Implemented`. Pick the most-pessimistic applicable status.
3. **`Assumed Complete` is suspect.** Every `Assumed Complete` row gets a follow-up verification or a status downgrade.
4. **Every non-`Implemented` row has a concrete `Action Required`.** "Revisit later" is a failure — state what to run, what to check, what to decide.
5. **Evidence before status.** Each `Implemented` row names specific evidence (test output, commit SHA, file state, observed behavior). No evidence → no `Implemented`.
6. **Authorized remediation order is blockers → broken → missing →
   untested.** Not the order tasks were written.
7. **Authority remains scoped.** Even during Phase 2, stop before commits,
   pushes, PR/issue changes, deployment, destructive cleanup, or any other side
   effect the user did not authorize.
8. **Total audit-terminal coverage applies to an authorized Phase 2 run.** A Phase 1
   audit may correctly end with non-terminal statuses and required actions.

## Required workflow

### Phase 1 — Audit

#### Step 1. Disambiguate scope

State what "in scope" means for this audit before enumerating tasks. See `references/scope-disambiguation.md` for picking when the user's ask is broad.

Options: **session** (everything this conversation has been asked to do) · **plan** (tasks in a specific plan/TodoList) · **branch** (everything on the current git branch since divergence) · **PR** (commits + TODO comments + linked issues on an open PR) · **custom** (explicit list).

If no scope was named, pick the most comprehensive that still produces a finite list, and state the choice.

#### Step 2. Enumerate tasks from all six sources

Capability-detect every source before scanning it. Mark unavailable sources in
the report and never imply exhaustive coverage over data the host does not
expose. Extraction recipes are in `references/audit-sources.md`.

| Source | What it reveals |
|---|---|
| Conversation messages | User asks; agent promises; "I'll do X next" never done |
| Tool-call history (Edit/Write/Bash) | What was actually modified; what was attempted and failed |
| TodoList state | Explicit task list with statuses the agent kept |
| Git log + diff | Committed work, commit boundaries, rename/delete operations |
| Test output / CI | Pass/fail per test; regressions since last known-good |
| Current-session command trace | File operations invisible to git until committed; inspect persistent shell history only with explicit permission |

Combine into a deduplicated flat list.

#### Step 3. Classify each task with the Gate Function

```
For status = `Implemented`:
  1. IDENTIFY what evidence would prove this task is complete
  2. RUN the verification (or locate existing evidence in this session)
  3. READ the output / diff / state
  4. VERIFY the evidence matches the task. File existence, a commit, or a
     successful build proves only existence, delivery, or compilation unless
     that is itself the full acceptance criterion; behavior-changing work
     requires a task-specific test or observed behavior.
  5. ONLY THEN assign `Implemented`

For any other status:
  - Pick the most-pessimistic applicable status
  - Cite the specific evidence that rules out `Implemented`
```

Prefer non-mutating verification. Before a test/build/CI command that can write
caches or artifacts, spend significant compute, or contact a remote service,
state the effect and obtain any authority the current audit request does not
already provide. Existing evidence may justify a lower status when a fresh run
is not authorized.

What "real evidence" looks like per status class is in `references/evidence-patterns.md`. The discipline of distrust — when to downgrade vs. upgrade, borderline cases — is in `references/ruthless-auditing.md`.

#### Step 4. Deliver the audit table

```markdown
## Audit

Scope: <which scope + source list>
Sources scanned: <6 sources with one-line summary each>

| # | Task | Status | Evidence | Blocking? | Action Required |
|---|------|--------|----------|-----------|-----------------|
| 1 | <task> | `Implemented` | <evidence citation> | No | — |
| 2 | <task> | `Implemented but Broken` | <evidence + what broke> | No | Fix <failure>; re-run <command> |
| 3 | <task> | `Blocked` | <what's blocking> | Yes | <concrete next step to unblock> |
```

Every non-`Implemented` row MUST have `Action Required`. Rows with `Yes` in Blocking rise to top of Phase 2. Full formatting rules and citation style live in `references/output-format.md`.

If the audit is saved to a markdown file, run `bash scripts/check-task-status.sh <audit.md>` before Phase 2. The checker reports status counts, invented statuses, and non-`Implemented` rows missing `Action Required`. Usage and exit codes are in `scripts/check-task-status.md`.

### Phase 2 — Remediate (only when explicitly authorized)

If the user asked only to audit, stop after Step 4. Return the table and its
action-required column as the final result. Do not silently continue here.

#### Step 5. Execute in priority order

```
1.  Blockers — resolve, or document why unresolvable
2.  `Implemented but Broken` / `Implemented but Outdated` — fix regressions
3.  `Incorrectly Implemented` — correct misunderstandings
4.  `Stalled` / `Crashed` / `Timed Out` — re-spawn and complete
5.  `Partially Implemented` — finish edge cases, error handling, sub-steps
6.  `Forgotten` / `Not Planned` (relevant) / `Planned / Queued` — implement
7.  `Implemented but Untested` / `Assumed Complete` — verify (retest, re-run, confirm)
8.  `Skipped` (no valid reason) — implement or change to `Out of Scope` with rationale
9.  `Ambiguous` — decide only reversible implementation details; defer
    requirement, product, scope, security, or architecture decisions to the user
10. `Duplicate` — verify canonical is `Implemented`; mark duplicate `Superseded` with reference
11. `Superseded` — verify replacement is `Implemented`; if not, recurse on replacement
12. `Deferred to Human` / `Deprioritized` / `Cancelled` / `Out of Scope` — audit-terminal; document
```

Full one-at-a-time remediation discipline and per-status recipes are in `references/remediation-workflow.md`.

#### Step 6. Handle blockers surgically

A blocker that cannot be resolved does not justify halting remediation. Document it and continue. Criteria for "genuinely unresolvable" vs. "I just don't want to deal with it," and the documentation format, are in `references/blocker-handling.md`.

#### Step 7. Deliver the completion report

```markdown
## Completion Report

Started: <N tasks audited, M rows needing remediation>
Status totals: audited=<N>; remediation rows=<M>; remediated to `Implemented`=<X>; audit-terminal non-`Implemented`=<Y>; non-terminal remaining=0

| # | Task | Started | Ended | Evidence |
|---|------|---------|-------|----------|
| 1 | <task> | `Implemented but Broken` | `Implemented` | <test output green> |
| 2 | <task> | `Blocked` | `Blocked — unresolvable` | <next step documented> |
| 3 | <task> | `Deferred to Human` | `Deferred to Human` | <named open question + owner> |
```

Every row ends at an audit-terminal outcome. If the report is saved, run `bash scripts/check-task-status.sh <report.md>` before declaring done — the checker fails if any `Ended` value is invented or non-terminal.

## Output contract

For an audit-only run, produce artifacts 1–3. For an explicitly authorized
audit-and-remediate run, produce all artifacts in order:

1. Scope declaration (after Step 1)
2. Source-scan summary (after Step 2) — one line per source with counts or "no results"
3. **Phase 1 audit table** (after Step 4) — discrete artifact before any remediation
4. Remediation log (during Steps 5–6) — per-task "Fixed X by Y, evidence: Z" entries
5. Blocker documentation (as they arise in Step 6)
6. **Phase 2 completion report** (after Step 7) — final table, every row audit-terminal

Artifacts 3 and 6 are the headline deliverables. Everything else is supporting.

## Rationalizations to counter

Agents under pressure default to `Implemented`. High-signal counters:

| Rationalization | Counter |
|---|---|
| "Everything looks done, it's probably fine" | "Probably" is not a status. Run the Gate Function per task. |
| "The agent reported success earlier" | Agent reports are not evidence. Re-verify independently. |
| "I'll audit later; let me fix the one obvious thing first" | No. Audit first. Fixing while auditing defeats the audit. |

Full table and pressure scenarios live in `references/rationalizations.md`. Forbidden phrases ("probably fine", "looks good") and preferred phrasing live in `references/voice-discipline.md`.

## Guardrails and recovery

- Do not deliver the completion report without the audit table preceding it.
- Do not claim `Implemented` without running the specific verification this message.
- Do not default `Assumed Complete` rows to `Implemented` when retesting — pick the actual audit-terminal outcome.
- Do not produce a completion report for an audit-only run; non-terminal rows
  in its audit table are valid findings, not failures.
- Continue through authorized reversible remediation, but always pause at an
  authority, security, credential, destructive, or external-action boundary.

Recovery moves:

- **Source scan taking too long** — set a per-source budget (e.g., 10 min). Noise with no signal → document and move on.
- **100+ tasks** — re-disambiguate scope; split into sub-audits.
- **Audit revealed the scope itself was wrong** — pause once, re-scope, restart Phase 1.
- **Remediation surfacing new tasks** — add each as a new row with a status; do not let scope creep silently.

## Reference routing

| File | Read when |
|---|---|
| `references/status-taxonomy.md` | Classifying — full definitions, detection rules, evidence patterns, borderline examples for all 22 statuses |
| `references/audit-sources.md` | Step 2 — extraction recipes per source (messages / tool trace / TodoList / git / tests / bash) |
| `references/evidence-patterns.md` | Step 3 — what "real evidence" looks like per status class; what is NOT evidence |
| `references/ruthless-auditing.md` | Mid-Phase-1 — discipline of distrust; when to downgrade vs. upgrade; borderline cases |
| `references/remediation-workflow.md` | Phase 2 — priority order, one-at-a-time discipline, per-status remediation recipe |
| `references/blocker-handling.md` | Phase 2 blocker — "unresolvable" criteria, documentation format, when to escalate |
| `references/output-format.md` | Formatting audit table or completion report — column rules, evidence citation style, audit-terminal requirements |
| `references/rationalizations.md` | RED baseline — excuses that bypass audit rigor; pressure scenarios |
| `references/scope-disambiguation.md` | Step 1 — picking the right scope; session vs. plan vs. branch vs. PR |
| `references/voice-discipline.md` | Writing rows and log entries — forbidden phrases, preferred phrasing, citation style |
| `scripts/check-task-status.sh` | Deterministic table check for saved markdown — counts, unknown statuses, missing actions, non-terminal endings |
| `scripts/check-task-status.md` | Usage, input shapes, output fields, exit codes for the checker |

## Final checks

- [ ] scope declared and matches the user's ask
- [ ] all 6 audit sources scanned (or explicitly marked unavailable)
- [ ] audit table delivered as discrete artifact before any remediation
- [ ] every row has exactly one of the 22 statuses (no invented statuses, no multi-status cells)
- [ ] every non-`Implemented` row has a concrete `Action Required`
- [ ] every `Implemented` row cites specific evidence
- [ ] blockers documented with concrete next steps
- [ ] if Phase 2 was authorized, completion report shows every row at a
  audit-terminal outcome and non-terminal rows remaining = 0
- [ ] if Phase 2 was not authorized, no files or external state were changed
- [ ] saved markdown passes `bash scripts/check-task-status.sh <file>`
- [ ] zero forbidden phrases (grep-checked)
- [ ] rationalizations table consulted before declaring "everything looks done"
