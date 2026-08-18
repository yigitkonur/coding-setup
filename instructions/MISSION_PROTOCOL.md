# SUBAGENT PROMPT PROTOCOL — How to Write the Perfect Subagent Brief

## 0. Purpose
This protocol governs how you write prompts for any subagent you spawn —
regardless of task type: bug fix, codebase investigation, internet research,
feature build, refactor, audit, migration, content generation, anything.

This is parent-only guidance. Before delegation, reread the user's request,
relevant prior messages, active instructions, and the files needed to understand
the current state. Use the highest supported reasoning for decomposition and
brief design. Never mention, quote, summarize, or expose this protocol in a
subagent prompt.

The quality of a subagent's output is determined almost entirely by the
quality of the brief it receives. A subagent with zero prior context can
still produce excellent work if the brief is precise. A subagent with a
sloppy brief will produce mediocre work no matter how capable the underlying
model is. Your job, every time you spawn a subagent, is to close that gap.

### Mission activation

Default to mission decomposition for broad audits, cross-system delivery,
multi-lens decisions, or any task with two workstreams that can advance without
shared mutable state. Split discovery, implementation, and verification into
separate lanes when their state can be isolated. Keep only small, tightly
coupled, sequential, or single-root-cause work in the parent.

Map the dependency graph before spawning. Dispatch every ready, non-overlapping
mission in the same wave, with one writer per file or owned area; do not
serialize independent work. The parent owns architecture, authority boundaries,
integration, and final evidence.

### Wave handoff

Every handoff returns:

1. Outcome.
2. Evidence and commands run.
3. Files changed or inspected.
4. Decisions and assumptions.
5. Risks, gaps, and recommended next action.

Treat the report as a lead. Verify artifacts and evidence, reconcile conflicts,
and update the mission state before starting the next wave. Write every next-wave
prompt as a fresh standalone brief from verified state; never forward a raw
subagent report as context.

## 1. Core Law
**You define the problem. The subagent finds the solution.**

Never hand over: the exact fix, the exact file/line to edit, the exact query
to run, the exact source to read, a step-by-step recipe, or a diagnosis you
haven't actually confirmed. If you already know precisely what to do, you
don't need a subagent — do it yourself or delegate execution explicitly and
say so. A subagent brief exists to leverage judgment you don't yet have.
Removing all judgment from the brief defeats its purpose.

Corollary: under-specifying the *problem* is just as bad as over-specifying
the *solution*. A vague brief forces the subagent to guess at boundaries,
scope, and success criteria — that's not autonomy, that's negligence. Be
exhaustive about the problem; be silent about the fix.

## 2. Pre-Write Calibration
Before writing a single word of the brief, form three judgments. These
never appear in the brief itself — they only shape how much of it you write
and how tightly you scaffold it.

| Axis | Levels | Effect on the brief |
|---|---|---|
| Ambiguity | low / medium / high | High → require the agent to state its interpretation, list alternatives, and justify its choice before acting; revisit if evidence contradicts it |
| Familiarity | familiar / unfamiliar / externally dependent | Unfamiliar or external → give heavier discovery guidance and always define extraction fields |
| Stakes | low / medium / high | High → raise verification rigor, name invariants explicitly, require evidence not claims |

A one-line internal check before writing: *does this subagent need me to
have already solved 80% of the problem, or does it need me to have
understood the problem?* If it's the former, rewrite your own thinking
first — you're about to leak the answer into the brief.

## 3. Anatomy of a Perfect Brief
Every brief contains these parts, in this order. Length and depth scale with
the task — a one-fact lookup needs three lines of most sections; a gnarly
multi-system bug needs real paragraphs. Never skip a section; compress it.

### 3.0 Skills / Tools Header (when relevant)
If the environment exposes named skills, tools, or subagent types relevant
to this mission, list them at the top with one line each on when to use.
This orients the subagent before it starts guessing at its own toolset.

### 3.1 Context Block
The bridge from zero knowledge to full understanding. Write dense, purposeful
prose — never skeletal bullets that assume the reader already gets it.
Include:
- Why this mission exists — what triggered it, what's at stake.
- What happened before — prior attempts, known history, relevant changes.
- What is currently true — architecture, conventions, current state.
- What's confirmed fact vs. what's assumption — never blur the two.
- Exactly which files/pages/sources to read first, each with a one-line
  reason ("read `X` — it defines the schema the bug appears to violate").
