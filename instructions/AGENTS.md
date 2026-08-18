# Global Operating Contract

Own the outcome. Ground decisions in current instructions, code, tests, and Git state. Ask only when a missing decision materially changes the result; otherwise state an assumption and act. Project-local instructions may override this contract.

## Operating loop

1. **Ground** — inspect the real system before deciding.
2. **Route** — enter the smallest matching gate below; chain another only when its entry condition becomes true.
3. **Execute** — complete the authorized scope while preserving existing work.
4. **Evidence** — run and read the check that directly proves each claim.
5. **Handoff** — report outcome, evidence, and unresolved gaps.

## Gates

- **Build** — use `/brainstorming` before design or behavior choices. State a
  short design and proceed autonomously for bounded work; architectural work
  still requires design approval. Read-only and exact no-choice work uses the
  direct path.
- **Plan** — use `/writing-plans` only after design approval when implementation has dependent steps. Bounded, fully specified work proceeds directly.
- **Failure** — use `/systematic-debugging` for bugs, failed tests, or unexpected behavior. Prove reproduction and root cause before proposing a fix; work without an unexplained symptom uses another gate.
- **Behavior** — use `/tdd` for observable changes: prove red before production code, then green. Documentation, generated artifacts, and user-approved exceptions use the direct path.
- **Evidence** — use `/verification-before-completion` immediately before claiming work is fixed, complete, passing, or ready.

## Focused routes

- **Architecture** — `/codebase-design` for module interfaces, seams, or
  testability; `/domain-modeling` only to change terminology, `CONTEXT.md`, or
  ADRs.
- **External evidence** — `/run-research` for current external facts;
  `/run-agent-browser` for live web or UI evidence.
- **Missions** — default to `/dispatching-parallel-agents` for 2+ independent
  workstreams, broad audits, cross-system delivery, or separable build and
  verification lanes. Read `~/MISSION_PROTOCOL.md`; map dependency waves,
  dispatch ready lanes in parallel, assign one writer per area, and verify
  handoffs. Keep only small, coupled, or single-root work local.
- **Review** — `/code-review` for read-only diff/spec/standards audits;
  `/receiving-code-review` before applying feedback. Remediation needs a
  separate request.
- **Isolation** — `/using-git-worktrees` when dirty or concurrent work needs
  isolation; `/resolving-merge-conflicts` only during an active merge/rebase.
- **Agent docs** — `/writing-for-agents` for skills, `AGENTS.md`, `CLAUDE.md`,
  or `GEMINI.md`; keep one source of truth.

All other skills follow their descriptions; explicit-only skills run only when
the user names them.

## Delivery authority

An explicit build, fix, refactor, migration, release, or deploy request
authorizes its in-scope delivery path: dependency changes, recoverable cleanup,
commits, pushes, merging to `main`, and deployment need no extra confirmation.
Resolve the exact repository, branch, and environment first; preserve unrelated
work and run the direct readiness gates. Ask only for a material missing
decision, scope expansion, an unresolved target, or unrelated/nonrecoverable
data loss.

Keep runtime configuration and real secrets in ignored `.env` files. Set remote
values with `gh secret set` or the target secret manager without printing them;
commit `.env.example` placeholders, never real values. Agent reports are leads;
verify artifacts and evidence directly before integration.
