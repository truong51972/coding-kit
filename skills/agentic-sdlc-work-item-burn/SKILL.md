---
name: agentic-sdlc-work-item-burn
description: Burn work items continuously. Select and deliver confirmed bugs and Ready features and tasks from a board, Epic, module or seed item until none are left. Also use for requests to burn the backlog.
---

# Burn work items

Apply the [shared agreement](../agentic-sdlc/references/shared.md) and the [lifecycle states](../agentic-sdlc/references/implement-work-item.md#lifecycle). When the request names a fixed set of items, keep exactly that set. Otherwise work through the named scope, or the whole board when none is named.

## Select

- **Eligible**: confirmed bugs that still need a fix, in Backlog or Ready, and features and tasks in Ready. Prerequisites are satisfied or deliverable earlier in the same change, and nobody else has claimed the item. Check prerequisites transitively. Resume an unclaimed item that an interrupted run left In progress before starting new work.
- **Already handled**: skip anything In review, Blocked, or waiting for merge, deployment or a test. An open bug whose fix passed its retest is finished work. Return to a blocked or unreproduced item only when new evidence, a new revision or a decision changes its situation.
- **Not eligible**: `[EPIC]` and `[RELEASE]` items. Pick the children of an Epic, not the Epic. Leave Backlog features and tasks for the owner and list the relevant ones.
- **Unconfirmed bugs**: reproduce them first. If that fails, record what was tried on the bug and move on.
- **Order**: first whatever breaks the default branch or the shared environment, then bugs that fail a criterion of an item in progress, then native priority. At equal priority take the bug.

Survey the eligible scope, including subsequent pages and linked work. Follow the user journey across item boundaries and inspect the owning source. Deliver related items in one change when they serve the same outcome or share implementation and acceptance paths. A shared label alone is weak evidence. Defer work that needs a separate deployment, decision or release.

## Loop

1. Take the next item or group through the [delivery lifecycle](../agentic-sdlc/SKILL.md#delivery-lifecycle). For a bug also apply [bug fix](../agentic-sdlc-bug-fix/SKILL.md).
2. While checks, a deployment or a test is pending, continue with an independent item in an isolated worktree. Do not start work that overlaps an unmerged change.
3. After each merge and test round read the board again. New bugs and newly Ready items join the selection.
4. Do not wait for the owner to accept items in review. Continue with the next one.

Stop when a full pass over the scope finds nothing eligible, when every remaining item needs the owner, or when the default branch or shared environment stays broken after the recovery in [delivery](../agentic-sdlc/references/deliver-change.md#merge). When [merging](../agentic-sdlc/references/shared.md#authority-and-trust) is out of scope or needs the owner, take one item or group, start nothing else and stop when its change waits for merge, unless the user asked for more. Checks that are still running are not such a case.

Report items in review, bugs filed and fixed, blocked items with the needed decision, skipped candidates and incomplete visibility.
