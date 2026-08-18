# Codex and loop mechanics

Load this reference while running Shared Phase 2 or Mode C. The main skill owns
authority, budgets, and stop conditions.

## Durable run layout

Use `${XDG_STATE_HOME:-${HOME}/.local/state}/codex-review-loop/<run-id>` with
permissions constrained by `umask 077`:

```text
manifest.md
ledger.md
wave-N/
  <lens>.prompt.md
  <lens>.events.jsonl
  <lens>.final.md
  <lens>.stderr.log
branches/
  <branch>/
    <lens>.prompt.md
    <lens>.events.jsonl
    <lens>.final.md
    <lens>.stderr.log
```

The prompt file is the canonical input. JSONL stdout is the event trace, the
`-o` file is the final response, and stderr is diagnostic evidence. Never merge
these streams: a final response extracted later from mixed output is not a
reliable resumable artifact.

Record the exact command and exit status in the manifest. On success require a
non-empty `.final.md`; on failure preserve every stream and mark the lens
blocked.

## Full-tree Mode A invocation

Inspect `codex exec --help`, then invoke full-tree review with a read-only
sandbox and prompt stdin:

```bash
artifact="$run_dir/wave-N/$lens_slug"
codex exec -C "$repo_root" --sandbox read-only --json \
  -o "${artifact}.final.md" - \
  < "${artifact}.prompt.md" \
  > "${artifact}.events.jsonl" \
  2> "${artifact}.stderr.log"
```

Mode A intentionally does not call `codex exec review`, whose native target is
a diff. Use the configured/default model unless the user selected a supported
override. Complex instructions belong in the prompt file, not an interpolated
shell argument.

## Mode B invocation

Resolve each branch to a commit, create a detached disposable worktree, and run
native diff review from that worktree. This leaves the user's checkout and
dirty files untouched.

```bash
git -C "$repo_root" worktree add --detach "$branch_worktree" "$branch_ref"
artifact="$run_dir/branches/$branch_slug/$lens_slug"
mkdir -p "$(dirname "$artifact")"
codex exec -C "$branch_worktree" --sandbox read-only review \
  --base "$base_sha" --json -o "${artifact}.final.md" - \
  < "${artifact}.prompt.md" \
  > "${artifact}.events.jsonl" \
  2> "${artifact}.stderr.log"
```

After the process is terminal, remove only that recorded disposable worktree.
Keep it and report the path if ordinary explicit removal fails.

## Reviewer output contract

Require the first non-empty line to be one of:

```text
Verdict: CLEAN
Verdict: FINDINGS
Verdict: BLOCKED
```

Require exactly one `Trace:` line. Require `Blocker:` for `BLOCKED`.
`FINDINGS` has one or more lines in this exact shape:

```text
- [critical|high|medium|low] <headline> | Evidence: <path:line> | Trigger: <scenario> | Impact: <consequence>
```

`CLEAN` has no finding lines. Run `scripts/scan-verdicts.sh` against final
messages before synthesis. Treat a non-zero scanner result as malformed review
evidence, not a clean verdict.

## Concurrency

Launch independent reviews concurrently only within the host's process/task
limit. Keep a `lens -> PID/process -> four artifacts` map. Wait using the
host's normal update interval and record each terminal exit. Never assume a
large fixed process count is safe.

## Shared Phase 3 — collect and verify

Build a ledger keyed by `(file, defect-class)`:

- collapse exact duplicates while retaining every originating lens;
- distinguish candidate findings, known/by-design behavior, out-of-scope
  observations, and claims that may already be fixed; and
- independently verify every substantive candidate against the recorded
  target SHA before allowing remediation.

A source-blind verifier returns `CONFIRMED`, `REFUTED`, or `PARTIAL`, cited
evidence, and a concrete scenario. The controller still checks its evidence.

## Mode C lanes

Create every fix lane before dispatch and base it on the recorded integration
SHA. Assign a disjoint owned-file set and list sibling-owned exclusions.
Same-file findings belong to one lane.

Each lane follows this proof chain:

1. Reconfirm the authorized finding.
2. For behavior-changing bugs, use `tdd`: prove a focused stable-seam test RED
   before production edits, then GREEN. Record a user-approved exception when
   RED-first does not apply.
3. Implement only the proved scope.
4. Run the permitted local gate.
5. Dispatch a fresh read-only lane-diff reviewer.
6. Have the controller inspect the diff and rerun the decisive gate.

Use the same chain for configuration, documentation, merge fallout, and
apparently trivial repairs. The integration checkout is not a fix lane.

## Exact-SHA integration

A green claim is valid only for the exact lane head SHA and every required
gate. If commits or remote actions are not authorized, stop at a verified local
patch and report that proof rung.

When integration is authorized, merge one reviewed lane at a time. Re-establish
review and test proof after rebasing a remaining lane. Run the integration gate
after each batch. A regression creates a new isolated reviewed lane.

## Additional waves

One 5–8-lens wave is the default review budget. More than eight lenses or any
fresh wave requires an explicit finite bound. Re-map the current integration
SHA and derive new lenses for an authorized wave; do not reuse the old set
verbatim or prime reviewers with an expected result.

Use only the convergence and budget stop conditions in Shared Phase 4 of the
main skill. Report raw candidates, verified verdicts, repaired findings,
integrated SHAs, residuals, and the exact stop condition for each wave.
