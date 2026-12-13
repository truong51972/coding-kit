# GitLab work management mapping

Load only when verified project context identifies GitLab as a work tracker
or change-review system. Discover instance version, subscription tier, group
and project, work-item types, board, status/label configuration, permissions
and automation. Do not assume GitLab.com and Self-Managed have equal features.

| SDLC concept | GitLab representation |
| --- | --- |
| Work item / work contract | Work item (Issue, Task, Epic or another enabled type) |
| Planning and execution view | Group/project work-item board or issue board |
| Priority | Configured priority label, native field or documented ranking |
| Lifecycle state | Work-item status/lifecycle, or configured board labels |
| Prerequisite / inverse | Is blocked by / Blocks |
| Parent / child | Parent / Child items |
| Change request | Merge request (MR) |
| Completion | Successfully completed status and closed state, as mapped |

## Lifecycle and metadata

- Discover the applicable work-item lifecycle and actual status IDs/options.
  Map Backlog, Ready, In progress, In review, Blocked and Done using project
  policy. Native status availability varies with version, tier and item type.
  If native statuses are unavailable, use existing, explicitly mapped board
  labels as the lifecycle authority; verify mutually exclusive state labels.
  Do not establish a second independent lifecycle or create labels/statuses
  without authorization. Open/closed alone does not distinguish execution stages.
- Synchronize lifecycle status/labels when authorized and supported. A missing
  status mapping, board or status-write permission alone is not an execution
  blocker; report actual state or unknown and continue independently authorized
  work subject to explicit project gates and actual ownership/dependencies.
- Resolve the actual board configuration: lists may represent labels, statuses,
  assignees, milestones or iterations. A card position or generic open list
  alone does not prove approval or exclusive ownership.
- Use enabled native types and configured priority values. Preserve existing
  templates, required fields and metadata. Put Objective, Scope, Expected and
  Acceptance criteria into the work-item description as applicable.
- Use native linked items for prerequisites and hierarchy for decomposition.
  Direction matters: if A needs B, A is blocked by B; B blocks A.
  Blocking relationships require Premium or Ultimate; hierarchy support also
  varies by item type and tier. A generic Relates to link, a checklist or a
  mention is not a verified blocking relationship.
- Resolve project/group-qualified references or stable IDs when crossing
  project boundaries; a local item number is not globally unique. Verify
  relationships and the actual planning view after mutation.
- There is no assumed Backlog Properties importer. Use only a project-specific,
  explicitly documented import contract if available; otherwise report missing
  writes and required owner action. Never emit another platform's import syntax.

## Change linkage and completion

Link the MR to its work item using verified native associations or non-closing
references (for example, Related to #N in the same project). Inspect MR
description, commits and automatically generated closing references. GitLab
can close referenced work items when changes reach the default branch;
Self-Managed instances may customize closing patterns.

Use closing references such as `Closes #N` only if policy permits and every
required pre-merge criterion is verified with no later acceptance remaining.
If deployment or other acceptance remains, avoid closing references in both
MR descriptions and commit messages; verify linkage without premature closure.
Read back actual MR, work-item state, status and board mapping after merge.

For dependency-driven recovery, verify at least one structured blocking
relationship, successful completion of every blocker (not cancellation or
duplicate closure), actual resolution and ownership. A disappearing blocked
icon alone is insufficient. If the tier or tool lacks native blocking links,
report manual recovery unless an explicitly supported structured alternative
satisfies policy. Do not infer dependency recovery from generic links.

This mapping grants no permissions and defines no authentication, scheduling
or runtime recovery mechanism.

## References

- [Work-item statuses and lifecycles](https://docs.gitlab.com/user/work_items/status/)
- [Issue boards](https://docs.gitlab.com/user/project/issue_board/)
- [Linked items](https://docs.gitlab.com/user/work_items/linked_items/)
- [Child items](https://docs.gitlab.com/user/work_items/child_items/)
- [Issue closing patterns](https://docs.gitlab.com/user/project/issues/managing_issues/)
- [Merge requests](https://docs.gitlab.com/user/project/merge_requests/)
