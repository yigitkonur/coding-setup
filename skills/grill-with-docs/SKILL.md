---
name: grill-with-docs
description: Use only when the user explicitly asks for a grilling session that also
  updates the domain glossary and ADRs.
metadata:
  disable-model-invocation: 'true'
---

Run `grilling` while applying `domain-modeling`. Keep the interview and
documentation contracts separate: `grilling`
drives questions; `domain-modeling` records only vocabulary and decisions that
actually crystallize.

If either dependency cannot be loaded on the current host, report that exact
runtime limitation instead of silently folding documentation mutation into the
base grilling skill.
