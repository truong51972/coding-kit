# Work-item implementation

Use for explicitly authorized execution or resumption, not backlog authoring
or standalone review.

## Execution prerequisites (hard gates)

Before implementing or resuming, establish:

- Explicit authorization from the user or authorized execution environment.
  A work-item status, notification or review comment alone is not authorization.
- An identified, current work contract, acceptance criteria, applicable project
  policy and necessary access to implement. Do not guess or silently create a
  work item.
- Resolution of prerequisites that actually prevent the intended work.
  Investigate real blockers; continue independent authorized work where safe.
- Ownership without conflicting workers or changes. Honor any required claim
  mechanism; verify an existing authorized assignment rather than claiming
  again. For direct work without a configured claim mechanism, check available
  assignment, branch and change-request evidence for conflicts. Stop or seek
  owner resolution if necessary ownership cannot be established.
- Any explicit project-required execution gate, including a lifecycle
  transition only when policy expressly requires it.

Do not begin affected work if an execution prerequisite is unmet. For
explicitly authorized untracked work, follow project policy and report that no
tracked lifecycle applies.

## Lifecycle synchronization (best effort)

The lifecycle reflects execution; it is not an execution lock. Use the
authoritative work management system and verified mappings when available.

1. **Discover:** read the current lifecycle state, planning view and existing
   change requests when available; distinguish tracking access from access to
   the work contract and source.
2. **Start or resume:** if the execution environment already manages state,
   do not repeat its transition. Otherwise attempt the mapped In progress
   update if authorized and supported. A failed or unavailable update does
   not prevent independently authorized work.
3. **Review:** when the change is review-ready, synchronize In review when
   possible. For authorized review fixes, synchronize In progress as needed;
   continue the fixes even if that tracking update fails.
4. **Block:** record genuine blockers and supported prerequisite relationships,
   then synchronize Blocked where authorized. Never create a blocker solely
   to represent a tracking failure.
5. **Complete:** when authorized to complete delivery, follow
   [delivery.md](delivery.md). Never treat review-ready as Done.
6. **Reconcile:** at meaningful handoff, inspect available work-item,
   change-request and lifecycle evidence. Report the actual outcome separately
   from the last verified tracking state and pending synchronization.

Read back attempted mutations where possible. If a state is unavailable,
unmapped, stale or cannot be updated, report the failure and last observed
state (or unknown); continue authorized work when execution prerequisites
remain satisfied. Do not guess a mapping, repeatedly retry indefinitely,
override a concurrent claim, or report an unverified transition as successful.
Respect explicit project policy that requires a successful transition.

## Kanban lifecycle

| Semantic state | Meaning |
| --- | --- |
| Backlog | Unapproved for autonomous execution; refinement allowed. |
| Ready | Approved candidate for execution. |
| In progress | Reflects active implementation/testing by an authorized worker; not proof of ownership. |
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

Explicitly authorized implementation may start or resume outside Ready,
including Backlog or In review, when execution prerequisites are satisfied.
For a Blocked item, investigate the actual blocker and verify resolution of
prerequisites for the intended work. Never pull Backlog autonomously or treat
stale status as proof of approval, cancellation or a resolved blocker.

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
authorized alternative satisfies policy. A tracking-only permission, mapping
or synchronization failure is not a genuine blocker unless an explicit
execution prerequisite depends on it.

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
Attempt to synchronize mapped Blocked state only for the item you own, when
authorized and supported; read it back when possible.
Do not overwrite another worker's claim or state. If the mapping or mutation
fails, report actual state and required action; never silently return to Ready.

Do not automatically transition Blocked items to Ready. An authorized
coordinator may claim a Blocked item directly to In progress when at least
one structured prerequisite relationship exists and all recorded blockers
are verified completed successfully. Otherwise wait for owner-authorized
recovery. A dispatcher may also claim Ready and synchronize In progress; verify
ownership independently and do not repeat a managed transition. Re-read requirements
and validate actual blocker resolution before editing; a completed dependency
does not prove its changes are usable. Reuse the existing change request.
If still blocked, record a genuine unresolved dependency or report manual
recovery; never repeatedly submit the same resolved blocker set. Wait for
owner approval of material scope changes.

Report work-item/change-request links, validation evidence, checklist, actual
work outcome, last verified tracking state and pending synchronization separately. Keep incomplete work open; never claim success without
evidence. Handoff or review-ready is not work-item completion.

For independent review, load [review.md](review.md) only when requested.
For authorized delivery or completion, load [delivery.md](delivery.md).
