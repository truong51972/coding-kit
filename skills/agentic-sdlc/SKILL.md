---
name: agentic-sdlc
description: Actively manage GitHub Issues and Projects throughout agentic software development, including work-item discovery, verified Kanban transitions, blocker handling, implementation, PR review, acceptance, release, and feedback.
---

# Agentic SDLC

Use for issue-driven development, triage, PR review, authorized task
coordination, release verification, or lifecycle feedback. Review-only requests
are read-only; explicit user instructions override task-selection defaults, not
permission or safety boundaries.

## Principles

- GitHub Issues own the work contract; Projects provide planning and execution
  views. Discover repository policy, project, fields, and status mapping first.
- Prefer native Issue Type (Feature, Task, Bug), priority, sub-issues,
  dependencies and milestones to duplicated labels or title prefixes.
- Prefer `gh` commands; use `gh api` (REST or GraphQL) when needed. Verify
  permissions, actual field IDs, and results. Do not invent configuration.
- Use one authoritative status and native synchronization where configured;
  do not maintain a second independent lifecycle.

## Mandatory work-item lifecycle

For work-item implementation, execute these gates using the authoritative
project, not merely in a plan or final report:

1. **Discover:** resolve the issue and project item, read the current status,
   acceptance criteria, dependencies, ownership, repository policy, and
   existing PRs. Confirm the work is authorized and the status mapping and
   permissions are usable. Do not guess a work-item or silently create one.
2. **Start or resume:** establish ownership and set the item to In progress
   (or verify it is already there for the same authorized work). Read back
   the actual status before editing code or resuming implementation.
3. **Review:** when the PR is ready for review, set or verify In review.
   Before implementing requested changes, return to In progress and verify.
4. **Block:** when a genuine blocker prevents further authorized progress,
   record the blocker on the issue, set or verify Blocked using the repository's
   status mapping, and read back the actual status before handing off a blocked
   outcome. If the transition cannot be verified, report the actual status and
   failed operation explicitly.
5. **Complete:** only after all repository-defined acceptance, approval,
   merge, deployment and verification requirements that apply are satisfied,
   close the issue as authorized and set or verify Done.
6. **Reconcile:** before ending or handing off any implementation task,
   re-read the issue, PR and project status; reconcile the state with verified
   evidence and report any remaining work or blocker.

Use actual project mutations and read-back verification, or verify the result
of native automation. Do not repeat a transition already satisfied. If the
start gate cannot be verified (missing item, permissions, mapping, or ownership),
stop before implementation and report the blocker. If a later transition fails,
preserve completed work, keep the item incomplete where applicable, and report
the actual state and failed operation; do not silently advance the lifecycle.
For explicitly authorized untracked work, follow repository policy and report
that no project lifecycle applies. Review-only requests remain read-only.

## Kanban lifecycle

| Status | Meaning |
| --- | --- |
| Backlog | Unapproved for autonomous execution; refinement is allowed. |
| Ready (or Todo) | Approved, ready candidate for execution. |
| In progress | Claimed by an authorized worker; implementation and testing. |
| In review | PR ready for review and required validation. |
| Blocked | Further progress requires a blocker to be resolved; not eligible for autonomous dispatch. |
| Done | Repository-defined completion criteria satisfied and issue closed. |

Only pull items in the repository's mapped Ready/Todo status autonomously
under an authorized dispatcher. Before claiming, verify scope, acceptance
criteria, dependencies, priority, capacity
(including review WIP), and existing workers/PRs. Parent issues coordinate
children; do not dispatch the parent as competing work. Claim using the
coordinator's ownership mechanism and confirm status before starting. A status
update alone is not a lock; stop if exclusive ownership cannot be established.

Explicitly authorized issue implementation can start outside Ready/Todo, but
must still satisfy the mandatory start gate and, for Blocked items, verify
that the blocker is resolved. Backlog and Blocked items are never pulled
autonomously. Respect repository-specific status mappings and native automation.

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
- Use `Closes #N` only when closure on merge is permitted and all required
  pre-merge criteria are verified; otherwise use `Refs #N` and identify remaining criteria. Reevaluate on PR
  updates and verify native closing linkage when applicable.
- Respect repository-defined approval, merge, and closure policies. Do not
  bypass required checks or exceed delegated authority. Do not mark a parent
  complete until required children are actually complete.

## Blockers and completion

Investigate blockers and continue independent unblocked work. A genuine blocker
prevents further authorized progress (for example, a missing required permission,
external dependency, or owner decision). Pending CI, a CI watcher, and failures
the agent can reasonably investigate or fix are not blockers; retain ownership
while waiting for validation. An interrupted execution alone is not evidence of
a work-item blocker.

Before handing off a blocked outcome, comment on the originating issue with
affected criteria, evidence, attempts, impact, the required decision or action,
and the condition for unblocking. Keep blocked or unverified criteria unchecked
and preserve existing work and PRs. For the item you are authorized to manage,
set or verify the mapped Blocked status and read it back. Do not overwrite
another worker's claim or project status. If no usable Blocked mapping exists or the update fails, do not
invent a status or silently return the item to Ready; report the actual state
and required owner action.

Do not automatically transition Blocked items to Ready/Todo. Resume only after
the owner requeues the item to Ready/Todo or explicitly authorizes resumption.
Re-read current requirements, verify the blocker is resolved, and satisfy the
mandatory start gate before editing. Reuse the existing PR where appropriate. Wait for owner approval of
material scope changes.

Report the issue and PR links, validation evidence, checklist, verified project
status and remaining limitations. Keep incomplete work open; never claim a
successful transition or completed criterion without evidence. A task handoff
or review-ready PR is not completion of the work-item.

## Release and feedback

- Follow the repository's release, deployment, and verification policies.
- Distinguish implementation completion from release delivery and runtime
  verification; keep work open when its acceptance criteria require them.
- Preserve traceability between issues, PRs, releases, and validation evidence.
- Report verified regressions and deployment failures as actionable backlog
  items (Bug where applicable); check for existing issues before creating new ones.

This skill requires active lifecycle management by the agent; scheduling,
exclusive claims, concurrency and recovery belong to the execution environment.
It grants no new permissions and is not a runtime enforcement mechanism.
