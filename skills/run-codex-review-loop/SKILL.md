---
name: run-codex-review-loop
description: Use only when the user explicitly asks for repeatable Codex reviews across
  lenses or branches, optionally verifying and fixing confirmed findings in isolated
  worktrees.
metadata:
  disable-model-invocation: 'true'
---

# run-codex-review-loop

Run evidence-preserving Codex review waves through the installed CLI.

- **Mode A — full-tree audit:** inspect one checkout through distinct lenses.
- **Mode B — branch comparison:** review two or more commit refs without
  switching the user's checkout.
- **Mode C — verified fix loop:** verify findings, repair them in isolated
  lanes, review each repair, and optionally run another bounded wave.

Route a named multi-branch comparison to Mode B. Route explicit repair
authority to Mode C. Route other whole-project or multi-lens review requests to
Mode A. Use `code-review` for one small PR, commit, or uncommitted diff.

Modes A and B are read-only. A review request is not authority to change code,
commit, push, open or merge PRs, post comments, or trigger remote jobs. Mode C
requires explicit repair scope; each external action still needs its own
authority.

## Shared preflight

Resolve facts rather than assuming paths or CLI flags:

```bash
codex --version
codex exec --help
codex exec review --help
repo_root="$(git rev-parse --show-toplevel)"
git -C "$repo_root" rev-parse --verify HEAD
git -C "$repo_root" branch --show-current
git -C "$repo_root" status --short
```

Use the installed/default model unless the user selected a supported override.
Use the host's task limit for concurrency.

Store resumable evidence under durable user state, not `/tmp`:

```bash
state_root="${XDG_STATE_HOME:-${HOME}/.local/state}/codex-review-loop"
run_id="$(date -u +%Y%m%dT%H%M%SZ)-$(git -C "$repo_root" rev-parse --short HEAD)"
run_dir="$state_root/$run_id"
umask 077
mkdir -p "$run_dir"
```

Record `mode`, repository path, branch or refs, HEADs, dirty/clean state,
created-at time, lens plan, budget, commands, and artifact paths in
`$run_dir/manifest.md`. Prompt files are canonical inputs; never reconstruct a
prompt from shell history.

### Review budget

The default authority covers exactly **one wave of 5–8 distinct lenses**. If
five meaningful lenses cannot be formed, explain why and obtain a smaller
bound instead of padding the wave. More than eight lenses or any additional
wave requires explicit review-budget authority with a lens, wave, time, or
token bound. A request to continue until convergence supplies intent, but still
needs a finite bound before launching the expanded work.

## Shared Phase 0 — map the target

Map product purpose, entry points, trust and mutation boundaries, external
systems, data stores, tests, and documented invariants before designing
lenses. Use 1–3 fast, read-oriented available agents when the host supports
them; otherwise map the project in the controller. Explore read-only and treat
reports as steering leads, not proof.

Read project instruction, architecture, safety, schema, and operations files.
Prioritize contradictions between documented invariants and runtime behavior.

## Shared Phase 1 — design the wave

Read [lens-design.md](references/lens-design.md). Choose 5–8 non-duplicative
lenses within the default budget. Each lens must own a subsystem or failure
family and name overlap owned by other lenses. Preserve user focus verbatim.

Every lens must:

- read complete relevant files and trace at least one concrete path;
- report only correctness, security, data-loss, API-contract, stability, or
  material design risks;
- ignore style and generic best-practice advice;
- ground findings in file:line evidence, a trigger, and impact; and
- return `CLEAN` when its traced scope has no qualifying finding.

## Mode A — full-tree audit

### Shared Phase 2 — run full-tree reviewers

Create one directory per wave and four artifacts per lens:

```text
wave-N/<lens>.prompt.md
wave-N/<lens>.events.jsonl
wave-N/<lens>.final.md
wave-N/<lens>.stderr.log
```

Write the complete prompt to `<lens>.prompt.md`, then use full-tree `codex
exec`. Native `codex exec review` is diff-oriented and is not the Mode A
execution surface.

```bash
artifact="$run_dir/wave-N/$lens_slug"
codex exec -C "$repo_root" --sandbox read-only --json \
  -o "${artifact}.final.md" - \
  < "${artifact}.prompt.md" \
  > "${artifact}.events.jsonl" \
  2> "${artifact}.stderr.log"
```

Run independent lenses concurrently only within the host limit. After each
process terminates, record its exit status and prove all four artifacts exist.
Require a non-empty final message on success. A failed process is `BLOCKED`;
retain its JSONL and stderr and never silently replace or omit it.

The prompt must require this exact final-message contract, which
`scripts/scan-verdicts.sh` validates:

```text
Verdict: CLEAN|FINDINGS|BLOCKED
Trace: <entry point -> relevant path -> risky behavior, or why tracing blocked>
Blocker: <required only for BLOCKED>
- [critical|high|medium|low] <headline> | Evidence: <path:line> | Trigger: <scenario> | Impact: <consequence>
```

`FINDINGS` requires at least one finding line. `CLEAN` permits no finding line.
`BLOCKED` requires `Blocker:`. Do not add a heading before `Verdict:`.

### Shared Phase 3 — synthesize and verify

