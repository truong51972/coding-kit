# Record a work item

## Title and type

Start every work item title with its type, then a concise outcome or symptom.

| Prefix | Use for |
| --- | --- |
| `[EPIC]` | A shared outcome delivered through several items. Never implemented directly |
| `[FEATURE]` | A new or improved capability |
| `[TASK]` | Technical work or a separately verifiable part of a larger item |
| `[BUG]` | A defect against agreed behavior |
| `[RELEASE]` | One product version and its candidates |

For example: `[FEATURE] Export filtered evaluation results`.

Also set the native type where one exists. If prefix and native type disagree, correct the wrong one or report it. Judge older items without a prefix by their native type and content, and do not retitle items outside the request. A title convention defined by the repository takes precedence. Change request titles follow the repository's commit convention, not these prefixes. Ignore prefixes when searching for duplicates.

## Create and verify

Write only the authorized items. Preserve acceptance evidence and obtain owner
approval before changing an existing contract. For batches, reconcile each
proposed item with its tracker record before retrying. Verify parent and
dependency links once the target items exist. Report gaps separately.

Record planned migrations and breaking changes on the item.

Write and verify metadata through native tracker fields and relationships. Report any unavailable write and the action needed to complete it. Reuse verified metadata.

Verify creation, planning-view membership and metadata separately. Keep new items in Backlog. The owner moves features and tasks to Ready, or authorizes it. Confirmed bugs need no approval to be fixed. Creating or refining an item does not start its implementation.
