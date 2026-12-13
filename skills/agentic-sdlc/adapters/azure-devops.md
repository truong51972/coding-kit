# Azure DevOps work management mapping

Load only when verified project context identifies Azure Boards or Azure Repos
as the relevant system. Discover organization, project, team, process (Basic,
Agile, Scrum, CMMI or custom), work-item type, workflow, board mapping,
permissions and repository policies. Services and Server capabilities may differ.

| SDLC concept | Azure DevOps representation |
| --- | --- |
| Work item / work contract | Azure Boards work item |
| Planning and execution view | Team backlog / board |
| Work item type | Enabled WIT (e.g. Issue, User Story, PBI, Requirement, Task, Bug) |
| Priority | Configured Priority field or backlog ranking |
| Lifecycle state | Work-item State and authorized team board mapping |
| Prerequisite / inverse | Predecessor / Successor |
| Parent / child | Parent / Child |
| Change request | Azure Repos pull request (PR) |
| Completion | Verified successful Completed-category state and mapped Done |

## Lifecycle and metadata

- Resolve the actual process and WIT before choosing fields and states. Default
  requirements differ: Basic uses Issue, Agile User Story, Scrum Product
  Backlog Item, CMMI Requirement. Bug backlog placement is team-configurable.
  Do not impose a process or assume every type supports the same fields.
- Map core semantic states to the configured workflow and team board. Azure
  Boards state categories include Proposed, In Progress, Resolved, Completed
  and Removed where supported. Exact state names vary; Resolved is not
  necessarily Done, and Removed is not successful completion. Board columns
  and split-column completion may be team-specific and several columns can
  share a State. Read back the authoritative state and intended team's board
  mapping; never treat a column alone as exclusive ownership.
- Discover how the team distinguishes Backlog from Ready and In progress from
  In review, and how it records Blocked. Use existing approved mappings
  (including custom fields/columns when appropriate). Do not guess a default
  six-state mapping or change the process/board configuration to make one.
- Synchronize State/board mapping when authorized and supported. Tracking-only
  mapping, team board access or state-write failures do not independently stop
  authorized execution or delivery. Report actual state or unknown, and honor
  explicit project gates and actual ownership/dependencies.
- Use enabled Priority and applicable native fields, including required Area
  Path and Iteration Path, without inventing a sprint or changing team scope.
  Use Description for Objective, Scope and Expected; put acceptance criteria
  in the native Acceptance Criteria field when supported, otherwise in the
  work contract. Preserve required fields and project templates.
- Work items normally use IDs within their organization/collection. Resolve
  actual target IDs, organization/project and link capabilities, especially
  for cross-organization or remote relationships.
- Verify creation, expected team backlog/board visibility and native writes.
  Do not assume any Backlog Properties importer; only use an explicitly
  documented project-specific fallback. Otherwise report missing writes.

## Relationships

Use structured link types with direction relative to the current item:

| Current item's relationship to target | Link label | Reference name |
| --- | --- | --- |
| Current requires target | Predecessor | System.LinkTypes.Dependency-Reverse |
| Current blocks target | Successor | System.LinkTypes.Dependency-Forward |
| Target is current's parent | Parent | System.LinkTypes.Hierarchy-Reverse |
| Target is current's child | Child | System.LinkTypes.Hierarchy-Forward |

A Related link is not a dependency. Verify relationship direction, native
read-back and supported hierarchy; do not duplicate inverse links.
For dependency-driven recovery, verify at least one predecessor, successful
completion of every predecessor (not removal or cancellation), actual
resolution and ownership. If required structured links or eligibility mapping
are unavailable, report manual recovery and do not dispatch automatically.
Directly authorized execution follows actual prerequisites, not board state alone.

## Change linkage and completion

Use native work-item/PR associations and verify the linked work items and PR
head. For cross-system reviews, use the verified integration or explicit
traceable links; do not assume a mention updates a work item.

Azure Repos can transition linked work items when a PR completes, including
through the linked-work-item completion option and state/closing keywords in
the PR description. Repository settings and workflow rules affect behavior.
Only enable completion or use state-transition syntax when authorized and
the applicable acceptance gates permit it. If verification remains after merge,
disable linked-work-item completion for that PR as authorized and avoid
transition keywords or commit mentions that cause premature completion.
Check actual work-item state and reason, team board, PR result and remaining
acceptance evidence after completion; do not assume automation succeeded.

This mapping grants no permissions and defines no authentication, scheduling
or runtime recovery mechanism.

## References

- [Process templates](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/guidance/choose-process)
- [Work-item types and fields](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/about-work-items)
- [Workflow state categories](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/workflow-and-state-categories)
- [Board column mapping](https://learn.microsoft.com/en-us/azure/devops/boards/boards/add-columns)
- [Link types](https://learn.microsoft.com/en-us/azure/devops/boards/queries/link-type-reference)
- [PR work-item completion](https://learn.microsoft.com/en-us/azure/devops/boards/work-items/auto-complete-work-items-pull-requests)
