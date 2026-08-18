---
name: tdd
description: Use before implementing a feature or bug fix that changes observable
  behavior. Enforce a failing test before production code at a stable public seam,
  unless the user approves a documented exception.
---

# Test-Driven Development (TDD)

TDD is the red → green loop executed at agreed architectural boundaries. This skill unifies the deep-module design of structural testing with the unyielding iron discipline of behavioral verification.

When exploring the codebase, read `CONTEXT.md` (if it exists) so test names and interface vocabulary match the project's domain language, and respect ADRs in the area you're touching.

## The Iron Law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST AT PRE-AGREED SEAMS
```

Write code before the test? **Delete it.** Start over.

**No exceptions:**
- Don't keep it as "reference"
- Don't "adapt" it while writing tests
- Don't look at it
- Delete means delete. Implement fresh from tests. Period.

**Exceptions (ask your human partner first):**
- Throwaway prototypes (labeled as such)
- Pure boilerplate / auto-generated code
- Static configuration files

Thinking "skip TDD just this once"? Stop. That's rationalization.

## What a Good Test Is

Tests verify behavior through public interfaces, not implementation details. Code can change entirely; tests shouldn't. A good test reads like a specification — "user can checkout with valid cart" tells you exactly what capability exists — and survives refactors because it doesn't care about internal structure.

See [tests.md](tests.md) for examples and [mocking.md](mocking.md) for mocking guidelines.

| Quality | Good | Bad |
|---------|------|-----|
| **Minimal** | One thing. "and" in name? Split it. | `test('validates email and domain and whitespace')` |
| **Clear** | Name describes behavior | `test('test1')` |
| **Shows intent** | Demonstrates desired API | Obscures what code should do |
| **Real code** | Real collaborators where possible | Mocks for everything |
| **Runtime verification** | Asserts on actual runtime values | Asserts only TypeScript types compile |

## Seams — Where Tests Go

A **seam** is the public boundary you test at: the interface where you observe behavior without reaching inside. Tests live at seams, never against internal implementation details.

Identify the seams before writing tests. When the spec, existing public API,
and neighboring tests already establish the seam, state it and proceed. Ask the
user only when choosing the seam changes the public interface, compatibility,
or material scope.

When the interface itself is in question, reason about module depth,
information hiding, adapters, and locality. Consult `codebase-design` when the
seam choice has architectural consequences.

## The Loop: Red → Green → (Review)

Work in **vertical slices** (tracer bullets): one seam, one failing test, one minimal implementation, one verified checkpoint. Avoid *horizontal slicing* (writing all tests before any implementation).

### 1. RED — Write Failing Test (At a Seam)
Write one minimal test showing what should happen through the public interface.
- Name the production change that would make the test fail before writing it.
- **Verify RED:** Run the test. Watch it fail. It MUST fail because the feature is missing or broken, not due to a syntax error or typo.
- **Red Flag: Test passes immediately?** If the test passes before writing code, STOP. Either the behavior already exists, or your test is tautological/testing the wrong thing. Fix the test or delete it.

### 2. GREEN — Minimal Code
Write the simplest code to pass the test.
- Don't add speculative features, don't anticipate future tests, don't over-engineer.
- **Verify GREEN:** Run the test suite. Watch it pass. Ensure all existing tests remain green.

### 3. REFACTOR — Clean Up vs Review
- **Micro-refactoring:** Permitted in the red-green loop to keep things green (removing duplication, improving local names, extracting simple helpers). Keep tests green. Don't alter seams or add behavior.
- **Structural refactoring:** Not part of the loop. Wide architectural changes belong to the review stage (see the `code-review` skill).

## Anti-Patterns & Rationalizations

### Structural Anti-Patterns
- **Implementation-coupled** — mocks internal collaborators, tests private methods, or verifies through a side channel (querying the database instead of using the interface). The tell: the test breaks when you refactor but behavior hasn't changed.
- **Tautological** — the assertion recomputes the expected value the way the code does (`expect(add(a, b)).toBe(a + b)`, a snapshot derived by hand the same way, a constant asserted equal to itself), so it passes by construction and can never disagree with the code. Expected values must come from an independent source of truth — a known-good literal, a worked example, the spec.
- **Horizontal slicing** — writing all tests first, then all implementation. Bulk tests verify _imagined_ behavior: you test the _shape_ of things rather than user-facing behavior, the tests go insensitive to real changes, and you commit to test structure before understanding the implementation. Work in **vertical slices** instead.
- **Mocking over real code** — mocking business logic or pure functions instead of executing them. Only mock at the true system boundaries: network, database, filesystem, non-deterministic time.

### Psychological Anti-Patterns (Rationalizations)
| Excuse | Reality |
|--------|---------|
| "Too simple to test" | Simple code breaks. Test takes 30 seconds. |
| "I'll test after" | Tests written after pass immediately — which proves nothing. They may test the wrong thing, test the implementation instead of the behavior, or miss the edge case you forgot. You never watched it fail, so you never proved it can catch the bug. |
| "Tests after achieve same goals" | Tests-after answer "what does this do?"; tests-first answer "what should this do?" Tests written after are biased by the code you already wrote. |
| "Already manually tested" | Manual testing is ad-hoc: no record of what you covered, no way to re-run it when the code changes. Automated tests run the same way every time. |
| "Deleting X hours is wasteful" | Sunk cost fallacy — keeping code you can't trust is the waste. |
| "Need to explore first" | Fine. Throw away exploration, start with TDD. |
| "Keep as reference" | You'll adapt it. That's testing after. Delete means delete. |

## Verification Checklist

Before marking work complete:
- [ ] Every new capability/fix has a test at an established or explicitly agreed public seam
- [ ] Watched each test fail before implementing
- [ ] Wrote minimal code to pass each test
- [ ] All tests in the suite pass
- [ ] Tests use real code (mocks only at true external boundaries)
- [ ] Assertions verify observable behavior, not internal method calls

Can't check all boxes? You skipped TDD. Start over.
