# Azure DevOps mapping

Discover organization/project/team, Services or Server, process, WIT, workflow, board mapping and repository policy.

| Concept | Representation |
| --- | --- |
| Work item | Azure Boards work item |
| Planning view | Team backlog/board |
| Priority | Configured Priority or ranking |
| Release task | Coordinating work item tracking the owner-selected target version (via configured version field or tag). Reuse across candidates and exclude from PR completion links. |
| Lifecycle | State and team board mapping |
| Change request | Azure Repos pull request (PR) |
| Completion | Successful Completed-category state; mapped Done |

- Basic: Issue; Agile: User Story; Scrum: Product Backlog Item; CMMI: Requirement. Discover custom WITs and team-configurable Bug placement.
- State categories include Proposed, In Progress, Resolved, Completed, Removed where supported. Resolved is not necessarily Done; Removed is not successful completion. Multiple team columns/split columns may share a State; discover approved mappings for all semantic states, including Blocked. Read authoritative State and intended team board independently.
- Use required Area/Iteration Path without inventing sprints. For feature and task items, Description holds Objective, Scope, Expected. Use native Acceptance Criteria if supported and preserve templates and required fields. Resolve organization/collection-scoped IDs and remote link capabilities.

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

Draft/ready operations use native draft/publish; follow the shared [implementation procedure](../references/implement-work-item.md).

Link the implementation work item or every member of an authorized group using native PR work-item associations (or a verified cross-system closing integration); read back the association and check for competing active PRs. Enable Complete linked work items after merging (`transitionWorkItems`) as authorized and verify the configured transition reaches successful completion, not merely Resolved. Avoid incidental transition keywords or extra linked items. Verify state/reason, intended team board and PR result independently.

Follow [linkage verification](../references/deliver-change.md#linkage-verification) for pending or unverified readback.

## References

- [Process templates](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/guidance/choose-process)
- [Work-item types and fields](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/about-work-items)
- [Workflow state categories](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/workflow-and-state-categories)
- [Board column mapping](https://learn.microsoft.com/en-us/azure/devops/boards/boards/add-columns)
- [Link types](https://learn.microsoft.com/en-us/azure/devops/boards/queries/link-type-reference)
- [PR work-item completion](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/auto-complete-work-items-pull-requests)
