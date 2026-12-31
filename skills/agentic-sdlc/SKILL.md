---
name: agentic-sdlc
description: Implement or resume software changes, deliver an issue or PR through deployment and acceptance, or coordinate a release. Shared lifecycle for the agentic-sdlc family.
---

# Agentic SDLC

Read the [shared working agreement](references/shared.md). Follow the requested scope. For a single specialized task, load only its sibling skill and stop at its boundary.

| Request | Skill |
| --- | --- |
| Propose, create or refine deliverables | [Backlog create](../agentic-sdlc-backlog-create/SKILL.md) |
| Select and deliver Ready work items | [Work item burn](../agentic-sdlc-work-item-burn/SKILL.md) |
| Report a defect | [Bug create](../agentic-sdlc-bug-create/SKILL.md) |
| Resolve a bug or batch | [Bug fix](../agentic-sdlc-bug-fix/SKILL.md) |
| Inspect a change | [Code review](../agentic-sdlc-code-review/SKILL.md) |
| Test product behavior or retest | [Product test](../agentic-sdlc-product-test/SKILL.md) |
| Coordinate release candidates and publication | [Release task](references/release-task.md) |

## Delivery lifecycle

The main agent owns scope, decisions and evidence in the current session. Use native delegation when permitted and useful:

- **Implementation worker** — bounded scope with exclusive repository write ownership.
- **Code reviewer** — fresh, read-only pass given the original contract, acceptance criteria, the change diff and read access to the repository at the reviewed revision, without the author's rationale.
- **Product tester** — fresh, independent pass permitted browser/CLI execution and private `.agentic-qa/` session writes only, given the target environment, build, role, data permissions and criteria (no repository edits, diff, source or implementation hints). Returns findings to the main agent, which performs any authorized filing or fixes.

Workers return evidence to the main agent. If delegation is unavailable, separate the passes, disclose self-review and keep any required independent approval pending. Agent review never replaces a human or project approval that policy requires.

1. Understand the original request. Agree on observable outcomes per item, affected workflows, test access and applicable gates. On resume reconcile actual work, checks and deployments before repeating actions.
2. [Implement](references/implement-work-item.md) the selected scope and validate locally. When publishing is authorized, push the validated head and open or reuse the change request, as a draft where supported. For tracked work verify native linkage.
3. Run [code review](../agentic-sdlc-code-review/SKILL.md) against the complete validated diff and original criteria before marking the change ready. Resolve blocking findings, revalidate and re-review the affected changes. When publishing is authorized, push the updated head, mark it ready, verify hosted gates (CI) and move to In review. Repeat affected checks and review whenever fixes update the revision.
4. [Deliver and verify](references/deliver-change.md) within authority. Once deployment is confirmed, start [product testing](../agentic-sdlc-product-test/SKILL.md) automatically in this session. Use Retest for fixes and Targeted for changed capabilities. Keep the original criteria through fixes and retests. Report pending gates when the request ends earlier.
