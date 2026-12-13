# Delivery

## Definition of Done

For tracked code implementation, Done means the intended change is merged with all applicable pre-merge acceptance criteria, checks and approvals satisfied. Release, deployment, runtime verification and coordinating items have separate acceptance lifecycles. Distinguish change-head, merged, deployed and operator evidence. Review-ready is not Done.

## Delivery

- Resolve intended item/change head, ownership and applicable gates. Execute authorized delivery steps in policy order.
- Before authorized merge, verify the one-to-one native closing relationship, completion configuration, target and all required pre-merge gates. Never merge merely because linkage exists. If closing is unsupported or policy/criteria conflict with merge completion, report and resolve with the owner before delivery; do not silently weaken the contract.
- Let native merge completion close the implementation item; closing or abandoning an unmerged request must not complete it. Prefer native board automation; do not repeat managed transitions. If automation fails, report actual state and reconcile manually only when authorized. Complete separate non-implementation items only when their own gates pass.
- Verify actual closure and tracking separately. Report pending synchronization without claiming Done or repeating successful delivery.
- Preserve item/change/commit/release traceability and update checklist only from evidence. Investigate regressions and deployment failures after merge; reuse or create separate feedback items through [backlog.md](backlog.md) when authorized, otherwise propose them. Do not reopen a successfully merged implementation item merely to track later release acceptance. Use [implementation.md](implementation.md) for authorized fixes/blocker handling.
