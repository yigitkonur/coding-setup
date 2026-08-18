# Prompt templates

Adapt bracketed fields to the mapped project. Keep the starred trust and output
clauses. Phase labels match the main skill.

## Explorer — Shared Phase 0

> Map `[repository or subsystem]` read-only for a bounded review wave. Focus on
> `[structure and build | runtime and data flow | tests and domain laws |
> history and operational risk]`. Return a compact digest of responsibilities,
> entry points, trust and mutation boundaries, external systems, hard project
> invariants, test posture, and recently changed risk areas. Cite paths. Treat
> credentials as secrets and redact their values. Your final response is the
> digest; make no edits or external changes.

Synthesize explorer digests into a project map and a laws/known-behavior
ledger. Explorer claims are steering leads, not findings.

## Reviewer — Shared Phase 2

Write one prompt file per lens and pass it on stdin to full-tree `codex exec`.
Use this shared frame plus a project-specific lens:

> REVIEW LENS `[N of M]` — `[lens name]`. Target the full source tree in the
> checkout at `[scope path]`, including its current recorded state; this is not
> a diff review. Read complete relevant files and trace at least one concrete
> path from an entry point to the behavior in question. Project laws and known
> behavior: `[ledger]`. Own only `[surface + failure family]`; other reviewers
> own `[forbidden overlap]`. Report only correctness, security, data-loss,
> API-contract, stability, or material design risks. Ground every finding in a
> cited file:line, trigger, and impact. A clean traced scope must return CLEAN;
> a fabricated finding is worse than a miss.
>
> ★ Return the final response in exactly this contract, with no heading or
> prose before `Verdict:`:
>
> `Verdict: CLEAN|FINDINGS|BLOCKED`
>
> `Trace: <entry point -> relevant path -> risky behavior, or why tracing blocked>`
>
> `Blocker: <required only for BLOCKED>`
>
> `- [critical|high|medium|low] <headline> | Evidence: <path:line> | Trigger: <scenario> | Impact: <consequence>`
>
> ★ FINDINGS requires one or more finding lines. CLEAN permits no finding line.
> BLOCKED requires Blocker. Do not emit style or generic best-practice notes.

Give a surface and failure family, not a suspected bug. Let the reviewer trace
the code without answer leakage.

## Verifier — Shared Phase 3

Keep the verifier blind to the reviewer and ask it to test the claim rather
than agree with it:

> Independently check this claim against `[recorded target SHA]`, read-only:
> `[finding]` at `[file:line]`, scenario `[one-line trigger]`. The prior
> analysis may be wrong or may have missed intentional behavior. Return
> `CONFIRMED`, `REFUTED`, or `PARTIAL`, with cited file:line evidence and a
> concrete failure scenario or the reason it cannot occur. Report closely
> related issues separately. Redact secret values. Make no edits or external
> changes.

The controller independently inspects the cited code before assigning a fix.

## Fixer — Mode C, Step C2

> Repair a verified finding group in isolated worktree `[path]`, based on
> `[integration SHA]`. Reconfirm every claim. Refute a wrong claim with evidence
> instead of changing code. Owned files: `[exact list]`. Sibling-owned files:
> `[exact exclusions]`. Authorized scope: `[findings and allowed changes]`.
> Project laws: `[constraints]`. For a behavior-changing bug fix, follow `tdd`
> at a stable public seam: observe the focused test fail for this defect before
> production edits, then make it pass; cite any user-approved exception.
> Implement only the proved scope and run `[permitted local gate]`. Redact secrets
> from evidence. Report per-finding verdict, exact changed paths, test evidence,
> and the strongest proof rung reached. Commit, push, open a PR, or trigger
> remote CI only when the controller explicitly states separate user authority
> for that action.

Same-file and same-subsystem findings belong to one lane. Fixer file sets must
remain disjoint.

## Lane reviewer — Mode C, Step C2

> Review the diff in isolated lane `[path]` against `[base SHA]`, read-only.
> Check that it resolves `[verified findings]` without scope expansion or
> regression and that focused tests exercise the failure. Cite file:line
> evidence. Return critical/high/medium/low findings or CLEAN. Make no edits,
> commits, or external changes.

The controller then inspects the diff and reruns the decisive gate. Every
fallout repair receives a new fixer lane and lane reviewer; none is repaired in
the integration checkout.
