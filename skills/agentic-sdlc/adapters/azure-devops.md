# Azure DevOps mapping

Discover organization/project/team, Services or Server, process, WIT, workflow, board mapping and repository policy.

| Concept | Representation |
| --- | --- |
| Work item | Azure Boards work item |
| Planning view | Team backlog/board |
| Priority | Configured Priority or ranking |
| Release task | Coordinating work item tracking the owner-selected target version (via configured version field or tag). Reuse across candidates. |
| Lifecycle | State and team board mapping |
| Change request | Azure Repos pull request (PR) |
| Bug found while testing an item | Child or related Bug, as the process allows |
| Completion | Done, set by the owner; Completed-category state |

- Basic: Issue; Agile: User Story; Scrum: Product Backlog Item; CMMI: Requirement. Discover custom WITs and team-configurable Bug placement.
- State categories include Proposed, In Progress, Resolved, Completed, Removed where supported. Resolved is not necessarily Done; Removed is not successful completion. Multiple team columns/split columns may share a State; discover approved mappings for all semantic states, including Blocked. Read authoritative State and intended team board independently.
- Use required Area/Iteration Path without inventing sprints. Use native Acceptance Criteria if supported and preserve templates and required fields. Resolve organization/collection-scoped IDs and remote link capabilities.

## Relationships

Direction relative to current item:

| Target | Link | Reference name |
| --- | --- | --- |
| Prerequisite | Predecessor | System.LinkTypes.Dependency-Reverse |
| Dependent | Successor | System.LinkTypes.Dependency-Forward |
| Parent | Parent | System.LinkTypes.Hierarchy-Reverse |
| Child | Child | System.LinkTypes.Hierarchy-Forward |

Related is not a dependency. Without structured links, confirm prerequisites with the owner.

## Change linkage

Draft/ready operations use native draft/publish; follow the shared [implementation procedure](../references/implement-work-item.md).

Link every item with native PR work-item associations and read them back. Turn off Complete linked work items after merging (`transitionWorkItems`): the last choice is remembered for later PRs. Do not put a state or a fix keyword before an item ID in the PR description or commit messages, because it changes the item's state. After merge verify State and the intended team board.

Follow [reference verification](../references/deliver-change.md#reference-verification).

## References

- [Process templates](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/guidance/choose-process)
- [Work-item types and fields](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/about-work-items)
- [Workflow state categories](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/workflow-and-state-categories)
- [Board column mapping](https://learn.microsoft.com/en-us/azure/devops/boards/boards/add-columns)
- [Link types](https://learn.microsoft.com/en-us/azure/devops/boards/queries/link-type-reference)
- [PR work-item completion](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/auto-complete-work-items-pull-requests)
