# check-task-status.sh

Deterministic checker for markdown audit tables and completion reports produced by `audit-completion`.

## Usage

```bash
bash scripts/check-task-status.sh audit.md
bash scripts/check-task-status.sh completion-report.md
```

Run it from the skill directory (`skills/audit-completion/skills/audit-completion/`) or pass the script path explicitly from elsewhere.

## Input

The script scans markdown tables with either shape:

```markdown
| # | Task | Status | Evidence | Blocking? | Action Required |
|---|------|--------|----------|-----------|-----------------|
```

```markdown
| # | Task | Started | Ended | Evidence |
|---|------|---------|-------|----------|
```

It ignores other markdown tables.

## Output

The report includes:

- count per audit `Status` or completion `Ended` status
- invented / unknown statuses
- audit rows with non-`Implemented` status and missing `Action Required`
- completion-report rows whose `Ended` value is not audit-terminal

`Blocked — unresolvable` is accepted only as the exact audit-terminal `Ended`
qualifier for base status `Blocked`, not as a 23rd Phase 1 status. Its Evidence
cell must contain `Dependency:`, `Next step:`, and `Owner:`. Keep `Superseded`
exact in status cells and put the canonical-row reference in Evidence.

## Exit Codes

| Code | Meaning |
|---|---|
| `0` | No unknown statuses, no missing audit actions, and no non-audit-terminal completion endings |
| `1` | At least one table integrity failure was found |
| `2` | Usage error, missing file, or no audit/completion table found |
