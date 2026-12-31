# GitLab mapping

Discover instance version/tier (GitLab.com or Self-Managed), group/project, board, item types, status/label options and automation.

| Concept | Representation |
| --- | --- |
| Work item | Issue, Task, Epic or enabled type |
| Planning view | Group/project work-item or issue board |
| Priority | Configured field, label or ranking |
| Release task | Coordinating issue or work item tracking the owner-selected target version (via configured field, milestone or scoped release label). Reuse across candidates. |
| Lifecycle | Work-item status or mapped board labels |
| Prerequisite / inverse | Is blocked by / Blocks |
| Hierarchy | Parent / Child |
| Change request | Merge request (MR) |
| Bug found while testing an item | Linked or child item, as the type allows |
| Completion | Done, set by the owner; closed state as mapped |

- Status/hierarchy capabilities vary by version, tier and type. Where native statuses are unavailable, use approved mutually exclusive board labels; lists can also represent assignees, milestones or iterations. Open/closed alone is insufficient.
- If A requires B, A is blocked by B. Native blocking links require Premium/Ultimate; Relates to, mentions and checklists are not blockers. Without supported structured alternatives, confirm prerequisites with the owner. A disappearing blocked icon does not prove completion.
- Resolve project/group-qualified references or stable IDs; local numbers are not globally unique. Preserve templates/required fields; use the core contract in description.

## Change linkage

Draft/ready operations use the native MR draft status; follow the shared [implementation procedure](../references/implement-work-item.md).

Reference every item with `Related to #N` or a qualified reference in the MR description. The default closing pattern covers forms of close, fix, resolve and also implement, in descriptions and commit messages. Self-Managed patterns may differ. Items added through the MR's Work items widget or the API can close on merge without a pattern. Check that the merge request widget lists no item to close, and read the items again after merge.

Follow [reference verification](../references/deliver-change.md#reference-verification). A prerequisite is satisfied by its mapped status, not by a disappearing blocked icon.

## References

- [Work-item statuses and lifecycles](https://docs.gitlab.com/user/work_items/status/)
- [Issue boards](https://docs.gitlab.com/user/project/issue_board/)
- [Linked items](https://docs.gitlab.com/user/work_items/linked_items/)
- [Child items](https://docs.gitlab.com/user/work_items/child_items/)
- [Issue closing patterns](https://docs.gitlab.com/user/project/issues/managing_issues/)
- [Merge requests](https://docs.gitlab.com/user/project/merge_requests/)
