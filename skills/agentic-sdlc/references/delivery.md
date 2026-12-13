# Delivery and completion

Use for authorized acceptance, approval, merge, release, deployment, verification or issue completion. Do not infer authority to merge, deploy or close from implementation or review authorization.

## Definition of Done

Follow repository-defined delivery policy. Before marking a work item complete, verify all applicable acceptance criteria, required checks and approvals, merge and release/deployment/runtime verification, and completion of required children. Distinguish PR-head, merged, deployed and operator-validated evidence. Do not bypass required checks or claim unavailable verification.

## Deliver and reconcile

- Resolve the authoritative issue, intended PR/head and project item, required gates, current ownership and applicable permissions. Confirm the scope of authorization before performing a delivery mutation.
- Preserve traceability among issues, PRs, commits, releases and validation evidence. Verify native closing linkage when applicable; use automatic closure only if repository policy permits and remaining acceptance does not require later verification.
- Execute only the authorized delivery steps in repository-defined order. Verify actual merge/release/deployment state rather than treating a request or job start as success.
- Update acceptance checklists only with verified evidence, preserving wording and concurrent changes. Keep incomplete work open; do not mark a parent complete until required children are complete.
- Only when all applicable requirements are met, close the issue as authorized and set or verify the mapped Done status. Re-read issue, PR and project status. If a transition fails, report the actual state and remaining action; do not silently advance it.
- Investigate verified regressions and deployment failures; report actionable findings and check existing issues. If creation/refinement is authorized, use [backlog.md](backlog.md) (Bug where applicable). Otherwise propose the backlog without mutation.
- If further implementation or genuine blocker management is authorized, use [implementation.md](implementation.md). Keep review-ready and delivered states distinct.
