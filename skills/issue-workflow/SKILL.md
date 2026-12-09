---
name: issue-workflow
description: Work on GitHub issues and pull requests, refine backlog items, manage Kanban status, coordinate ownership, verify acceptance criteria, and handle blockers.
---

# Issue Workflow

Use for issue-driven implementation, triage, PR review, or authorized task
coordination. Review-only requests are read-only; explicit user instructions
override task-selection defaults, not permission or safety boundaries.

## Principles

- GitHub Issues own the work contract; Projects provide planning and execution
  views. Discover repository policy, project, fields, and status mapping first.
- Prefer native Issue Type (Feature, Task, Bug), priority, sub-issues,
  dependencies and milestones to duplicated labels or title prefixes.
- Prefer `gh` commands; use `gh api` (REST or GraphQL) when needed. Verify
  permissions, actual field IDs, and results. Do not invent configuration.
- Use one authoritative status and native synchronization where configured;
  do not maintain a second independent lifecycle.

## Kanban lifecycle

| Status | Meaning |
| --- | --- |
| Backlog | Unapproved for autonomous execution; refinement is allowed. |
| Todo | Approved, ready candidate for execution. |
| In progress | Claimed by an authorized worker; implementation and testing. |
| In review | PR ready for review and required validation. |
| Done | Definition of done satisfied, implementation merged, issue closed. |

Only pull Todo items autonomously under an authorized dispatcher. Before
claiming, verify scope, acceptance criteria, dependencies, priority, capacity
(including review WIP), and existing workers/PRs. Parent issues coordinate
children; do not dispatch the parent as competing work. Claim using the
coordinator's ownership mechanism and confirm status before starting. A status
update alone is not a lock; stop if exclusive ownership cannot be established.

Explicitly authorized issue implementation can start outside Todo. Update the
applicable status when work starts, a PR becomes review-ready, or review
requires implementation again. Respect native automation and verify actual
state. Do not fabricate transitions if status tools are unavailable.

## Implementation and review

- Read the latest issue, discussions, repository context and owning source.
  Treat acceptance criteria as the contract; do not silently reduce scope.
- Prefer one issue and one implementation PR. Verify repository, branch,
  remote, base and existing PR head; reuse the correct PR for findings,
  CI fixes and remaining work. Avoid duplicate or competing PRs.
- Implement, run relevant tests, self-review, and push only to the intended
  authorized head. Do not force-push, push to the default branch or retarget
  an existing PR without authorization.
- Re-read the issue and update its checklist only with verified evidence,
  preserving wording and concurrent changes. Distinguish PR-head, merged,
  deployed and operator-validated evidence.
- Use `Closes #N` only when all requirements for closing on merge are satisfied;
  otherwise use `Refs #N` and identify remaining criteria. Reevaluate on PR
  updates and verify native closing linkage when applicable.
- Do not bypass required checks, merge or manually close without authorization.
  Do not mark a parent complete until required children are actually complete.

## Blockers and completion

Investigate blockers, continue independent unblocked work, and comment on the
originating issue with affected criteria, evidence, attempts, impact, required
decision and next action. Keep blocked or unverified criteria unchecked and
continue the same PR where possible. Wait for owner approval of material scope
changes; on resumption, re-read current requirements and revalidate the blocker.

Report PR, validation evidence, checklist, status and remaining limitations.
Keep incomplete work open; never claim a successful transition or completed
criterion without evidence. Issue completion is separate from release delivery;
respect repository release policy and report deployment defects as Bug issues.

This skill guides agent behavior; scheduling, exclusive claims, concurrency
and recovery belong to the execution environment. It grants no new permissions.
