# GitHub mapping

Discover repository, Projects v2 board, field IDs/options and automation.

| Concept | Representation |
| --- | --- |
| Work item | Issue |
| Planning view | Projects v2 item |
| Type / priority | Enabled Issue Type / Project Priority |
| Lifecycle | Project Status (Ready may be Todo) |
| Prerequisite / inverse | Blocked by / Blocking |
| Hierarchy | Parent issue / Sub-issues |
| Change request | Pull request (PR), linked through Development |
| Completion | Issue closed as completed; mapped Done |

## Backlog metadata import

Use the core work-item body sections (Objective, Scope, Expected, Acceptance
criteria). Do not add separate Dependencies and exclusions or Planning sections.
The following fallback is specific to a registered coordinator supporting this
contract, not a general GitHub feature.

Prefer setting and verifying native fields directly. When the client lacks
the necessary write capability and the registered coordinator supports import,
append only pending properties using this exact Markdown contract. Use one final
level-three heading and flat bullets only; omit unused lines and omit the whole
block if no properties are pending:

```markdown
### Backlog Properties

- Type: Task
- Priority: P1
- Blocked by: #224, #227
- Blocking: #229
- Parent issue: #220
- Sub-issues: #231, #232
```

Use actual enabled issue type and Project single-select Priority option names.
References are same-repository issue numbers, not database IDs or PRs.
Blocked by means the current issue depends on the referenced issues; Blocking
is the inverse. Parent issue is singular; Sub-issues is its inverse.
Do not declare both directions redundantly. Declare only genuine relationships.
Status, assignees, labels, milestones, iteration, size and estimate are not
part of this import contract; manage them through native tools as applicable.
Do not use the section to authorize dispatch or other lifecycle transitions.

The coordinator imports trusted pending metadata on open registered Project
items in Backlog, Ready or Blocked, before dispatch. It verifies native writes
and consumes verified entries or individual relationship targets, keeping failures
pending. Legacy headings and nested subsections are not accepted. Native properties
remain authoritative; never recreate already-consumed metadata. The coordinator
requires successful import before autonomous dispatch. For directly authorized
execution, unresolved metadata that affects execution prerequisites must be
resolved; a tracking-only import failure is reported separately. If the issue is not yet on
the registered board, arrange for it to be added through native automation or
an authorized user. Keep new items in Backlog until approved.

## Change linkage

- Create new implementation PRs as drafts (`gh pr create --draft`); promote with `gh pr ready` after applicable local validation. Confirm required hosted checks on the current head before moving the issue to In Review. A skipped draft check is not evidence of validation.


Link exactly one implementation issue through Development or a supported closing keyword in the PR description (`Closes #N`, or `Closes owner/repo#N` across repositories). Verify the actual closing relationship (e.g. `closingIssuesReferences`) and absence of competing active PRs, not just description text. `Refs #N` and ordinary mentions are not sufficient. Verify the PR targets the default branch and repository auto-close is enabled; do not retarget or change settings without authorization. Recheck after relevant PR updates. After merge, verify issue closure as completed and Projects status separately; prefer built-in closed-item automation. For recovery, native Blocked by relationships must target issues closed as completed, not other closure reasons.
