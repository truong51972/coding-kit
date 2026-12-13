# Implementation

## Execution prerequisites

Before editing, verify authorization, current work contract and acceptance criteria, necessary implementation access, actual prerequisites and explicit project gates. Status, notification or review comment alone is not authorization. Stop affected work when a hard prerequisite is unmet; continue independent authorized work.

Verify existing assignment/claim and check workers, branches and change requests for conflicts. Honor required exclusive claims; without a configured claim mechanism, use available assignment/change evidence. Stop if necessary ownership cannot be established. Never guess/create a work item; explicitly authorized untracked work follows project policy without a tracked lifecycle.

## Implement

- Read current discussions and owning source; preserve scope.
- Require one tracked implementation item per active change request and vice versa. Inspect existing native links and reuse the intended request for all fixes. Replace an abandoned, unmerged request only after confirming it is inactive; preserve history. Verify repository, branch, remote, base and head. No force-push, default-branch push or retarget without authorization.
- Implement, test, self-review and push to the authorized head. Update acceptance checklist only from verified evidence; distinguish change-head, merged, deployed and operator validation.
- Establish and read back the native closing relationship when opening or reusing the request; verify exactly the intended item and no competing active request. Plain mentions are not linkage. Recheck after updates affecting linkage or target. If unavailable, report the missing capability and resolve before delivery; do not silently substitute references or block otherwise authorized coding. Follow [delivery.md](delivery.md) for merge acceptance.
- At handoff, reconcile available item/change evidence, checklist and tracking state. Review-ready is not completion.

## Lifecycle

Read available state and planning view; synchronize mapped states per shared principles. Do not repeat managed transitions or retry indefinitely.

| State | Meaning / trigger |
| --- | --- |
| Backlog | Not approved for autonomous execution |
| Ready | Approved candidate |
| In progress | Implementation/resume, including authorized review fixes |
| In review | Change ready for review/validation |
| Blocked | Genuine blocker |
| Done | Verified completion per delivery |

Autonomous dispatch selects Ready with resolved dependencies or eligible Blocked items. Check scope, criteria, priority, capacity (including review WIP), ownership and existing changes; do not dispatch coordinating parents as competing work. Direct authorization may permit work outside Ready, including Backlog, subject to hard prerequisites. Never pull Backlog autonomously.

## Blockers and recovery

A genuine blocker prevents authorized progress: e.g. required permission, unresolved prerequisite or owner decision. Pending CI/watchers and fixable failures are not blockers; retain ownership. Unavailable required hosted validation is a blocker only without a policy-compliant alternative. Model quota, worker loss and session termination are runtime interruptions; preserve last verified state.

For each genuine dependency, reuse an existing blocker item or create one only when necessary and authorized. Verify structured prerequisite links, direction and successful writes; avoid cycles, self-links, duplicate inverses and fake blockers. Retain completed links. Record affected criteria, evidence, attempts, impact, required action and unblocking condition on the originating item where authorized; preserve work and unchecked criteria. Synchronize Blocked when possible; never overwrite another claim.

Automatic recovery requires at least one verified prerequisite relationship and all blockers successfully completed, not canceled. Otherwise report manual recovery and await owner authorization. Verify actual resolution and ownership before resuming, reuse the change request, and record any new genuine blocker if still blocked. Never repeatedly submit the same resolved blocker set or automatically return Blocked to Ready; the coordinator may claim directly. Seek owner approval for material scope changes.
