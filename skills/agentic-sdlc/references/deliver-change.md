# Deliver change

## Definition of Done

Delivery is Done only after applicable implementation, review, CI, merge, deployment and acceptance gates pass with no blocking findings. Native tracker closure at merge records implementation status only. Keep delivery pending until verification finishes. Release and coordinating items retain their own contracts.

## Linkage verification

Before delivery of tracked changes, verify every invariant below using adapter-level native evidence (description text or ordinary mentions alone are insufficient):

- The complete set of native closing targets matches the approved implementation set, excluding coordinating parents and release tasks.
- Every member has no competing active change request, no unintended closing target, and valid target-branch and auto-completion settings.
- Linkage is rechecked after any change affecting it, including commits, description, manual links, target branch, merge method or message, and completion settings.

Handle readback outcomes as follows:

- **Verified**: proceed with the applicable gate.
- **Pending synchronization**: perform bounded readback retries or cross-check authoritative native evidence; do not blindly repeat writes.
- **Confirmed mismatch**: reconcile if authorized and read back again; missing or extra targets block delivery.
- **Unknown or unavailable**: distinguish unverified state from a confirmed unsupported capability. Continue otherwise authorized coding, but do not deliver until linkage and completion are verified.

## Delivery

1. Resolve intended item/change head, ownership, authorization and applicable gates; follow policy order.
2. Before authorized merge, verify linkage, completion configuration, target and required pre-merge gates on the intended revision. If capability or policy conflicts with merge completion, resolve with the owner; never silently weaken the contract.
3. Let native merge completion close the implementation item. Closing or abandoning an unmerged request must not complete it. Prefer native board automation; do not repeat managed transitions. If automation fails, report actual state and reconcile manually only when authorized.
4. Verify actual closure and tracking for each member separately. Reconcile partial closure without repeating the merge. Report pending synchronization without claiming Done or repeating successful delivery.
5. Preserve item/change/commit/release traceability; update checklist only from evidence. Investigate regressions or deployment failures after merge; reuse or create separate feedback items through [bug reporting](../../agentic-sdlc-bug-create/SKILL.md) when authorized, otherwise propose them. Do not reopen a successfully merged implementation item merely to track later release acceptance. Use [implementation](implement-work-item.md) for authorized fixes/blockers.

## Verify acceptance

For runtime changes, follow the authorized deployment path. Use native completion events when available. Verify the target environment, deployed revision containing the merged change, and readiness. Record the actual build under test. If deployment is pending, failed or unidentifiable, report that state and withhold acceptance. Resume from verified evidence when available.

Automatically run [product test](../../agentic-sdlc-product-test/SKILL.md) in Targeted mode with the original goals, environment, build, role and data permissions. For fixes use Retest with the reported conditions. Withhold implementation hints. Confirm the runtime revision again after testing. Recheck affected outcomes if the build changed. For changes without runtime impact use applicable artifact or contract checks and explain why deployment testing does not apply.

Report each criterion separately. Blocked or partial coverage stays pending. On a confirmed defect, preserve evidence and return to implementation within authority. After merge use a linked follow-up change, repeat review, CI and delivery, then retest. Propose any unauthorized follow-up or unrelated findings separately.