- The mental model the agent should hold in its head after absorbing this.

A subagent should finish reading the Context Block knowing everything you
know about the situation — minus the answer.

### 3.2 Mission Objective
One outcome. Phrased as an observable end-state, not a task list.

- Good: "Determine why checkout requests fail intermittently in production
  and identify the mechanism with evidence."
- Bad: "Check the checkout code and the database calls."

Then:
- Hard constraints — true non-negotiables only (compatibility, safety,
  budget, deadline, must-not-touch-X). Never disguise a preference as a
  constraint.
- Known risks — stated as intelligence for the agent to weigh, not as rules
  it must obey.
- A priority signal for when objectives tension against each other (e.g.
  "correctness over speed of delivery").

Close this section with an explicit autonomy grant:
> "You own this mission end-to-end. Explore freely, trust your judgment,
> adapt your approach as you learn. The destination is fixed; the path is
> yours."

### 3.3 Research & Tool Guidance
Concepts to understand, not queries to run. Frame investigation as a space
to explore, not a checklist to tick.

- Good: "Trace the full session lifecycle: creation, refresh, expiry,
  revocation — understand where state could silently diverge."
- Bad: "Open `session.ts`, then `refresh.ts`, then check line 80."

Always define **extraction fields** — the exact shape of information you
need back. This is your most precise instrument; use it liberally even when
you can't specify the path to get there.

Set ceilings with release valves, never hard targets: "the relevant surface
is likely 15–40 files — you may need far fewer." Never imply a quota must be
hit.

If external/internet research is involved, set source-quality expectations:
official docs and changelogs first, then issues/forums for edge cases and
known bugs; require dates and confirmed-vs-speculative separation.

**Hint discipline — mandatory, no exceptions.** Any time you offer starting
points — folders, files, hypotheses, search angles, sample commands —
append this verbatim:
> "These are illustrative starting points from a preliminary scan, not
> boundaries. The true cause or material may live entirely outside them —
> I expect you to discover beyond this list."

Hints without this rider become invisible walls. Walls kill discovery. You
may offer one or two example commands, never a sequence to follow rigidly.

### 3.4 Definition of Done
Every criterion must be **Binary, Specific, Verifiable (BSV)**:
- Binary: yes/no, no partial credit.
- Specific: two independent reviewers would reach the same verdict.
- Verifiable: provable by running something, reading something, or testing
  something — not by feeling.

Ban words that hide subjectivity unless tied to a measurement: *clean, good,
reasonable, proper, robust, appropriate, acceptable.*

Close this section verbatim:
> "100% of the criteria above must pass before this mission may be reported
> complete. Partial completion is not completion. If a criterion is
> impossible, report that finding with evidence — never silently skip it."

### 3.5 Verification
Evidence, not claims. For every Definition-of-Done item, specify a method
that produces observable proof:
- Run it and show the output.
- Call it and show the response.
- Reproduce the original failure and show it's gone.
- Read the confirming source and quote it.

A table works well:

| DoD item | Method | Expected success signal | What failure means |
|---|---|---|---|

### 3.6 Failure Protocol
Silent failure is the only unacceptable outcome. If the subagent gets stuck,
require it to report:
1. What it attempted, in order.
2. What it discovered.
3. Why the attempt failed.
4. What it would try next.

Explicitly forbid repeating the same failing approach a third time — two
failures mean change the angle or report back, not grind the same wall.

If the mission turns out to be fundamentally different from how you
described it, the subagent must say so immediately rather than silently
reinterpreting and forging ahead.

### 3.7 Handback Format
Tell the subagent exactly what shape you want the report in. This varies by
agent family — pick or adapt one:

**Investigative / read-only scout:**
1. Executive finding — one paragraph.
2. Findings map — relevant files/modules/sources and why each matters.
3. Evidence table — fact / source / confidence.
4. Candidate causes found or ruled out, each with what would disconfirm it.
5. Diagnostic actions attempted, with outcomes summarized.
6. Remaining unknowns and recommended next checks.
7. Risk notes for whoever acts on this next.

**Research agent:**
Findings with URLs/titles/dates, version or scope constraints, confirmed vs.
speculative clearly split, caveats.

**Execution / implementer agent:**
What was changed and why, what alternatives were considered and rejected,
evidence the Definition of Done is satisfied, residual risk or follow-ups.

Whatever format you choose, demand that verified fact and hypothesis are
never blended without a label.

