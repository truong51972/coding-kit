---
name: agentic-sdlc-backlog-create
description: Create backlog items, propose or refine features and enhancements, decompose Epics and prioritize product deliverables.
---

# Create backlog

Apply the [shared agreement](../agentic-sdlc/references/shared.md).

## Propose or refine

Start with the need and the evidence. Check existing items and their parents for overlap.
Propose reuse or refinement before creating a duplicate. Keep proposals read-only.
If a missing business decision changes the outcome, ask the owner before writing
the affected item. Continue independent work.

## Define the outcome before splitting work

- **Feature** — Start here for a new capability. A short user story can express who needs what and why. A small feature can go straight to one change request.
- **Task** — Track a distinct, independently verifiable deliverable. Link its parent when applicable and state only the outcome and constraints specific to this task.
- **Bug** — Use [bug create](../agentic-sdlc-bug-create/SKILL.md) for distinct defects.
- **Epic or coordinating parent** — Group multiple deliverables around a shared outcome. State how to judge overall success. Track children through hierarchy and never implement the parent directly.

Split only when parts need independent delivery or acceptance. Keep technical
steps such as adding an endpoint, wiring a view and testing it in the agent's
execution plan. Keep related behaviors, recovery paths and acceptance checks together when they serve the same user outcome. Group enhancements around the experience they improve. Leave delivery grouping to [work item burn](../agentic-sdlc-work-item-burn/SKILL.md). Record real prerequisites and prioritize by impact and urgency.

## Check before writing

Start the title with its [type prefix](../agentic-sdlc/references/record-item.md#title-and-type). State what should change and why,
including any agreed constraints or exclusions that affect acceptance, planned migrations and breaking changes. Leave
solution choices to implementation unless explicitly required. Follow required
project templates. Otherwise use only headings that add clarity.

Can another agent read the item and its linked context and verify success?
Add observable acceptance criteria where needed. A precise expected result
can suffice for a bug. Avoid repeating the same outcome under multiple headings.

For example, a feature can be this short:

> **[FEATURE] Export filtered evaluation results**
>
> Project members need to analyze the current selection offline.
>
> - [ ] The export includes only results matching the active filters.
> - [ ] Results outside the member's access are excluded.

When authorized, [record and verify](../agentic-sdlc/references/record-item.md) each item.
