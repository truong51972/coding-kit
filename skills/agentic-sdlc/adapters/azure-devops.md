# Azure DevOps mapping

Discover organization/project/team, Services or Server, process, WIT, workflow, board mapping and repository policy.

| Concept | Representation |
| --- | --- |
| Work item | Azure Boards work item |
| Planning view | Team backlog/board |
| Priority | Configured Priority or ranking |
| Lifecycle | State and team board mapping |
| Change request | Azure Repos pull request (PR) |
| Completion | Successful Completed-category state; mapped Done |

- Basic: Issue; Agile: User Story; Scrum: Product Backlog Item; CMMI: Requirement. Discover custom WITs and team-configurable Bug placement.
- State categories include Proposed, In Progress, Resolved, Completed, Removed where supported. Resolved is not necessarily Done; Removed is not successful completion. Multiple team columns/split columns may share a State; discover approved mappings for all semantic states, including Blocked. Read authoritative State and intended team board independently.
- Use required Area/Iteration Path without inventing sprints. Description holds Objective, Scope, Expected; use native Acceptance Criteria if supported. Preserve templates/required fields. Resolve organization/collection-scoped IDs and remote link capabilities. No assumed metadata importer.

## Relationships

Direction relative to current item:

| Target | Link | Reference name |
| --- | --- | --- |
| Prerequisite | Predecessor | System.LinkTypes.Dependency-Reverse |
| Dependent | Successor | System.LinkTypes.Dependency-Forward |
| Parent | Parent | System.LinkTypes.Hierarchy-Reverse |
| Child | Child | System.LinkTypes.Hierarchy-Forward |

Related is not a dependency. Without required structured links or eligibility mapping, automatic dependency recovery is unavailable.

## Change linkage

Use native work-item/PR associations or verified cross-system links. PR completion options and state/closing keywords can transition linked items according to repository/workflow settings. Enable only under core completion conditions; otherwise disable linked-item completion as authorized and avoid transition keywords/commit mentions. Verify state/reason, intended team board and PR result independently.

## References

- [Process templates](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/guidance/choose-process)
- [Work-item types and fields](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/about-work-items)
- [Workflow state categories](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/workflow-and-state-categories)
- [Board column mapping](https://learn.microsoft.com/en-us/azure/devops/boards/boards/add-columns)
- [Link types](https://learn.microsoft.com/en-us/azure/devops/boards/queries/link-type-reference)
- [PR work-item completion](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/auto-complete-work-items-pull-requests)
