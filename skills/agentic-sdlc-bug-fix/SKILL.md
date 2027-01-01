---
name: agentic-sdlc-bug-fix
description: Fix a reported defect, resolve the bugs of a QA run, or fix all confirmed bugs in a project or module and retest them.
---

# Fix bugs

Apply the [shared agreement](../agentic-sdlc/references/shared.md). For a specific defect stay within its scope. Otherwise inventory all open bugs in the requested scope across pages and modules, in Backlog as well as Ready. Bugs In review already have a verified fix. Leave Blocked ones unless their situation changed. For a QA run include its confirmed findings that were never filed. Reconcile duplicates, existing fixes and ownership. Preserve each report's expected behavior.

Reproduce safely or verify from reliable evidence. Every [confirmed bug](../agentic-sdlc/references/implement-work-item.md#before-acting) gets fixed, most severe first. Leave uncertain reports, environment failures and enhancements out and say why. Address shared causes together and keep a regression test for each fix where practical. Combine fixes, even across unrelated screens, when they can be verified and deployed together. Separate the others. Continue independent batches within the same request.

Execute the [delivery lifecycle](../agentic-sdlc/SKILL.md#delivery-lifecycle) for each batch: [implement](../agentic-sdlc/references/implement-work-item.md) with [code review](../agentic-sdlc-code-review/SKILL.md), then [deliver](../agentic-sdlc/references/deliver-change.md) with [product test](../agentic-sdlc-product-test/SKILL.md) in Retest mode as authorized. After deployment independently retest each original symptom, recovery and adjacent behavior.

Record the cause when verified, the fix and the retest result in the bug. Move a bug that passes its retest to In review. If the bug failed a criterion of another item, return to that item and finish its remaining criteria. When a retest fails, record the attempt and try a different fix. Count attempts recorded in the bug, including earlier sessions. After two failed retests mark it Blocked with both attempts and continue with the others.

Account for every report including blocked, deferred and unreproduced defects. Lack of reproduction alone cannot establish a fix.
