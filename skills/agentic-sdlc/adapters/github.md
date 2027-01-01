# GitHub mapping

Discover repository, Projects v2 board, field IDs/options and automation.

| Concept | Representation |
| --- | --- |
| Work item | Issue |
| Planning view | Projects v2 item |
| Type / priority | Issue Type / Project Priority. GitHub's default types are Task, Bug and Feature. Without an Epic or Release type the title prefix carries it |
| Release task | When supported, store the owner-selected stable target (e.g. `v1.0.1`) in the `Release version` Project text field. Keep the same issue for all candidates. |
| Lifecycle | Project Status (Ready may be Todo) |
| Prerequisite / inverse | Blocked by / Blocking |
| Hierarchy | Parent issue / Sub-issues |
| Bug found while testing an item | Sub-issue of that item. If the bug already has a parent or affects several items, keep its parent and mention the item instead |
| Change request | Pull request (PR) that mentions the issue with `Refs #N` |
| Completion | Done, set by the owner; issue closed as completed |

## Backlog metadata

Set Issue Type and relationships on the issue. Set Priority and any required project metadata on the intended Project item. Verify enabled options and relationship direction before writing, then read back each change. Keep this metadata in native fields. If a write is unavailable, report the specific field or relationship that still needs an update.

### Native API primitives

Route repository-scoped commands through the session's declared repository CLI wrapper when configured, and Projects v2 commands through the authorized Project CLI; never fall back to unauthorized personal credentials when an agent identity is declared. Where `gh issue` flags do not expose native fields, use GraphQL or REST directly:

| Capability | Native GraphQL / REST primitive |
| --- | --- |
| Issue Type | GraphQL `Issue.issueType` and `updateIssueIssueType` (or REST issue `type`) |
| Parent / Sub-issues | GraphQL `Issue.parent`, `Issue.subIssues`, `addSubIssue` and `removeSubIssue` |
| Blocked by / Blocking | REST `/repos/{owner}/{repo}/issues/{issue_number}/dependencies/blocked_by` (POST body `issue_id` is the integer database ID, not the issue number) or GraphQL `Issue.blockedBy` / `Issue.blocking` with `addBlockedBy` / `removeBlockedBy` |
| Project fields | `gh project item-list` / `gh project item-edit` or GraphQL `updateProjectV2ItemFieldValue` |
| Closing associations | GraphQL `PullRequest.closingIssuesReferences`, which must stay empty. It does not list closing keywords in commit messages |

## Change linkage

Draft/ready operations: use `<gh-cmd> pr create --draft` and `<gh-cmd> pr ready` (via the active identity wrapper when declared, otherwise native `gh`), or equivalent platform API calls. Follow the shared [implementation procedure](../references/implement-work-item.md).

Mention every item the PR serves with `Refs #N`, or `Refs owner/repo#N` across repositories, in the PR description. Do not use a closing keyword (any form of close, fix or resolve, with or without a colon) before an issue number in the PR description, commit messages or the merge or squash message, and do not link the issue through Development: both close it when the PR merges into the default branch. Follow [reference verification](../references/deliver-change.md#reference-verification). After merge verify that each issue is still open and read its Project status.

Closed-item automation belongs to the owner's move to Done. Where native issue statuses or Project sync are enabled, check whether a move to Done closes the issue and whether other automations change the status early. GitHub keeps showing a Blocked by link until the prerequisite closes: read its Project status to decide whether it is satisfied. Automation can move a status early, so confirm In review from the recorded test result.
