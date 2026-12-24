# Manage bugs

## Create bug

Check for an existing report before creating a bug. Keep independently
verifiable defects in separate issues so each has its own expected behavior and
completion evidence. Use a concise title that names the observed symptom. Follow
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
`Root cause` only when verified. Follow backlog [creation and verification](manage-backlog.md#create-and-verify)
and [readiness](manage-backlog.md#readiness). Set the mapped bug type when
supported and confirm it after creation.

## Fix bugs together

Use one change request for a directly authorized batch of small bugs when the
combined diff is reviewable and the fixes can be validated, shipped and rolled
back together. A defined QA pass or a shared workflow can provide the scope.
Standalone bug issues are eligible. Coordinator-dispatched groups follow the
[coordinator grouping rules](coordinator.md#grouping-work).

Confirm the exact bug list, ownership and existing change requests before
editing. Follow the [implementation workflow](implement-work-item.md) and record
validation against each bug's expected behavior as well as any shared regression
checks. Split out fixes that need separate approval, deployment or rollback.

Use a native closing link for each bug fully addressed by the change. Reference
partially addressed or related bugs separately and record what is still pending.
Reconcile any change to the approved closing set and verify the links and
post-merge closure per bug through [delivery](deliver-change.md).
