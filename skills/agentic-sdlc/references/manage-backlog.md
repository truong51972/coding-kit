# Manage backlog

## Propose or refine

Start with the need and the evidence. Check existing items and their parents for overlap.
Propose reuse or refinement before creating a duplicate. Keep proposals read-only.
If a missing business decision changes the outcome, ask the owner before writing
the affected item. Continue independent work.

## Define the outcome before splitting work

- **Feature** — Start here for a new capability. A short user story can express who needs what and why. A small feature can go straight to one change request.
- **Task** — Track a distinct, independently verifiable deliverable. Link its parent when applicable and state only the outcome and constraints specific to this task.
- **Bug** — Track a verifiable defect. Follow [Manage bugs](manage-bugs.md) for reporting and fixing bugs together.
- **Epic or coordinating parent** — Group multiple deliverables around a shared outcome. State how to judge overall success. Track children through hierarchy and keep the parent out of implementation dispatch.

Split only when parts need independent delivery or acceptance. Keep technical
steps such as adding an endpoint, wiring a view and testing it in the agent's
execution plan. Independently tracked outcomes may share a change request through
[directly authorized bug batching](manage-bugs.md#fix-bugs-together) or
[coordinator grouping](coordinator.md#grouping-work).
Keep release and post-merge verification separate. Record only real prerequisites
as dependencies. Prioritize by impact and urgency using the project's enabled options.

## Estimate implementation work when enabled

Estimate each task or bug during refinement. Compare with delivered work of similar scope, accounting for uncertainty, affected boundaries, regression risk and verification. Use the project's scale or these relative anchors when adopting points.

| Points | Typical scope |
| --- | --- |
| 1 | Known local correction with a direct check |
| 2 | Local rule and regression coverage |
| 3 | Interaction between components with a failure path |
| 5 | One end-to-end capability with integration checks |
| 8 | Complex but bounded change with substantial validation |
| 13 | Refine before dispatch. Resolve uncertainty or split independently testable outcomes. |

Record the estimate in the mapped field and verify it. Flag missing estimates for refinement. Never treat unknown cost as zero. Keep technical steps inside the task, even when its estimate is small. Reassess estimates against completed changes without converting points to hours.

## Check before writing

Use a concise title without metadata prefixes. State what should change and why,
including any agreed constraints or exclusions that affect acceptance. Leave
solution choices to implementation unless explicitly required. Follow required
project templates. Otherwise use only headings that add clarity.

Can another agent read the item and its linked context and verify success?
Add observable acceptance criteria where needed. A precise expected result
can suffice for a bug. Avoid repeating the same outcome under multiple headings.

For example, a feature can be this short:

> **Export filtered evaluation results**
>
> Project members need to analyze the current selection offline.
>
> - [ ] The export includes only results matching the active filters.
> - [ ] Results outside the member's access are excluded.

## Create and verify

Write only the authorized items. Preserve acceptance evidence and obtain owner
approval before changing an existing contract. For batches, reconcile each
proposed item with its tracker record before retrying. Verify parent and
dependency links once the target items exist. Report gaps separately.

Prefer native metadata. If a write is unavailable, use only a documented, supported import contract for pending properties; otherwise report missing capability and owner action. Never recreate verified metadata.

Resolve conflicts affecting execution prerequisites before implementing. Tracking-only import failures do not stop directly authorized work; autonomous dispatch retains [coordinator eligibility/import rules](coordinator.md).

## Readiness

Verify item creation, intended planning-view membership and metadata separately. Keep new items in Backlog. For an Epic, Ready selects its approved scope and can precede dependency completion under [Epic dispatch](coordinator.md#epic-dispatch). For individual work, only approve Ready when authorized and scope, criteria, prerequisites, required metadata and project readiness policy are satisfied. Creation/refinement never authorizes dispatch; ownership and capacity are checked at execution.
