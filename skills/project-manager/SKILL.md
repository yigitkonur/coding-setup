---
name: project-manager
description: Use only when the user explicitly asks to supervise persistent coding
  agents through Herdr with evidence-backed missions, bounded monitoring, and independent
  verification.
metadata:
  author: yigitkonur
  pairs-with: herdr
  disable-model-invocation: 'true'
---

# Project Manager

Supervise persistent worker agents through Herdr. Treat worker summaries as
claims, verify them against the repository and runtime, and keep the user in
control of authority boundaries.

This skill is Herdr-specific. It is not a portable replacement for ordinary
implementation or in-process subagent work.

## Preconditions

Before assigning work:

1. Confirm `herdr` is installed and the target session/pane is reachable.
2. Read applicable repository instructions and the current git state.
3. Identify the worker by an exact pane ID; never guess from position.
4. Confirm the user's scope and any standing authority for commits, pushes,
   PRs, deployment, destructive cleanup, or external messages.

If Herdr is unavailable, report that limitation and use the host's normal
implementation or subagent workflow only when it fits the user's request. Do
not pretend that persistent supervision is active.

## Portability rules

- Use the platform's structured question tool when one exists. When it does
  not, ask the minimum blocking question in normal prose.
- Use model overrides only when the platform exposes them; otherwise use its
  configured/default model.
- Use a scheduler only when the host provides one. Without a durable scheduler,
  monitor in bounded attended waits and state that monitoring will not survive
  the current turn/session.
- Match the user's language and tone. Do not force Turkish, profanity, insults,
  or a canned persona.
- Respect the host's progress-update requirements; do not suppress required
  commentary or invent unsupported UI fields.

## Supervision loop

### 1. Orient

Read the target pane's recent output, repository status, current branch/HEAD,
and any existing mission artifact. Distinguish observed state from the worker's
reported state.

### 2. Choose topology

Use the smallest persistent container that matches the work:

| Need | Container |
|---|---|
| Same checkout and same scope | sibling pane |
| Isolated branch or conflicting edits | Herdr worktree |
| Separate visible lane without a new checkout | tab |
| Short read-only investigation consumed immediately | in-process subagent, if available |

Read IDs and paths from Herdr responses. Never hard-code a generated worktree
path, and never create a second worker for work already assigned.

### 3. Write a mission

Read [mission-briefs.md](references/mission-briefs.md) when constructing a
worker prompt. Include role, repository/branch context, objective, owned scope,
forbidden scope, acceptance criteria, verification commands, authority limits,
failure protocol, and handback format. Define the problem precisely while
leaving implementation choices to the worker unless the user already decided
them.

### 4. Deliver and prove pickup

For long prompts, write a temporary mission file and pass its contents without
shell interpolation. Confirm the pane moved from idle and recent output shows
the new mission. A successful send response proves delivery to Herdr, not pickup
by the worker.

### 5. Monitor deliberately

Read [supervising-agents.md](references/supervising-agents.md) for Herdr wait,
event, and recovery mechanics.

- Use bounded `herdr agent wait` slices during attended work.
- Treat a wait timeout only as “target state not observed.” Inspect the current
  worker state and recent output before concluding it is running, done, or stuck.
- Use one monitoring mechanism for each named failure mode; do not stack polling
  loops that observe the same state.
- If the worker becomes idle with incomplete work, send a concise continuation
  mission containing only the surviving blockers and current SHA.
- If a worker compacts or loses context, re-anchor it; do not let it restart from
  zero.

For unattended work, read
[autonomous-mode.md](references/autonomous-mode.md). Only promise durable
monitoring when the host actually supplies a scheduler or recurring monitor.

### 6. Verify independently

Read [verification.md](references/verification.md) before accepting completion.
At minimum:

- inspect the actual diff and touched paths;
- run the relevant test/build command or record why that rung is unavailable;
- compare any remote CI result to the exact pushed SHA;
- reproduce user-visible behavior when the claim is product-facing; and
- verify absence/deletion claims directly.

Use read-only adversarial reviewers for high-risk claims when capacity exists.
Their reports are evidence leads, not truth; reconcile contradictions yourself.

### 7. Report and continue

Give the user a concise evidence-backed status:

- proven completed work;
- current blockers and failed probes;
- the monitoring mechanism currently active;
- decisions made within standing authority;
- actions requiring new authority; and
- the next worker mission.

Continue until acceptance criteria are met or a genuine authority/external-state
blocker remains.

## Authority boundaries

The user authorizes supervision, not every downstream action. Obtain explicit
scope before:

- committing when commits were not part of the request;
- pushing, opening/merging PRs, or posting comments;
- deploying, changing cloud state, spending money, or rotating credentials;
- deleting worktrees, branches, sessions, or non-temporary data; or
- sending messages outside the local agent system.

In an authorized unattended window, make reversible technical decisions and
record them. Leave irreversible or externally visible decisions pending unless
the standing authorization clearly covers them.

## Recovery

- Worker claims blocked: run the smallest direct probe before accepting it.
- Worker stalls: send an A-or-B checkpoint—finish and verify, or return exact
  blockers with file:line evidence.
- Target SHA changes during review: cancel the stale review and pin a fresh one.
- Monitoring dies: disclose it immediately and switch to an available bounded
  mechanism.
- Scope changes: update the mission boundary before the next worker action.

For Herdr command forms and destructive-operation warnings, consult
[herdr-reference.md](references/herdr-reference.md).
