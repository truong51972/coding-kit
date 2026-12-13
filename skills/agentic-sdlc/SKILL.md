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
- Prefer `gh` commands; use `gh api` (REST or GraphQL) when needed. When a
  GitHub App agent identity is declared, follow `github-agent-identity` routing:
  use `gha PROFILE gh` for repository writes (including issue relationships)
  and native `gh` for authorized Projects v2 operations only. Command examples
  in this skill must respect that routing. Verify permissions, actual field IDs,
  and results. Do not invent configuration.
- Use one authoritative status and native synchronization where configured;
  do not maintain a second independent lifecycle.

## Backlog authoring and property import

Use these issue-body sections: Objective, Scope, Expected, Acceptance criteria,
and (only if native metadata cannot be set directly) a final `### Backlog Properties` block.
Include exclusions and implementation constraints in Scope; use native
dependencies for actual prerequisites, not for priority or suggested ordering.
Do not use separate Dependencies and exclusions or Planning sections.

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
remain authoritative; never recreate already-consumed metadata. Resolve any
conflict or import failure before implementation. If the issue is not yet on
the registered board, arrange for it to be added through native automation or
an authorized user. Keep new items in Backlog until approved.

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
   record the blocker, add and verify native Blocked by relationships to genuine
   unresolved blocker issues when authorized, then set or verify Blocked and
   read back the project status before handing off a blocked outcome. If the transition cannot be verified, report the actual status and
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
| Blocked | Waiting for resolution; eligible for authorized auto-resume only when at least one native Blocked by relationship exists and all blockers are closed as completed. |
| Done | Repository-defined completion criteria satisfied and issue closed. |

Only pull Ready/Todo items with all dependencies resolved, or Blocked items
eligible for dependency-driven resumption, under an authorized dispatcher. Before claiming, verify scope, acceptance
criteria, dependencies, priority, capacity
(including review WIP), and existing workers/PRs. Parent issues coordinate
children; do not dispatch the parent as competing work. Claim using the
coordinator's ownership mechanism and confirm status before starting. A status
update alone is not a lock; stop if exclusive ownership cannot be established.

Explicitly authorized issue implementation can start outside Ready/Todo, but
must still satisfy the mandatory start gate and, for Blocked items, verify
that the blocker is resolved. Backlog items are never pulled autonomously. Respect repository-specific status mappings and native automation.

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

Before handing off a blocked outcome, find the real issue representing each
unresolved dependency; reuse existing issues and create a new actionable issue
only when necessary and authorized. Add native Blocked by relationships (not
just references in comments) and read them back. For example, use `gh issue edit
ISSUE --add-blocked-by BLOCKER` if supported, or the GitHub issue-dependencies
API. Verify direction and avoid self-dependencies and cycles. Retain completed
relationships for traceability. Never link unrelated issues or create fake
blockers; if a relationship cannot be established, report manual recovery and
ask the owner to resolve the real blocker. An item with no unresolved issue
relationship must not be presented as safe for automatic dependency recovery.

Comment on the originating issue with
affected criteria, evidence, attempts, impact, the required decision or action,
and the condition for unblocking. Keep blocked or unverified criteria unchecked
and preserve existing work and PRs. For the item you are authorized to manage,
set or verify the mapped Blocked status and read it back. Do not overwrite
another worker's claim or project status. If no usable Blocked mapping exists or the update fails, do not
invent a status or silently return the item to Ready; report the actual state
and required owner action.

Do not automatically transition Blocked items to Ready/Todo. An authorized
coordinator may claim a Blocked item directly to In progress when all its
native Blocked by issues are verified closed as completed and at least one
relationship exists. Otherwise wait for owner-authorized recovery. A dispatcher
may also claim Ready/Todo directly to In progress; verify its ownership and
status instead of repeating the mutation. Re-read current requirements and
validate the actual blocker resolution before editing; a closed dependency is
not proof that its changes are usable. Reuse the existing PR where appropriate.
If still blocked, record the new genuine unresolved dependency or report manual
recovery; never repeatedly submit the same resolved blocker set. Wait for owner
approval of material scope changes.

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
