---
name: agentic-sdlc-work-item-burn
description: Burn Ready work items. Select and deliver features, tasks and bugs from a board, Epic, module or seed item. Also use for requests to burn the backlog.
---

# Burn work items

Apply the [shared agreement](../agentic-sdlc/references/shared.md). When the request names a fixed set of items, keep exactly that set and proceed directly to the [delivery lifecycle](../agentic-sdlc/SKILL.md#delivery-lifecycle). Otherwise start from the requested seed or the highest-priority eligible item, whatever its type.

Eligible items are Ready features, tasks and bugs inside the requested scope, with prerequisites met or deliverable earlier in the same change, and no competing claim. Exclude coordinating parents and release tasks. Naming a scope does not approve its Backlog items: list the relevant ones and ask the owner to move them to Ready. An item the user names directly may be worked on from any state once its prerequisites hold. Skip a blocked candidate and continue with independent eligible work.

For a selected bug also apply [bug fix](../agentic-sdlc-bug-fix/SKILL.md). Leave requests that only concern defects to that skill.

Survey the eligible scope, including subsequent pages and linked work. Follow the user journey across issue boundaries. Look for complementary items, shared implementation and acceptance paths that would otherwise require revisiting the same work. Inspect owning source before settling the group. Reconsider related candidates when existing behavior makes integration easier than expected.

Include compatible work that completes the outcome. A shared label alone is weak evidence. Check prerequisites transitively. Include a prerequisite in the change only when it can be implemented and verified before its dependent. Defer work needing a separate deployment, decision or release. Report incomplete visibility and material exclusions.

Confirm membership against authorization and existing changes. Execute the [delivery lifecycle](../agentic-sdlc/SKILL.md#delivery-lifecycle) in this session: [implement](../agentic-sdlc/references/implement-work-item.md), run [code review](../agentic-sdlc-code-review/SKILL.md) before marking ready, then [deliver and verify](../agentic-sdlc/references/deliver-change.md) with [product test](../agentic-sdlc-product-test/SKILL.md) as authorized. Prefer a common change request where supported. Verify each outcome and the combined journey, then stop. Continue to another group only on request.
