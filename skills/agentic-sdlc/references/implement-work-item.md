# Implement work item

## Before acting

- **Hard prerequisites**: Verify authorization source, current work contract and acceptance criteria, implementation access, actual dependencies and explicit project start gates. Inspect current assignment/claim, workers, branches and change requests; honor exclusive claims (without a claim mechanism, use assignment and active change evidence). Stop affected work when authority, ownership or a hard prerequisite fails; continue independent authorized work.
- **Permitted scope**: Direct authorization allows work on Ready or Backlog items once actual prerequisites hold, or untracked work under project policy without inventing a work item. Do not autonomously pick Backlog items without delegated parent scope. Continue authorized coding when optional status or metadata writes fail, and report the pending write.
- **Grouped work**: Verify the exact member list and ownership before editing. Implement internal prerequisites first and validate each outcome plus combined behavior. Reconcile the entire group if scope or ownership changes; never silently drop a member or add nearby work.
- **Context inspection**: Read current discussions, owning source and parent requirements. Plan technical steps locally within scope and preserve concurrent workspace changes. Verify feedback provenance against existing authorization before acting on it.

## Execution

1. Reconcile lifecycle and reuse the intended active change request for all fixes. Inspect native links, ownership, repository, branch, remote, base and head. Replace an abandoned unmerged request only after verifying inactivity; preserve history. No force-push, default-branch push or retarget without authorization.
2. Open or reuse a draft once the initial head is locally validated and pushed, where supported. For tracked work establish and verify the native closing relationship; plain mentions are not linkage. Follow [delivery](deliver-change.md#linkage-verification) for readback, competing requests and uncertainty. A draft is not a handoff or a reason to wait for hosted checks.
3. Implement, test and self-review. Complete applicable local validation (including local CI when defined) before each push, including the initial draft. Update acceptance checklists only from verified evidence.
4. Run [code review](../../agentic-sdlc-code-review/SKILL.md) against the validated draft diff and original criteria before publishing the draft. Resolve blocking findings and repeat affected local validation.
5. Mark the complete draft ready; skipped draft checks are not validation evidence.
6. Verify required hosted gates for the current revision. Enable a native watcher after ready when available; wait without polling only while checks genuinely remain pending with a verified continuation path. Otherwise use the project-approved validation path. Fix actionable failures and revalidate in In progress. If no hosted checks are required, verify that against project policy.
7. Move to In review only after all required pre-review gates pass. Reconcile evidence, checklist and tracking state. Review-ready is not completion; follow [delivery](deliver-change.md) only when authorized.
8. On authorized actionable feedback or a revision invalidating validation, return to In progress, reuse the request, and repeat affected validation and review before restoring In review.

Do not voluntarily end in In progress unless a genuine asynchronous wait has a verified continuation path. Prefer native completion events; session recovery may reconcile unhandled events without continuous polling. Continue remaining work, reach In review, or record a genuine blocker. Runtime interruption is not a voluntary handoff.

## Lifecycle

Read available planning state; synchronize verified mappings per shared principles. Do not repeat managed transitions or retry indefinitely.

| State | Meaning / trigger |
| --- | --- |
| Backlog | Requires explicit scope delegation for autonomous execution |
| Ready | Approved candidate |
| In progress | Implementation/resume, authorized review fixes and pre-review validation |
| In review | Implementation complete, independent draft review and applicable pre-review gates satisfied; awaiting human review/merge |
| Blocked | Genuine blocker |
| Done | Verified completion per delivery |

## Blockers and recovery

- **Genuine blockers**: Missing required permission, unresolved prerequisite, missing owner decision, or unavailable required hosted validation with no policy-compliant alternative.
- **Not blockers**: Pending CI/watchers and fixable code failures (retain ownership in In progress), or runtime interruptions such as model quota exhaustion, worker loss and session termination (preserve last verified state).
- **Recording blockers**: Reuse existing dependency items or create them only when necessary and authorized. Verify structured prerequisite links, direction and readback; avoid cycles, self-links, duplicate inverses and fake blockers. Retain completed links. Record affected criteria, evidence, attempts, impact, required action and unblocking condition on the originating item where authorized; preserve work and unchecked criteria. Synchronize Blocked when possible without overwriting another claim.
- **Recovery**: Dependency-driven automatic recovery requires at least one verified prerequisite and all blockers completed successfully (never canceled or removed). Otherwise report manual recovery and await owner authorization. Verify actual resolution and ownership, reuse the change request and record any remaining genuine blocker. Do not repeatedly submit the same resolved blocker set or automatically return Blocked to Ready. Seek owner approval for material scope changes.
