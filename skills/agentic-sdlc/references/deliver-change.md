# Deliver change

Integrate forward: merge reviewed work, test it where it runs and fix what testing finds with the next change. A merge or a deployment is not acceptance. The item stays open until the owner accepts it.

## Reference verification

Before merge verify with the adapter's native evidence:

- The change references every item it serves, without closing or completing any of them.
- Nothing that takes effect on merge would close an item: description, commits, merge or squash message, native closing links and completion options.
- No item has a competing active change.

Recheck after any change to commits, description, links, merge message or completion options. Remove an unintended closing effect and read back. If the effect cannot be determined, resolve it before merging. If a merge closes an item anyway, reopen it, restore its state and report it.

## Merge

1. Confirm merge authority, target branch and required gates on the current revision. If the default branch moved in a way that affects the change, update it and repeat the affected checks.
2. Merge with the project's method. Verify the merged revision and the default branch's own checks.
3. If the default branch or its deployment breaks, stop merging other work and fix it forward first. Revert only when the breakage blocks other work and no quick fix exists. If neither restores it, stop and report.

## Test in the target environment

1. Follow the project's deployment path and wait for its completion event or one bounded wait. Find the environment and its deployed revision yourself: pipeline configuration, deployment records, project documentation, a version endpoint or an image tag. Verify readiness and that the deployed build contains the merged revision. When the product does not show its revision, use the latest successful deployment record of that environment and account for later deployments, rollbacks and unfinished rollouts. An older successful record proves nothing about the current build. Ask the owner once for what none of these show, and name the environment and the way to read its revision in the summary comment so later rounds can reuse it. If deployment is pending, failed or unidentifiable, report that and withhold results. Continue independent work meanwhile.
2. Run [product test](../../agentic-sdlc-product-test/SKILL.md) with a fresh tester where possible: Targeted for new capabilities, Retest for fixes. Give the original criteria, environment, build, role and data permissions, without implementation hints. One round may cover several items deployed together.
3. Continuous deployment may replace the build during a test. Record the build at the start and at the end. If it changed, recheck only the outcomes the new commits could affect.
4. For changes without runtime impact use artifact or contract checks and say why deployment testing does not apply.

## Record the result

- **Passed**: add the summary comment and tick the verified criteria. Move the item to In review when it meets the [lifecycle](implement-work-item.md#lifecycle) definition.
- **Failed**: file each new confirmed defect once through [bug create](../../agentic-sdlc-bug-create/SKILL.md) and link it to the item. A bug that fails a criterion keeps the item In progress: resolve it through [bug fix](../../agentic-sdlc-bug-fix/SKILL.md). An unrelated bug joins the normal queue and does not hold the item. A passed retest settles the symptom only: then complete every original criterion that is untested or affected by the fix.
- **Failed retest of a known bug**: record the attempt in that bug and return to the bug fix run that requested it. Do not file it again or start another run for the same symptom.
- **Incomplete**: list what is untested and why. When work must stop here, put the merged revision, environment, remaining criteria and next step in the summary comment.

Never set Done or close the item. Preserve links between item, bugs, changes, commits and releases.