Run `scripts/scan-verdicts.sh` over the wave's `*.final.md` files. A malformed
report is blocked, not clean. Deduplicate by `(file, behavior)`, preserve the
originating lenses, and independently inspect every substantive candidate.
Classify it `CONFIRMED`, `PARTIAL`, or `REFUTED` with current file:line evidence
and a concrete trigger. A reviewer report alone is never proof.

Use this ledger:

| # | Severity | Finding | Evidence | Lenses | Verification | Status |
|---|---|---|---|---|---|---|

### Shared Phase 4 — stop or obtain a new budget

The default run stops after the first wave. Report that the default budget was
reached; do not call it convergence unless the evidence establishes a
convergence condition. Under an explicitly expanded budget, derive a fresh
wave and stop when one condition is proved:

- a complete wave yields no new confirmed substantive findings;
- two consecutive waves yield no new confirmed substantive findings;
- all remaining findings are explicitly accepted or out of scope; or
- the authorized bound is reached.

State the exact condition. Never manufacture extra lenses or findings to keep
the loop active.

## Mode B — branch comparison

Mode B reviews committed refs. It excludes dirty changes in the user's
checkout and never runs `git switch` or `git checkout` there.

1. Resolve the base and every target ref with `git rev-parse --verify` and
   record their exact SHAs. Missing refs are blocked unless the user separately
   authorizes a fetch.
2. Create a detached disposable worktree for each target ref under the run
   directory:

   ```bash
   branch_worktree="$run_dir/worktrees/$branch_slug"
   git -C "$repo_root" worktree add --detach "$branch_worktree" "$branch_ref"
   ```

3. Save a branch-specific prompt and review its diff against the resolved base
   through the disposable checkout:

   ```bash
   artifact="$run_dir/branches/$branch_slug/$lens_slug"
   mkdir -p "$(dirname "$artifact")"
   codex exec -C "$branch_worktree" --sandbox read-only review \
     --base "$base_sha" --json -o "${artifact}.final.md" - \
     < "${artifact}.prompt.md" \
     > "${artifact}.events.jsonl" \
     2> "${artifact}.stderr.log"
   ```

4. Validate the same output contract, independently verify substantive
   findings, and classify findings as branch-specific or shared.
5. Remove only the disposable worktree created for that ref after its process
   is terminal. If explicit cleanup fails, report the exact path and preserve
   it for rescue; never force-remove or alter the user's checkout.

Apply the same one-wave 5–8-lens default if each branch receives multiple
lenses. A single, identical branch-comparison lens per named branch is also
valid when that is the user's bounded request.

## Mode C — verified fix loop

Mode C starts with Shared Phases 0–3. Read
[prompt-templates.md](references/prompt-templates.md) and
[codex-and-loop-mechanics.md](references/codex-and-loop-mechanics.md) before
dispatching verifiers or fixers.

### C1 — authorize and group repairs

Confirm the exact findings and files the user authorized for repair. For each
candidate, use a source-blind read-only verifier; only `CONFIRMED` findings and
the proved portion of `PARTIAL` findings may enter a fix group. Group by shared
files and subsystem. Every group gets a disjoint owned-file set.

### C2 — repair and review isolated lanes

Create one isolated worktree and branch per group from the recorded integration
SHA. Every code, test, configuration, documentation, or fallout fix occurs in
such a lane. For behavior-changing bug fixes, the fixer follows `tdd` at a
stable public seam: add or select a focused test, observe it fail for the
reported defect before production edits, then make it pass. Skip RED-first only
for a documented user-approved exception. The fixer reconfirms the defect,
makes only authorized changes, and runs the strongest permitted local gate.

Dispatch a fresh read-only reviewer for the lane diff. A lane cannot complete
with unresolved critical/high findings. A fixer's or reviewer's report remains
a claim until the controller inspects the diff and reruns the relevant gate.

### C3 — integrate exact proof

Commits, remote CI, pushes, PRs, and merges occur only when individually
authorized. When used, tie every conclusion to the exact lane head SHA. Merge
reviewed, green lanes one at a time. If integration moves, rebase or recreate
remaining lanes and re-establish their review and test proof.

Run the integration gate after each batch. Route every regression or merge
fallout, including apparently trivial fallout, through a new isolated reviewed
lane. Never repair it inline in the integration checkout.

### C4 — optional fresh wave

A fresh review wave is additional budget. Launch it only within an explicit
expanded bound. Give fresh reviewers project laws and the fixed/refuted ledger,
but do not prime them with the expected result. Return to C1 only for newly
verified findings within the authorized repair scope.

## Resume and rescue

Use the user-provided run directory or locate runs under
`${XDG_STATE_HOME:-${HOME}/.local/state}/codex-review-loop`. Read the manifest,
artifact map, process exit records, and ledger before doing work.

- Resume only missing or blocked review artifacts whose target SHA is
  unchanged.
- Resume Mode C at the first incomplete recorded step; never repeat a fix or
  external action based only on an agent report.
- Create a new run if repository path, target refs, prompt intent, or target
  SHAs differ from the manifest.

## Final output

Return the durable run directory, mode, exact target SHAs, authorized budget,
wave/lens or branch matrix, blocked work, artifact validation result,
deduplicated and independently verified ledger, and exact stop condition. For
Mode C also return lane paths, changed files, review results, gates and exact
SHAs, external actions actually authorized and performed, integration result,
and residual findings.
