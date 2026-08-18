# audit-agents-md.sh

Read-only audit for AGENTS-first repository instruction surfaces.

## Usage

```bash
skill_dir=/absolute/path/to/update-agent-config
sh "$skill_dir/scripts/audit-agents-md.sh" [repo-root]
```

Run it during the initial audit before editing existing instruction files. It
defaults to the current directory. The selected directory must be the root of
a Git worktree; non-Git directories and Git subdirectories are rejected so a
collection of sibling repositories cannot be mistaken for one repository.

## Reports

- root and nested `AGENTS.md`
- root and nested `CLAUDE.md`
- whether `CLAUDE.md` files are symlinks, wrappers, or independent files
- root and nested `REVIEW.md`
- common native-surface files under `.claude/`, `.cursor/`,
  `.github/instructions/`, and `.greptile/`, plus `GEMINI.md`,
  `.cursorrules`, Copilot's root instruction file, and `greptile.json`
- line counts for every discovered instruction and native-surface file
- **folder coverage map**: every directory (depth ≤ 2) containing a configured
  source type, with recursive source-file count, source LOC, and its own
  `AGENTS.md` status + line count — a gap-candidate input, not an exhaustive
  definition of operational code.
  Source counting prunes dot-directories, dependency dirs (`node_modules`, venvs, `vendor`,
  `Pods`), and build output (`dist`, `build`, `out`, `target`, `coverage`, `DerivedData`), and
  matches common programming and shell source extensions plus extensionless
  executable scripts. A folder showing `—` is a gap *candidate*, not a mandate
  — the skill's invariant-density test decides. Manually add a candidate when
  an uncounted operational file type carries real local invariants.
- likely stale duplicate source-of-truth risks

Wrapper detection treats symlinks, direct `@AGENTS.md` wrappers, and very small files that point to `AGENTS.md` as companions. Larger files that mention `AGENTS.md` are still reported as independent so they can be inspected for drift.

## Safety

The script does not write files, delete files, change git state, or follow any
workflow beyond filesystem inspection. Root validation happens before the
filesystem scan; a validation error produces no partial audit report.
