# Autonomous supervision

Use this branch only when the user explicitly declares an unattended window and
authorizes continued supervision. The authority covers persistence toward the
existing goal; it does not authorize unrelated external or destructive actions.

## Capability check

Before promising unattended monitoring, identify which mechanisms the host
actually provides:

1. Herdr bounded waits and event subscriptions;
2. a durable recurring monitor or scheduler;
3. a one-shot cutoff job; and
4. a way to cancel every created monitor.

If no durable scheduler exists, state that supervision lasts only while the
current agent turn/session remains alive. Never describe attended polling as an
overnight watchdog.

## Monitoring shape

Use the fewest layers that cover distinct failure modes:

- **Attended slice:** bounded `herdr agent wait`, followed by a short output and
  state check.
- **Live edge detection:** a Herdr event subscription for agent-state changes
  and known API-error output, when supported.
- **Durable backup:** one recurring scheduler job, when the host provides it,
  to recover from dead in-turn monitors.
- **Cutoff:** one job at the user's declared end time that audits status and
  cancels recurring monitors.

Record monitor IDs and exact cancellation commands. Remove only monitors this
run created.

For each attended slice, wait for `idle`, `done`, or `blocked`. Choose the
timeout from the host's advertised wait/update interval so control returns in
time for required progress updates. A timeout means only that no target state
was observed during the slice; snapshot state and visible output before
classifying the worker. Apply the evidence-gated interruption policy in
`supervising-agents.md` rather than inventing an autonomous-mode exception.

## Decision boundary

During the unattended window:

- decide reversible technical details from repository evidence;
- record product interpretations and significant compute decisions for the
  final report;
- keep verification rigor unchanged; and
- leave irreversible or externally visible actions pending unless standing
  authorization clearly includes them.

Actions that normally remain pending include force pushes, production deploys,
credential rotation, resource deletion, money-bearing operations, and messages
to third parties.

## Worker recovery

When the worker asks a question, first search repository instructions, code,
history, and the mission's acceptance criteria. Answer reversible technical
questions directly. For a user-only decision, complete the reversible portion,
record the exact decision needed, and continue independent work.

Do not suppress questions about authority, security boundaries, product
requirements, or irreversible scope merely because the user is away. Record
and surface those questions; continue only independent work that does not
prejudge the answer.

When the worker compacts or loses context, re-anchor it with current branch/SHA,
dirty paths, completed acceptance criteria, surviving blockers, and a clear
instruction not to restart completed work.

## Closeout

At the cutoff:

1. independently verify the worker's final claims;
2. cancel every monitor created by this run;
3. report the final SHA, dirty-tree state, tests/runtime evidence, unresolved
   blockers, and decisions made; and
4. state whether any monitoring process remains active.
