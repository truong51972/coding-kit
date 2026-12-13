# Implementation

## Execution prerequisites

Before editing, verify authorization, current work contract and acceptance criteria, necessary implementation access, actual prerequisites and explicit project gates. Status, notification or review comment alone is not authorization. Stop affected work when a hard prerequisite is unmet; continue independent authorized work.

Verify existing assignment/claim and check workers, branches and change requests for conflicts. Honor required exclusive claims; without a configured claim mechanism, use available assignment/change evidence. Stop if necessary ownership cannot be established. Never guess/create a work item; explicitly authorized untracked work follows project policy without a tracked lifecycle.

## Implement

- Read current discussions and owning source; preserve scope.
- Require one tracked implementation item per active change request and vice versa. Inspect existing native links and reuse the intended request for all fixes. Replace an abandoned, unmerged request only after confirming it is inactive; preserve history. Verify repository, branch, remote, base and head. No force-push, default-branch push or retarget without authorization.
- Open or reuse the single change request as a draft once there is a pushable head, where the platform supports drafts. Keep implementing, testing, self-reviewing and pushing to that head; opening a draft is not a handoff or a reason to wait for hosted checks. Update acceptance checklist only from verified evidence; distinguish change-head, merged, deployed and operator validation.
- Establish and read back the native closing relationship when opening or reusing the request; verify exactly the intended item and no competing active request. Plain mentions are not linkage. Recheck after updates affecting linkage or target. If unavailable, report the missing capability and resolve before delivery; do not silently substitute references or block otherwise authorized coding. Follow [delivery.md](delivery.md) for merge acceptance.
- Complete implementation and applicable local validation (including local CI where defined) before marking the request ready. Do not promote an incomplete draft or treat skipped draft checks as passed.
- After marking ready, verify the applicable hosted gates on the current revision. If a native watcher is available, enable it now and wait without polling while checks are genuinely pending; otherwise use the project-approved validation path. Fix actionable failures while retaining In Progress, then revalidate. Move the item to In Review only after required pre-review validation is satisfied (including hosted CI when required); a ready PR alone is insufficient. No required hosted checks is acceptable only when verified against project policy.
- Do not voluntarily end implementation in In Progress except for an actual asynchronous wait (e.g. pending validation, a build or training job) with a verified continuation path. Prefer native completion events; a bounded coordinator check-in may recover outstanding work without continuous polling. Continue remaining work, transition to In Review when the gate passes, or transition to Blocked for a genuine blocker. Runtime interruption is not a voluntary handoff or a fabricated blocker; preserve last verified state for recovery.
- On actionable review feedback or a new revision that invalidates validation, return to In Progress, reuse the same request, and revalidate before restoring In Review. At handoff, reconcile item/change evidence, checklist and tracking state. Review-ready is not completion.

## Lifecycle

Read available state and planning view; synchronize mapped states per shared principles. Do not repeat managed transitions or retry indefinitely.

| State | Meaning / trigger |
| --- | --- |
| Backlog | Not approved for autonomous execution |
| Ready | Approved candidate |
| In progress | Implementation/resume, authorized review fixes and pre-review validation |
| In review | Implementation complete and applicable pre-review gates satisfied; awaiting review/merge |
| Blocked | Genuine blocker |
| Done | Verified completion per delivery |

Autonomous dispatch selects Ready with resolved dependencies or eligible Blocked items. Check scope, criteria, priority, capacity (including review WIP), ownership and existing changes; do not dispatch coordinating parents as competing work. Direct authorization may permit work outside Ready, including Backlog, subject to hard prerequisites. Never pull Backlog autonomously.

## Blockers and recovery

A genuine blocker prevents authorized progress: e.g. required permission, unresolved prerequisite or owner decision. Pending CI/watchers and fixable failures are not blockers; retain ownership. Unavailable required hosted validation is a blocker only without a policy-compliant alternative. Model quota, worker loss and session termination are runtime interruptions; preserve last verified state.

For each genuine dependency, reuse an existing blocker item or create one only when necessary and authorized. Verify structured prerequisite links, direction and successful writes; avoid cycles, self-links, duplicate inverses and fake blockers. Retain completed links. Record affected criteria, evidence, attempts, impact, required action and unblocking condition on the originating item where authorized; preserve work and unchecked criteria. Synchronize Blocked when possible; never overwrite another claim.

Automatic recovery requires at least one verified prerequisite relationship and all blockers successfully completed, not canceled. Otherwise report manual recovery and await owner authorization. Verify actual resolution and ownership before resuming, reuse the change request, and record any new genuine blocker if still blocked. Never repeatedly submit the same resolved blocker set or automatically return Blocked to Ready; the coordinator may claim directly. Seek owner approval for material scope changes.
