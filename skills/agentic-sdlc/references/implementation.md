# Work-item implementation

Use for explicitly authorized execution or resumption, not backlog authoring
or standalone review.

## Mandatory work-item lifecycle

Execute these gates using the authoritative work management system, not merely
in a plan or report. Map semantic states to verified project-specific values.

1. **Discover:** resolve the work item and planning view, current state, acceptance criteria, dependencies, ownership, project policy and existing change requests. Confirm authorization, state mapping and permissions. Do not guess or silently create a work item.
2. **Start or resume:** establish exclusive ownership and set or verify In progress for the same authorized work. Read back the actual state before editing code or resuming implementation.
3. **Review:** when the change request is ready for review, set or verify In review. Before implementing requested changes, return to In progress and verify.
4. **Block:** when a genuine blocker prevents further authorized progress, record it, add and verify structured prerequisite relationships to genuine unresolved blocker items when authorized, then set or verify Blocked and read back the state. Report actual state and failed operation if verification fails.
5. **Complete:** when authorized to complete delivery, follow [delivery.md](delivery.md). Never treat review-ready as Done.
6. **Reconcile:** before ending or handing off implementation, re-read the work item, change request and lifecycle state; reconcile with verified evidence and report remaining work or blockers.

Verify actual mutations or configured automation results. If the start gate
cannot be verified (missing item, mapping, permission or ownership), stop
before implementation and report the blocker. If a later transition fails,
preserve completed work, keep the item incomplete where applicable and report
actual state and failed operation. For explicitly authorized untracked work,
follow project policy and report that no tracked lifecycle applies.

## Kanban lifecycle

| Semantic state | Meaning |
| --- | --- |
| Backlog | Unapproved for autonomous execution; refinement allowed. |
| Ready | Approved candidate for execution. |
| In progress | Claimed by an authorized worker; implementation and testing. |
| In review | Change ready for review and required validation. |
| Blocked | Waiting for resolution; dependency-driven auto-resume requires at least one verified prerequisite relationship and all recorded blockers completed successfully. |
| Done | Project-defined completion criteria satisfied and work item completed. |

Only pull Ready items with resolved dependencies or Blocked items eligible
for dependency-driven resumption under an authorized dispatcher. Before
claiming, verify scope, acceptance criteria, dependencies, priority, capacity
(including review WIP), existing workers and change requests. Parent items
coordinate children; do not dispatch the parent as competing work. A state
update alone is not a lock; use the coordinator's ownership mechanism and stop
if exclusive ownership cannot be established.

Explicitly authorized implementation may start outside Ready but must still
satisfy the mandatory start gate and, for Blocked items, verify actual blocker
resolution. Never pull Backlog autonomously.

## Implementation

- Read the latest work contract, discussions, repository context and owning source. Treat acceptance criteria as the contract; do not silently reduce scope.
- Prefer one work item and one implementation change request. Verify repository, branch, remote, base and existing change head; reuse the correct request for findings, CI fixes and remaining work. Avoid duplicate or competing requests.
- Implement, run relevant tests, self-review and push only to the intended authorized head. Do not force-push, push to the default branch or retarget an existing request without authorization.
- Re-read the work item and update its checklist only with verified evidence, preserving wording and concurrent changes. Distinguish proposed-change, merged, deployed and operator-validated evidence.
- Link the change to its work item. Use automatic completion on merge only when policy permits, all required pre-merge criteria are verified and no later acceptance remains. Otherwise use non-closing linkage and identify remaining criteria. Verify linkage using the applicable platform mapping.
- Respect approval, merge and completion policies; never bypass required checks or mark a parent complete until required children are complete.

## Blockers and recovery

Investigate blockers and continue independent unblocked work. A genuine
blocker prevents further authorized progress (e.g. missing required permission,
external dependency or owner decision). Pending CI, a validation watcher and
failures the agent can reasonably investigate or fix are not blockers; retain
ownership while waiting for validation. Model quota exhaustion, session
termination or a lost worker are runtime interruptions, not work-item blockers
by themselves. Preserve the last verified business state; runtime recovery
belongs to the execution environment. Required hosted validation unavailable
because of external quota or permission is a genuine blocker only if no
authorized alternative satisfies policy.

Before handing off a blocked outcome, find the real work item representing each
unresolved dependency; reuse existing items and create a new actionable item
only when necessary and authorized. Add structured prerequisite relationships
(not just comments) and verify direction and actual results. Avoid self-
dependencies, cycles and redundant inverse links. Retain completed links for
traceability. Never link unrelated items or manufacture blockers. If a
relationship cannot be established, report manual recovery and required owner
action; do not present the item as safe for automatic dependency recovery.

Record on the originating work item the affected criteria, evidence, attempts,
impact, required decision/action and unblocking condition. Keep blocked or
unverified criteria unchecked and preserve existing work and change requests.
Set or verify mapped Blocked state only for the item you own; read it back.
Do not overwrite another worker's claim or state. If the mapping or mutation
fails, report actual state and required action; never silently return to Ready.

Do not automatically transition Blocked items to Ready. An authorized
coordinator may claim a Blocked item directly to In progress when at least
one structured prerequisite relationship exists and all recorded blockers
are verified completed successfully. Otherwise wait for owner-authorized
recovery. A dispatcher may also claim Ready directly to In progress; verify
ownership and state instead of repeating the mutation. Re-read requirements
and validate actual blocker resolution before editing; a completed dependency
does not prove its changes are usable. Reuse the existing change request.
If still blocked, record a genuine unresolved dependency or report manual
recovery; never repeatedly submit the same resolved blocker set. Wait for
owner approval of material scope changes.

Report work-item/change-request links, validation evidence, checklist, verified
state and limitations. Keep incomplete work open; never claim success without
evidence. Handoff or review-ready is not work-item completion.

For independent review, load [review.md](review.md) only when requested.
For authorized delivery or completion, load [delivery.md](delivery.md).
