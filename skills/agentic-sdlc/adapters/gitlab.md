# GitLab mapping

Discover instance version/tier (GitLab.com or Self-Managed), group/project, board, item types, status/label options and automation.

| Concept | Representation |
| --- | --- |
| Work item | Issue, Task, Epic or enabled type |
| Planning view | Group/project work-item or issue board |
| Priority | Configured field, label or ranking |
| Lifecycle | Work-item status or mapped board labels |
| Prerequisite / inverse | Is blocked by / Blocks |
| Hierarchy | Parent / Child |
| Change request | Merge request (MR) |
| Completion | Successful completion status and closed state as mapped |

- Status/hierarchy capabilities vary by version, tier and type. Where native statuses are unavailable, use approved mutually exclusive board labels; lists can also represent assignees, milestones or iterations. Open/closed alone is insufficient.
- If A requires B, A is blocked by B. Native blocking links require Premium/Ultimate; Relates to, mentions and checklists are not blockers. Without supported structured alternatives, automatic dependency recovery is unavailable. A disappearing blocked icon does not prove completion.
- Resolve project/group-qualified references or stable IDs; local numbers are not globally unique. Preserve templates/required fields; use the core contract in description. No assumed metadata importer.

## Change linkage

- Create new implementation MRs as drafts where supported; mark ready after applicable local validation, then verify required pipelines/checks on the current revision before moving the work item to In Review.


Associate exactly one implementation item with the MR using the platform's closing pattern (e.g. `Closes #N` or a qualified reference). Verify the native closing association, no competing active MR, default-branch target and enabled auto-close; inspect description and commits for unintended closing targets. Self-Managed patterns may differ. Plain related references do not satisfy the contract. Verify actual closure and mapped board status after merge.

## References

- [Work-item statuses and lifecycles](https://docs.gitlab.com/user/work_items/status/)
- [Issue boards](https://docs.gitlab.com/user/project/issue_board/)
- [Linked items](https://docs.gitlab.com/user/work_items/linked_items/)
- [Child items](https://docs.gitlab.com/user/work_items/child_items/)
- [Issue closing patterns](https://docs.gitlab.com/user/project/issues/managing_issues/)
- [Merge requests](https://docs.gitlab.com/user/project/merge_requests/)
