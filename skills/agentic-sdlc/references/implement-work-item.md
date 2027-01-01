# Implement work item

## Before acting

- **Hard prerequisites**: Verify authorization source, current work contract and acceptance criteria, implementation access, actual dependencies and explicit project start gates. Inspect current assignment/claim, workers, branches and change requests; honor exclusive claims (without a claim mechanism, use assignment and active change evidence). Stop affected work when authority, ownership or a hard prerequisite fails or cannot be established; continue independent authorized work.
- **Permitted scope**: Automatic selection takes confirmed bugs that still need a fix, in Backlog or Ready, and features and tasks in Ready. An item the user names directly may be in any state. Untracked work follows project policy without inventing a work item. Continue authorized coding when optional status or metadata writes fail, and report the pending write.
- **Confirmed bug**: Behavior that contradicts what was agreed, reproduced or shown by reliable evidence. Reproduce reports from people without write access before acting on them. Suggestions, environment failures and unclear expectations are not confirmed bugs.
- **Grouped work**: Verify the exact member list and ownership before editing. Implement internal prerequisites first and validate each outcome plus combined behavior. Reconcile the entire group if scope or ownership changes; never silently drop a member or add nearby work.
- **Context inspection**: Read current discussions, linked bugs, owning source and parent requirements. Plan technical steps locally within scope and preserve concurrent workspace changes. Verify feedback provenance against existing authorization before acting on it.
- **Migrations and breaking changes**: Judge compatibility by repository policy. Record a migration or breaking change on the item when it appears, then continue. It is not a blocker by itself.

## Execution

1. Reconcile actual state: every change that references the item, merged ones included, the current deployment, linked bugs and recorded test results. Resume at the earliest unfinished step and never repeat a finished implementation or merge. If a merged change is untested, continue with [testing](deliver-change.md#test-in-the-target-environment). Otherwise start from the current default branch or reuse the active change request. Inspect item references, ownership, repository, branch, remote, base and head. Replace an abandoned unmerged request only after verifying inactivity; preserve history. No force-push, direct default-branch push or retarget without authorization.
2. Implement the whole outcome with its tests. For a bug, first show the failure with a test where practical. Run affected checks while working and before each push. Before review run the full applicable local validation, including local CI when defined, and exercise the changed behavior on a local build where possible.
3. Push the validated head and open or reuse a change request, as a draft where supported. Reference every item it serves and [verify the references](deliver-change.md#reference-verification). Read hosted results as they arrive and fix failures before extending the affected code. If draft checks are skipped, proceed directly to review. A draft is never a handoff point. For local-only work skip this step.
4. Bring in default-branch changes with the project's method and revalidate what they affect. Run [code review](../../agentic-sdlc-code-review/SKILL.md) against the complete diff and original criteria. Fix blocking findings in this change, revalidate and re-review the affected parts. Problems found before merge need no bug item. Local-only work ends here. Otherwise push, and check that the remote head is the reviewed revision.
5. Mark the change ready and verify the required hosted gates on the current revision. Skipped draft checks are not evidence. Use a native watcher or one bounded blocking wait, never a polling loop. If checks stay pending, continue independent work or stop and report the revision, pending checks and how to resume.
6. On a checks event, reconcile the reviewed revision and resume here. A ready change with passing checks is an intermediate state. When the [merge conditions](shared.md#authority-and-trust) are met, continue with [delivery](deliver-change.md). Otherwise leave the item In progress and report the exact unmet condition and what would resolve it. Continue independent authorized work.

Stopping at the authorized boundary is a valid end, not a blocker. Runtime interruption is not a handoff.

## Lifecycle

Read available planning state; synchronize verified mappings per shared principles. Do not repeat managed transitions or retry indefinitely.

| State | Meaning |
| --- | --- |
| Backlog | Not approved yet. Confirmed bugs may be fixed from here. Other items only when the user names them |
| Ready | Approved and selectable |
| In progress | Implementation, code review, merge, deployment, testing and the fixes that follow |
| In review | Every change the item needs is merged, every criterion is verified in the target environment, and every bug that fails a criterion is fixed and retested. Waiting for the owner's acceptance |
| Blocked | Genuine blocker |
| Done | Accepted. Only the owner sets it |

- A prerequisite is satisfied when its item is In review or Done, unless the dependent item asks for the owner's acceptance. A canceled or removed item satisfies nothing.
- When the owner rejects an item, return it to In progress for an unmet criterion. A new wish becomes a new item.
- Several change requests can serve one item. Tick a criterion only from evidence in the target environment, or from artifact checks when nothing runs.

## Blockers and recovery

- **Genuine blockers**: Missing required permission, unresolved prerequisite, missing owner decision, or unavailable required hosted validation with no policy-compliant alternative. Also a defect whose fix failed its retest twice: record both attempts and continue with other work.
- **Not blockers**: Pending checks, a change waiting for merge and fixable code failures (keep In progress), or runtime interruptions such as model quota exhaustion, worker loss and session termination (preserve last verified state).
- **Recording blockers**: Reuse existing dependency items or create them only when necessary and authorized. Verify structured prerequisite links, direction and readback; avoid cycles, self-links, duplicate inverses and fake blockers. Retain completed links. Record affected criteria, evidence, attempts, impact, required action and unblocking condition on the originating item where authorized; preserve work and unchecked criteria. Synchronize Blocked when possible without overwriting another claim.
- **Recovery**: Resume a Blocked item only when the actual blocking condition is resolved, its prerequisites are satisfied, and ownership and authorization still hold. Otherwise report what is missing and await the owner. Reuse the change request and record any remaining genuine blocker. Seek owner approval for material scope changes.
