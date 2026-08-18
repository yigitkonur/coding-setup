# run-repo-cleanup

When you finish work on a project, sweep the repo clean: review and merge every live branch and worktree into the main branch locally (no PRs), retire all dangling branches (local and remote), and move non-essential files into a gitignored trash — with a report you can trust on re-run.

**Category:** productivity

## Managed installation

This copy is installed once under the shared `~/.agents/skills` root. Claude
receives a folder-level link; Codex, Antigravity, and Gemini use the shared root
directly. Do not also install the marketplace plugin or another global copy:
duplicate discovery makes invocation and updates ambiguous.
