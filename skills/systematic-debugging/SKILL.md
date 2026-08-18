---
name: systematic-debugging
description: Use when encountering any bug, test failure, or unexpected behavior,
  before proposing fixes
---

# Systematic Debugging & Bug Diagnosis

A unified discipline for hard bugs, flaky tests, and performance regressions.

**The Iron Law:** NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST.
Build an automated feedback loop whenever practical. When the environment
prevents one, document the attempted loops, obtain the strongest available
artifact or instrumentation, and state the resulting uncertainty. Symptom
patching and unsupported guesses are failure.

When exploring the codebase, read `CONTEXT.md` (if it exists) to get a clear mental model of the relevant modules, and check ADRs in the area you're touching.

## When to Use

Use for ANY technical issue:
- Test failures and flakiness
- Production and staging bugs
- Unexpected runtime behavior or silent errors
- Performance regressions
- Build and CI failures

**Use this ESPECIALLY when:**
- Under time pressure (emergencies make guessing tempting)
- "Just one quick fix" seems obvious
- You've already tried multiple fixes and they didn't work
- You don't fully understand why the code failed

---

## Step 0: Mandatory Secret Redaction

Before capturing traces, running commands, or displaying logs: **Redact every secret first** — write `<REDACTED>` in its place. Build loops against environment variables so credentials stay in the environment rather than in your outputs. Captured artifacts carry auth headers: quote only the lines that carry the signal.

---

## Phase 1: Build a Tight Automated Feedback Loop

**This is the core of the skill.** A **tight**, deterministic pass/fail signal
that goes red on this bug sharply reduces the hypothesis space. Spend
disproportionate effort here before reading code into a preferred theory.

### 10 Ways to Construct a Loop (Try in order):
1. **Failing test** at whatever seam reaches the bug (unit, integration, or e2e).
2. **Curl / HTTP script** against a running dev server.
3. **CLI invocation** with fixture input, diffing stdout against a known-good snapshot.
4. **Headless browser script** (Playwright / Puppeteer) — asserts on DOM, console, network.
5. **Replay a captured trace** — replay a saved real request/event payload through the code path in isolation.
6. **Throwaway harness** — spin up a minimal subset of the system (one service, mocked external boundaries) exercising the bug path with a single function call.
7. **Property / fuzz loop** — run 1,000 random inputs to reliably catch non-deterministic or edge-case bugs.
8. **Bisection harness** — automate "checkout state X, test, repeat" so you can run `git bisect run`.
9. **Differential loop** — run the same input through old-version vs new-version (or two configs) and diff outputs.
10. **HITL bash script** — if a human must click, drive them with `scripts/hitl-loop.template.sh` so the loop is structured and captured.

### Tighten the Loop
- **Fast:** Make it run in seconds (or sub-second).
- **Deterministic:** 100% pass on working, 100% fail on broken.
- **Isolated:** Independent of external shared state.

### Non-deterministic bugs

Raise the reproduction rate rather than demanding a perfectly clean repro.
Repeat the trigger, pin time and random seeds where possible, add controlled
stress, and measure the failure rate. Record the command and observed rate.

### When a loop is genuinely unavailable

Stop and list what you tried. Ask for access to the reproducing environment, a
redacted capture such as a HAR/log/core dump, or permission for temporary
instrumentation. If the user explicitly accepts a lower-confidence manual
investigation, keep hypotheses labelled and avoid claiming a proven root cause.

---

## Phase 2: Reproduce and Minimize

1. Run the feedback loop. Confirm the failure matches the user's reported symptom exactly.
2. **Minimize:** Strip away non-essential inputs, callers, headers, and configuration one by one until only the load-bearing elements remain. The smaller the reproducer, the smaller the hypothesis space.

---

## Phase 3: Root Cause Tracing

Do not fix where the error throws — trace backward to where bad state was introduced.
1. **Observe the Immediate Error:** What threw or returned bad data?
2. **Trace Backward:** What called this? What passed the invalid argument? Keep tracing backward up the call chain until you reach the original trigger.
3. **Boundary Instrumentation:** In multi-component pipelines, add diagnostic probes at layer boundaries (e.g. API Gateway → Controller → Service → Database) to pinpoint where data corrupted.
4. See [root-cause-tracing.md](root-cause-tracing.md) for backward-tracing patterns.

---

## Phase 4: Hypothesize & Instrument

1. **Generate 3–5 Ranked Hypotheses:** Write them down *before* testing. Formulate each as a falsifiable prediction: *"If X is the root cause, changing Y will make the symptom disappear."*
2. **Targeted Instrumentation:**
   - Add targeted debug logs with unique tags (e.g., `[DEBUG-a4f2]`) so they can be searched and cleanly removed.
   - Change **one variable at a time**.
3. **Condition-Based Waiting (Async Flakes):**
   - Never use arbitrary `setTimeout(1000)` or sleep delays to fix timing bugs.
   - Use explicit condition polling (e.g. `waitFor(() => ...)`). See [condition-based-waiting.md](condition-based-waiting.md).

---

## Phase 5: Implement & Defense-in-Depth

1. **Fix at the Source:** Fix the original trigger identified in Phase 3, not the downstream symptom. Do not bundle opportunistic refactoring into the bug fix.
2. **Select relevant defense layers:**
   - **Layer 1 (Entry):** Reject invalid input at the API / public boundary.
   - **Layer 2 (Business Logic):** Enforce domain invariants and state sanity checks.
   - **Layer 3 (Environment / State Guards):** Protect against unsafe side effects.
   - **Layer 4 (Debug Forensics):** Capture rich context and stack traces before operations for future diagnostics.
   - Apply only layers that address a demonstrated failure path. Record why
     each selected layer is useful; four layers are not a quota.
   - See [defense-in-depth.md](defense-in-depth.md) for implementation patterns.

---

## Phase 6: Verify, Clean Up & Anti-Thrash Rule

1. **Verify:** Run the feedback loop. Verify it turns completely GREEN.
2. **Suite Verification:** Run the broadest relevant suite available and state
   any suite or environment you could not run.
3. **Check Test Pollution:** If tests fail intermittently when run in suite order, use `find-polluter.sh` to find the polluting test.
4. **Clean Up:** Remove all `[DEBUG-...]` logs and temporary harnesses.
5. **The Anti-Thrash Rule:** If you attempt **3 fixes and all fail**, or each
   fix breaks something new, **STOP**. Revisit the evidence and discuss whether
   the architecture or original diagnosis is wrong before another fix.

If the minimized bug cannot be tested at a correct public seam, document that
as an architectural limitation rather than adding a shallow test that gives
false confidence.
