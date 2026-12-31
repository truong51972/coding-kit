# GitHub mapping

Discover repository, Projects v2 board, field IDs/options and automation.

| Concept | Representation |
| --- | --- |
| Work item | Issue |
| Planning view | Projects v2 item |
| Type / priority | Enabled Issue Type (`Bug` for bug reports) / Project Priority |
| Release task | When supported, store the owner-selected stable target (e.g. `v1.0.1`) in the `Release version` Project text field. Keep the same issue for all candidates and exclude it from PR closing targets. |
| Lifecycle | Project Status (Ready may be Todo) |
| Prerequisite / inverse | Blocked by / Blocking |
| Hierarchy | Parent issue / Sub-issues |
| Change request | Pull request (PR), linked through Development |
| Completion | Issue closed as completed; mapped Done |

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
| Closing associations | GraphQL `PullRequest.closingIssuesReferences`; default branch from `Repository.defaultBranchRef`. The repository auto-close setting has no documented API field: confirm it from an earlier merged PR that closed its linked issue, or from the owner. Verify actual closure after merge |

## Change linkage

Draft/ready operations: use `<gh-cmd> pr create --draft` and `<gh-cmd> pr ready` (via the active identity wrapper when declared, otherwise native `gh`), or equivalent platform API calls. Follow the shared [implementation procedure](../references/implement-work-item.md).

Link every approved implementation issue through Development or repeat a supported closing keyword per issue in the PR description (`Closes #N`, or `Closes owner/repo#N` across repositories). Read actual closing associations (e.g. `closingIssuesReferences` and Development), competing active PRs and target default branch. `Refs #N` and ordinary mentions are not sufficient. Follow [linkage verification](../references/deliver-change.md#linkage-verification); do not retarget or change settings without authorization. After merge, verify issue closure as completed and Projects status separately; prefer built-in closed-item automation. A Blocked by prerequisite is satisfied only when its issue is closed as completed.
