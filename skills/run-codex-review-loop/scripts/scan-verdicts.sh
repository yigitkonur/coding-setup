#!/usr/bin/env bash
# Validate and summarize final-message artifacts from run-codex-review-loop.
# Usage: scan-verdicts.sh <final.md|directory> [...]

set -u
set -o pipefail

files=()
for arg in "$@"; do
  if [ -d "$arg" ]; then
    while IFS= read -r -d '' file; do
      files+=("$file")
    done < <(find "$arg" -maxdepth 1 -type f -name '*.final.md' -print0 2>/dev/null)
  elif [ -f "$arg" ]; then
    files+=("$arg")
  fi
done

if [ "${#files[@]}" -eq 0 ]; then
  echo "usage: scan-verdicts.sh <final.md|directory> [...]" >&2
  exit 2
fi

finding_pattern='^- \[(critical|high|medium|low)\] [^|]+ \| Evidence: .+:[0-9]+ \| Trigger: .+ \| Impact: .+$'
invalid=0

echo "=== REVIEW ARTIFACTS ==="
for file in "${files[@]}"; do
  first_nonempty="$(awk 'NF { print; exit }' "$file")"
  verdict_count="$(grep -Ec '^Verdict: (CLEAN|FINDINGS|BLOCKED)$' "$file" 2>/dev/null)"
  trace_count="$(grep -Ec '^Trace: .+' "$file" 2>/dev/null)"
  blocker_count="$(grep -Ec '^Blocker: .+' "$file" 2>/dev/null)"
  finding_count="$(grep -Ec "$finding_pattern" "$file" 2>/dev/null)"
  finding_like_count="$(grep -Ec '^- \[[^]]+\]' "$file" 2>/dev/null)"
  verdict="${first_nonempty#Verdict: }"
  reason=""

  if [[ ! "$first_nonempty" =~ ^Verdict:\ (CLEAN|FINDINGS|BLOCKED)$ ]]; then
    reason="first non-empty line is not a valid Verdict"
  elif [ "$verdict_count" -ne 1 ]; then
    reason="expected exactly one valid Verdict line"
  elif [ "$trace_count" -ne 1 ]; then
    reason="expected exactly one non-empty Trace line"
  elif [ "$finding_like_count" -ne "$finding_count" ]; then
    reason="one or more finding lines violate the required shape"
  else
    case "$verdict" in
      CLEAN)
        if [ "$finding_count" -ne 0 ] || [ "$blocker_count" -ne 0 ]; then
          reason="CLEAN must not contain findings or a Blocker"
        fi
        ;;
      FINDINGS)
        if [ "$finding_count" -eq 0 ] || [ "$blocker_count" -ne 0 ]; then
          reason="FINDINGS requires findings and must not contain a Blocker"
        fi
        ;;
      BLOCKED)
        if [ "$blocker_count" -ne 1 ] || [ "$finding_count" -ne 0 ]; then
          reason="BLOCKED requires one Blocker and no findings"
        fi
        ;;
    esac
  fi

  critical="$(grep -Ec '^- \[critical\]' "$file" 2>/dev/null)"
  high="$(grep -Ec '^- \[high\]' "$file" 2>/dev/null)"
  medium="$(grep -Ec '^- \[medium\]' "$file" 2>/dev/null)"
  low="$(grep -Ec '^- \[low\]' "$file" 2>/dev/null)"

  if [ -n "$reason" ]; then
    invalid=1
    printf 'MALFORMED %-36s %s\n' "$(basename "$file")" "$reason"
  else
    printf '%-9s %-36s critical=%s high=%s medium=%s low=%s\n' \
      "$verdict" "$(basename "$file")" "$critical" "$high" "$medium" "$low"
  fi
done

echo
echo "=== FINDINGS ==="
for file in "${files[@]}"; do
  while IFS= read -r finding; do
    printf '%s  %s\n' "$(basename "$file")" "$finding"
  done < <(grep -E "$finding_pattern" "$file" 2>/dev/null || true)
done

if [ "$invalid" -ne 0 ]; then
  echo "One or more final-message artifacts are malformed; treat them as BLOCKED." >&2
  exit 1
fi

echo "Next: deduplicate by (file, behavior), then independently verify every substantive candidate."
