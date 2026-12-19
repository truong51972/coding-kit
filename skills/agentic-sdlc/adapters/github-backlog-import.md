# GitHub coordinator metadata import

Use the core work-item body sections (Objective, Scope, Expected, Acceptance
criteria). Do not add separate Dependencies and exclusions or Planning sections.
This fallback is specific to a verified registered coordinator supporting this contract, such as a configured T3 work-item dispatcher. It is not a general GitHub feature. If no such coordinator is registered, skip this contract.

Prefer setting and verifying native fields directly. When the client lacks
the necessary write capability and the registered coordinator supports import,
append only pending properties to the core work-item body using this exact Markdown contract. Use one final
level-three heading and flat bullets only; omit unused lines and omit the whole
block if no properties are pending:

```markdown
## Objective

Describe the desired outcome.

## Scope

Describe boundaries and exclusions.

## Expected

Describe expected implementation results.

## Acceptance criteria

- [ ] Verifiable requirement.

### Backlog Properties

- Type: Task
- Priority: P1
- Blocked by: #224, #227
- Blocking: #229
- Parent issue: #220
- Sub-issues: #231, #232
```

Use actual enabled issue type and Project single-select Priority option names.
References are same-repository issue numbers, not URLs, database IDs or PRs. Examples are illustrative; never apply them as actual dependencies.
Blocked by means the current issue depends on the referenced issues; Blocking
is the inverse. Parent issue is singular; Sub-issues is its inverse.
Do not declare both directions redundantly. Declare only genuine relationships.
Status, assignees, labels, milestones, iteration, size and estimate are not
part of this import contract; manage them through native tools as applicable.
Do not use the section to authorize dispatch or other lifecycle transitions.

Legacy headings and nested subsections are not accepted. Pending metadata is
not proof of native writes; verify native fields and never recreate consumed
entries. Follow the shared [backlog](../references/manage-backlog.md) and
[implementation](../references/implement-work-item.md) rules for readiness and
execution prerequisites. If board membership is needed, arrange it via native
automation or an authorized user.
