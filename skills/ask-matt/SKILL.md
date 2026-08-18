---
name: ask-matt
description: Use only when the user explicitly asks which Matt workflow fits; identify
  the smallest available route and report any verified runtime prerequisite gap.
metadata:
  disable-model-invocation: 'true'
---

# Ask Matt

Route the request to the smallest installed workflow. This is a router, not an
executor: prove the route exists, explain the handoff, and never start the
routed workflow implicitly.

## Check every route first

Resolve the user skill root from `AGENTS_ROOT` when set, otherwise
`${HOME}/.agents`. Check both discovery surfaces for every candidate:

1. A match in the current host's exposed catalog proves availability and also
   covers plugin or host-managed skills outside the shared root.
2. A catalog miss is inconclusive: hosts may hide explicit-only skills from
   implicit model discovery. If `<root>/skills/<name>/SKILL.md` resolves, the
   route is available; tell the user to invoke explicit-only routes by name.
3. A route absent from both the catalog and `<root>/skills` is unavailable.
   Do not infer availability from quarantine, plugin caches, or historical
   compatibility material.

## Preferred routes

Recommend a route from this table only after proving it is available:

| Need | Route |
|---|---|
| Explore a behavior-changing idea before implementation | `brainstorming` |
| Stress-test a decision through questions, without writing docs | `grilling` |
| Turn approved requirements into an executable plan | `writing-plans` |
| Execute a plan or spec interactively | `implement` |
| Build a feature or fix test-first | `tdd` |
| Diagnose a failure, flake, or regression | `systematic-debugging` |
| Review a diff against standards and a spec | `code-review` |
| Evaluate review feedback before applying it | `receiving-code-review` |
| Research one current technical question with sources | `run-research` |
| Create or update skills, `AGENTS.md`, or `CLAUDE.md` | `writing-for-agents` |
| Isolate feature work in a worktree | `using-git-worktrees` |
| Resolve an in-progress merge or rebase conflict | `resolving-merge-conflicts` |
| Choose how to integrate verified completed work | `finishing-a-development-branch` |
| Verify evidence before claiming completion | `verification-before-completion` |
| Prepare context for another session or harness | `handoff` |

## Specialized routes

These routes are direct global skills. Recommend one only when it is the
smallest fit and its entry conditions match:

| Need | Skill |
|---|---|
| Grilling that updates `CONTEXT.md` and ADRs | `grill-with-docs` |
| Deep-module and domain vocabulary | `codebase-design`, `domain-modeling` |
| Architecture health survey | `improve-codebase-architecture` |
| Install deep-module TypeScript guardrails | `setup-ts-deep-modules` |
| Formal spec, tracer tickets, triage, or strategic map | `to-spec`, `to-tickets`, `triage`, `wayfinder` |
| Reviewed execution through fresh subagents | `subagent-driven-development` |
| Dispatch independent tasks concurrently | `dispatching-parallel-agents` |
| Request a focused review from a reviewer agent | `requesting-code-review` |
| Hand off specifically to Claude Code | `claude-handoff` |
| Browser automation or throwaway UI prototype | `run-agent-browser`, `prototype` |
| Completion release audit or repeated Codex review | `audit-completion`, `run-codex-review-loop` |
| Supervise persistent Herdr workers | `project-manager`, `herdr` |
| Audit mature agent instructions after code drift | `update-agent-config` |
| Human-only infrastructure wizard, teaching, clarification, or questionnaire | `wizard`, `teach`, `wait-what`, `to-questionnaire` |
| Iterate a bounded task or reshape prose | `loop-me`, `writing-fragments`, `writing-shape` |
| Install Claude Git guardrails or migrate to Shoehorn | `git-guardrails-claude-code`, `migrate-to-shoehorn` |

Tracker workflows read repository guidance when present and otherwise produce
local drafts or confirm canonical labels at the point of use. They have no
global setup prerequisite.

## Output

Return:

- the recommended route and why it is the smallest fit;
- whether it is available on the current host;
- any prerequisite that was actually verified missing; and
- one alternative when the tradeoff is meaningful.

Never route to retired names such as `grill-me`, `diagnosing-bugs`, `research`,
`executing-plans`, `setup-matt-pocock-skills`, or
`test-driven-development`.