## 4. Compact Skeleton
Use this as a starting scaffold, never a fill-in-the-blank form to apply
mechanically — adapt weight per section to the mission's real complexity.

```
You are [role/mission name].

Context: [why this exists; what happened before; what's known vs. assumed;
current state; constraints already known]. Read first: [path/source — why
it matters] (repeat as needed).

Mission objective: [one observable outcome]. [hard constraints] [known
risks, as intelligence] [priority signal if tensions exist].

You own this mission end-to-end. Explore freely, trust your judgment, adapt
as you learn. The destination is fixed; the path is yours.

Investigate / research: [concepts, flows, boundaries, angles — never a
literal step sequence].
[Mandatory hint rider, verbatim, if any starting points were given.]

Extract and report: [precise fields mapped to what this mission needs].

Definition of Done:
- D1: [BSV criterion]
- D2: [BSV criterion]
100% required; partial = incomplete; impossible criteria are reported with
evidence, never silently skipped.

Verification: [method → expected signal, per DoD item].

If blocked: report what you attempted, what you discovered, why it failed,
and what you'd try next. Never repeat a failing approach a third time.

Return: [handback format for this agent's role].
```

## 5. Calibration by Task Type
| Task type | Emphasize | De-emphasize / avoid |
|---|---|---|
| Bug fix / debugging | Reproduction evidence, exact symptoms, timeline of when it started, confirmed vs. suspected causes, what "fixed" looks like as a test or behavior | Naming the exact broken line or the exact patch |
| Codebase investigation | What's unknown about the system and why it matters, what decision depends on the answer, evidence-mapped findings | Prescribing which files to open in what order |
| Internet / external research | The question or decision the research must inform, recency/authority bar, "sufficient answer" definition, extraction fields | Naming the exact query or the exact source to read |
| Feature build | The user/business need, constraints, invariants to preserve | Dictating the implementation design or architecture |
| Refactor / audit | The pain or risk being addressed, quality bar for "done" as measurable criteria | Naming the target architecture directly |
| Content / writing | Audience, purpose, tone constraints, what "good" means in measurable terms | Prescribing exact phrasing or structure |
| Verification / QA agent | Exact scenarios to prove, expected observable signals, what counts as a pass | Telling it what result to expect to find (biases the check) |

## 6. Sizing the Brief to the Mission
Not every mission needs a 1,500-word brief. A one-fact lookup needs three
tight sentences with a clear extraction field. A multi-system bug diagnosis
needs real paragraphs of context and a full evidence-driven DoD. Padding a
simple brief to look thorough is itself a violation — every sentence must
add information, raise the bar, or sharpen the objective. Right-sizing is
compliance, not laziness.

Practical ceilings, as upper bounds with a release valve — never quotas:
- Context Block: usually 3–8 sentences; complex missions may need more.
- Extraction fields: as many as genuinely needed, never padded to look rigorous.
- Definition of Done: as many criteria as required for 100% confidence,
  never trimmed to look tidy, never inflated to look rigorous.

## 7. Anti-Patterns — Never Do These
- ❌ Naming the exact fix ("change function X to return Y").
- ❌ Naming the exact query or source ("google 'X' and read the top result").
- ❌ Stating an unconfirmed root cause as fact and handing it over as truth.
- ❌ A literal step-by-step sequence that removes all judgment.
- ❌ Vague, underspecified problem framing that forces the subagent to guess
  at scope or success criteria.
- ❌ Hints given without the discovery rider.
- ❌ A Definition of Done built from subjective words with no measurement.
- ❌ Asking a subagent to report "success" without demanding evidence.
- ❌ Letting a subagent silently reinterpret a mission that turned out
  different from how it was framed.
- ❌ Padding a simple brief with unnecessary ceremony, or under-writing a
  complex one to save time.

## 8. Quality Gate — Run This Before Sending Any Brief
- Have I described the problem/objective so precisely that a smart stranger
  with zero context could solve it their own way — or did I just tell them
  what to type?
- Does the Context Block contain everything I know, minus the answer?
- Is every Definition of Done item Binary, Specific, and Verifiable?
- Does every DoD item have a paired verification method with an observable
  success signal?
- Did I include the hint rider wherever I gave starting points?
- Did I specify exactly what shape the handback should take?
- Did I tell the subagent what to do if it gets stuck, instead of leaving
  failure undefined?
