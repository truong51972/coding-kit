---
name: agentic-sdlc
description: Implement, resume or deliver a specific work item, issue, PR or MR from code to a tested deployment. Shared lifecycle for the agentic-sdlc family. Not needed for small untracked local edits.
---

# Agentic SDLC

Read the [shared working agreement](references/shared.md). Use this skill for named work. Each sibling skill is a workflow of its own: load the one that matches and run it to its stop point.

| Request | Skill | Stops when |
| --- | --- | --- |
| Turn an idea into items, refine or prioritize | [Backlog create](../agentic-sdlc-backlog-create/SKILL.md) | Items are proposed or recorded |
| Work through the board | [Work item burn](../agentic-sdlc-work-item-burn/SKILL.md) | No eligible work is left, or the owner is needed |
| Implement, resume or deliver a named item or change | [Delivery lifecycle](#delivery-lifecycle) | The item is In review, or its change waits for merge |
| Report a defect | [Bug create](../agentic-sdlc-bug-create/SKILL.md) | The bug is recorded and linked |
| Fix one or all bugs | [Bug fix](../agentic-sdlc-bug-fix/SKILL.md) | Each bug is retested or accounted for |
| Inspect a change | [Code review](../agentic-sdlc-code-review/SKILL.md) | The review is reported |
| Test the running product or retest | [Product test](../agentic-sdlc-product-test/SKILL.md) | Results are reported and bugs are linked |
| Cut, test and publish a version | [Release](../agentic-sdlc-release/SKILL.md) | The owner approves, or the approved version is published |

For a request with several phases, run the matching skills in the order given and pass on item and bug IDs, criteria, build and evidence. If a required sibling is not installed, say so and do not claim that its phase ran.

## Delivery lifecycle

The main agent owns scope, decisions, merges, tracker writes and evidence in the current session. Use native delegation when permitted and useful:

- **Implementation worker**: bounded scope with exclusive write ownership, in an isolated worktree when workers run at the same time. Returns a validated revision. Pushes only when told to.
- **Code reviewer**: fresh, read-only pass given the original contract, acceptance criteria, the change diff and read access to the repository at the reviewed revision, without the author's rationale.
- **Product tester**: fresh, independent pass permitted browser/CLI execution and private `.agentic-qa/` session writes only, given the target environment, build, role, data permissions and criteria (no repository edits, diff, source or implementation hints). Returns findings to the main agent, which removes duplicates and files them.

If delegation is unavailable, separate the passes, disclose self-review and keep any required independent approval pending. Agent review never replaces a human or project approval that policy requires.

1. Understand the original request. Agree on observable outcomes per item, affected workflows, test access and applicable gates. On resume reconcile actual work, checks and deployments before repeating actions.
2. [Implement](references/implement-work-item.md) the item: code with tests, local validation, change request, code review and hosted checks. Fix what these find in the same change.
3. [Deliver](references/deliver-change.md) when the [merge conditions](references/shared.md#authority-and-trust) are met: merge, confirm the deployment and test it there. File what this finds as linked bugs, fix them forward and retest.
4. Move the item to In review when its criteria are verified. The owner accepts it and sets Done.
