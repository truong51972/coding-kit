# Deliver change

## Definition of Done

For tracked code implementation, Done means the intended change is merged with all applicable pre-merge acceptance criteria, checks and approvals satisfied. Release, deployment, runtime verification and coordinating items complete only when their own contract and gates pass; do not infer their completion from merge. Review-ready is not Done.

## Linkage verification

Compare the complete set of native closing targets with the approved implementation set. Missing, extra or unreadable targets prevent delivery. Exclude coordinating parents and release tasks. For each member, check for competing active requests and unintended closing targets, and verify target and completion configuration. Recheck after changes affecting linkage, target or completion settings. The adapter supplies platform evidence; description text or ordinary references alone are insufficient.

- Verified: proceed with the applicable gate.
- Pending synchronization: perform bounded readback retries or cross-check authoritative native evidence; do not blindly repeat writes.
- Confirmed mismatch: reconcile if authorized and read back again.
- Unknown/unavailable: distinguish unverified state from a confirmed unsupported capability. Continue otherwise authorized coding, but do not deliver until linkage and completion are verified.

## Delivery

1. Resolve intended item/change head, ownership, authorization and applicable gates; follow policy order.
2. Before authorized merge, verify linkage, completion configuration, target and required pre-merge gates on the intended revision. If capability or policy conflicts with merge completion, resolve with the owner; never silently weaken the contract.
3. Let native merge completion close the implementation item. Closing or abandoning an unmerged request must not complete it. Prefer native board automation; do not repeat managed transitions. If automation fails, report actual state and reconcile manually only when authorized.
4. Verify actual closure and tracking for each member separately. Reconcile partial closure without repeating the merge. Report pending synchronization without claiming Done or repeating successful delivery.
5. Preserve item/change/commit/release traceability; update checklist only from evidence. Investigate regressions or deployment failures after merge; reuse or create separate feedback items through [backlog](manage-backlog.md) when authorized, otherwise propose them. Do not reopen a successfully merged implementation item merely to track later release acceptance. Use [implementation](implement-work-item.md) for authorized fixes/blockers.
