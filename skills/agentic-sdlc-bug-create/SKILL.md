---
name: agentic-sdlc-bug-create
description: Report, triage or file bugs from user reports, QA findings or regression evidence. Use for defect tracking, not implementation.
---

# Create bug

Apply the [shared agreement](../agentic-sdlc/references/shared.md).
Compare observed behavior with the product contract. Verify reproduction when safe. Record impact and severity from evidence. Route new capabilities to [backlog create](../agentic-sdlc-backlog-create/SKILL.md). Flag ambiguous expectations for verification. Calling this skill authorizes filing confirmed bugs. When the user asks for a proposal or report only, write nothing to the tracker.

Check for an existing report before creating a bug. Keep independently
verifiable defects in separate issues so each has its own expected behavior and
completion evidence. Title it `[BUG]` and the observed symptom. Link it to the
item whose test exposed it or whose behavior it breaks. Follow
the project's required bug template when it has one. Otherwise use this Markdown
body.

```markdown
## Actual behavior
Describe what happened and who or what was affected.

## Expected behavior
State the observable result that would confirm the fix.

## Steps to reproduce
1. Describe the relevant setup and actions in order.
2. Identify the step at which the bug appears.

## Environment and evidence
Record the known environment, version or revision, and link to sanitized logs,
screenshots or run results when available.
```

If reproduction is unverified, say so and include any available evidence. Add
`Root cause` only when verified. Keep later fix and retest evidence in the bug. Use the shared [recording procedure](../agentic-sdlc/references/record-item.md). Verify the mapped bug type where supported. Distinguish existing, filed and unfiled reports.
