# GitHub work management mapping

Load only when repository policy or verified task context identifies GitHub as
the relevant work management or change-review platform. Discover actual board
membership, field IDs/options, statuses, capabilities and automation; never
assume a particular board, authentication mechanism or coordinator exists.

| SDLC concept | GitHub representation |
| --- | --- |
| Work item / work contract | Issue |
| Planning and execution view | Projects v2 item |
| Work item type | Enabled Issue Type (e.g. Feature, Task, Bug) |
| Priority | Configured Project Priority field |
| Lifecycle state | Configured Project Status field |
| Prerequisite / inverse | Blocked by / Blocking |
| Parent / child | Parent issue / Sub-issues |
| Change request | Pull request (PR) |
| Completion | Issue closed as completed and mapped Done state verified |

Use actual repository mappings for Backlog, Ready (or Todo), In progress,
In review, Blocked and Done. A board update is not an exclusive claim.
Verify native changes or configured synchronization by reading back the issue,
project item, relationships and PR as applicable. Missing board membership,
status mapping or Project status-write access alone does not stop authorized
implementation or delivery; report tracking synchronization separately. Honor
explicit project gates and verify real dependencies and ownership independently.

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

## Change linkage and completion

Use `Closes #N` only when closure on merge is permitted and all required
pre-merge criteria are verified; otherwise use `Refs #N` and identify
remaining criteria. Reevaluate on PR updates and verify native closing linkage
when applicable. Where post-merge or deployment acceptance is required, keep
the issue open until those gates are satisfied.

For dependency-driven recovery, verify at least one native Blocked by
relationship exists and every referenced blocker is closed as completed,
not closed for another reason. Confirm actual blocker resolution and ownership
before implementing. Do not substitute mentions in comments for native
relationships or manufacture blocker issues.

This mapping does not grant permissions or define authentication, scheduling,
claim implementation, retries or notification mechanisms.
