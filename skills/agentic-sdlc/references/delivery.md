# Delivery and completion

Use for authorized acceptance, approval, merge, release, deployment, verification
or work-item completion. Do not infer authority from implementation or review.

## Definition of Done

Follow project-defined delivery policy. Before marking a work item complete,
verify all applicable acceptance criteria, required checks and approvals,
merge and release/deployment/runtime verification, and completion of required
children. Distinguish change-head, merged, deployed and operator-validated
evidence. Do not bypass required checks or claim unavailable verification.

## Deliver and reconcile

- Resolve the authoritative work item, intended change request/head and planning view, required gates, current ownership and applicable permissions. Confirm authorization scope before mutations.
- Preserve traceability among work items, change requests, commits, releases and validation evidence. Verify completion linkage when applicable; use automatic completion only if policy permits and no later acceptance remains.
- Execute only authorized delivery steps in project-defined order. Verify actual merge/release/deployment state rather than treating a request or job start as success.
- Update acceptance checklists only with verified evidence, preserving wording and concurrent changes. Keep incomplete work open; do not mark parents complete until required children are complete.
- Only when all applicable requirements are met, complete the work item as authorized and set or verify mapped Done state. Re-read work item, change request and lifecycle state. If a transition fails, report actual state and remaining action.
- Investigate verified regressions and deployment failures; report actionable findings and check existing work items. If creation/refinement is authorized, use [backlog.md](backlog.md) (defect type where applicable). Otherwise propose backlog without mutation.
- If further implementation or genuine blocker management is authorized, use [implementation.md](implementation.md). Keep review-ready and delivered states distinct.
