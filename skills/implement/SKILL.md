---
name: implement
description: Use only when the user explicitly asks to implement an approved spec,
  plan, or set of tickets.
metadata:
  argument-hint: Path or description of the approved work
  disable-model-invocation: 'true'
---

# Implement Approved Work

Execute an approved spec, plan, or ticket set in the current session. Review
the input before editing, keep task state visible, verify every completed item,
and leave integration choices to the user.

## 1. Load and challenge the input

1. Read the complete spec, plan, tickets, and any repository instructions they
   reference.
2. Confirm the requested scope and record the starting revision or worktree
   state.
3. Check that the plan is internally consistent, testable, and compatible with
   the current codebase. Raise a material gap before implementation; resolve
   minor details from repository evidence.
4. If the work needs isolation, use `using-git-worktrees` before editing. Never
   start feature work on a protected branch without explicit approval.

Completion criterion: the input is understood, the baseline is recorded, and
no unresolved gap can invalidate the implementation approach.

## 2. Create task state

Turn the approved work into ordered, checkable tasks. Preserve dependencies and
requirements from the source rather than inventing a second plan. Mark at most
one task in progress.

Completion criterion: every requirement maps to a task or to an explicit
non-code verification item.

## 3. Execute one vertical slice at a time

For each task:

1. Mark it in progress.
2. For observable behavior changes, use `tdd`: prove the test red, implement
   the minimum change, and prove it green.
3. Follow existing repository conventions and keep unrelated refactoring out
   of the slice.
4. Run the task's narrow verification and read the complete result.
5. Mark the task complete only when its completion criterion has evidence.

Run typechecking or equivalent static checks at useful checkpoints rather than
waiting until the end. A failed verification keeps the task in progress.

## 4. Stop conditions

Pause and report evidence when:

- a requirement is ambiguous in a way that changes public behavior;
- a required dependency, credential, environment, or permission is missing;
- the baseline is already failing and the plan does not address it;
- repeated fixes point to a different root cause or architecture;
- continuing would require a commit, push, publication, deletion, or external
  mutation outside the user's authorized scope.

## 5. Review and finish

1. Re-read the source requirements and account for each one.
2. Run the appropriate full verification suite and inspect the final diff.
3. Use `code-review` against the recorded fixed point when a review is useful.
4. Report completed, partial, and blocked items separately with command
   evidence.
5. Use `finishing-a-development-branch` only when the user asks how to
   integrate the verified branch.

Do not commit or push merely because the plan contains a generic checkpoint.
Commit only when the user requested it or the approved workflow explicitly
authorizes it.
