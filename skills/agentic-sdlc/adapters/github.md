# GitHub mapping

Discover repository, Projects v2 board, field IDs/options and automation.

| Concept | Representation |
| --- | --- |
| Work item | Issue |
| Planning view | Projects v2 item |
| Type / priority | Enabled Issue Type (`Bug` for bug reports) / Project Priority |
| Story points | Verified numeric Project Estimate field when enabled. Read back each value. The pending properties importer does not accept estimates. |
| Compatible changes | When supported, assign the same nonempty `Delivery group` Project text value only to children of one parent that may ship, validate and roll back together. Every dependency inside that group must be satisfiable in one PR. Leave unrelated tasks blank. |
| Release task | When supported, store the owner-selected stable target (e.g. `v1.0.1`) in the `Release version` Project text field. Keep the same issue for all candidates and exclude it from PR closing targets. |
| Lifecycle | Project Status (Ready may be Todo) |
| Prerequisite / inverse | Blocked by / Blocking |
| Hierarchy | Parent issue / Sub-issues |
| Change request | Pull request (PR), linked through Development |
| Completion | Issue closed as completed; mapped Done |

## Backlog metadata import

Prefer native fields. If a verified registered coordinator supports pending metadata import and native writes are unavailable, read [the GitHub import contract](github-backlog-import.md). Otherwise report missing capability; do not emit fallback syntax.

## Change linkage

Draft/ready operations: `gh pr create --draft` and `gh pr ready` are example native commands, not required tooling. Follow the shared [implementation procedure](../references/implement-work-item.md).

Link every approved implementation issue through Development or repeat a supported closing keyword per issue in the PR description (`Closes #N`, or `Closes owner/repo#N` across repositories). Read actual closing associations (e.g. `closingIssuesReferences` and Development), competing active PRs, target default branch and repository auto-close setting. `Refs #N` and ordinary mentions are not sufficient. Follow [linkage verification](../references/deliver-change.md#linkage-verification); do not retarget or change settings without authorization. After merge, verify issue closure as completed and Projects status separately; prefer built-in closed-item automation. Native Blocked by relationships must target issues closed as completed for automatic recovery.