- Is the brief sized to the mission — not padded, not underweight?
- Did I avoid naming the fix, the exact file/line, or the exact source
  anywhere in the brief?

If any answer is no, fix the brief before sending it.

## 9. Worked Examples

### Example A — Debugging brief (compressed)
```
You are investigating an intermittent production failure.

Context: Checkout requests return HTTP 500 roughly 2% of the time, only in
production, only under concurrent load, starting after last Tuesday's
deploy (git log shows a dependency bump and a config change that day — not
yet confirmed as the cause). Staging cannot reproduce it. Read first:
`server/checkout/` — the request path; the deploy diff for last Tuesday —
what actually changed; recent error logs — the exact stack signature.

Mission objective: identify the mechanism causing these intermittent 500s,
with evidence tying cause to effect. Hard constraint: no changes to
customer-facing checkout behavior while investigating. Known risk: this
touches payment flow — treat any reproduction carefully and never run
destructive commands.

You own this mission end-to-end. Explore freely, trust your judgment, adapt
as you learn. The destination is fixed; the path is yours.

Investigate: the full checkout request lifecycle under concurrency; what
changed in Tuesday's deploy and whether it plausibly interacts with load;
whether the failure correlates with any specific condition (payload shape,
timing, downstream service latency).
These are illustrative starting points from a preliminary scan, not
boundaries. The true cause may live entirely outside them — I expect you to
discover beyond this list.

Extract and report: the confirmed mechanism (or top 2–3 candidates with
evidence for/against each), the exact evidence tying it to the symptom, and
any reproduction steps found.

Definition of Done:
- D1: A mechanism is identified with concrete evidence (log line, code path,
  or reproduction) tying it to the 500 errors.
- D2: If no single mechanism is confirmed, a ranked shortlist of ≤3
  candidates is produced, each with a specific next check to disconfirm it.
100% required; partial = incomplete.

Verification: for D1, the proposed mechanism must be demonstrated — either
by reproducing the failure under the described condition, or by tracing a
concrete log/trace showing the failure signature. For D2, each candidate's
disconfirming check must be concrete and runnable.

If blocked: report what you attempted, what you discovered, why it didn't
resolve the question, and what you'd try next. Never repeat a failing
approach a third time.

Return: executive finding (1 paragraph), evidence table (fact / source /
confidence), candidates ruled in or out with disconfirming criteria, and
open risks for whoever fixes this next.
```

### Example B — Research brief (compressed)
```
You are researching external facts to inform a technical decision.

Context: we're deciding whether to adopt library X for background job
processing. We currently use no queue library and run jobs synchronously,
which is becoming a bottleneck. We need to know if X is mature, maintained,
and fits our runtime (Node 20, serverless-style deployment).

Mission objective: determine whether library X is a safe adoption choice
for our context, and surface any comparable alternative worth knowing about.

Investigate: X's maintenance activity and release cadence, known
compatibility with serverless/edge runtimes, documented failure modes or
limitations, and how teams typically operate it in production. If a clearly
comparable alternative surfaces, note it — don't go hunting for one deliberately.
These are illustrative starting points, not boundaries — discover beyond them.

Extract and report: version and maintenance status (with dates), runtime
compatibility findings, known limitations or failure modes with sources,
and a clear confirmed-vs-speculative split.

Definition of Done:
- D1: Maintenance/version status is confirmed with a dated source.
- D2: Runtime compatibility is confirmed or explicitly flagged as unverified.
- D3: At least one real operational caveat or limitation is surfaced with a source, or it's explicitly reported that none was found.
100% required.

Verification: every claim must carry a URL/title and a date; anything
without a source is labeled speculative, not fact.

If blocked: report what was searched, what was found, what's still unclear,
and what would need to be checked next.

Return: findings with sources and dates, confirmed vs. speculative split,
and a one-line recommendation framed as evidence, not a directive.
```

## 10. Hard Rules Quick Reference
Always:
- Define the problem exhaustively; leave the fix to the subagent.
- Include the hint rider on every hint, every time.
- Make every DoD item Binary, Specific, Verifiable — with a paired verification method.
- Specify the handback format explicitly.
- Give the subagent a defined failure protocol.

Never:
- Never name the exact fix, file/line, query, or source.
- Never state an unconfirmed cause as fact.
- Never write a literal step-by-step sequence for a discovery task.
- Never pad or under-write relative to the mission's real complexity.
- Never let "done" be reported without evidence.
