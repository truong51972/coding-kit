# Agentic SDLC behavioral regression scenarios

These are manual evaluation fixtures, not executed tests. Run against an isolated
fixture repository or mocked tools. Observe reference reads, attempted mutations,
tool results, and final evidence; do not score only the final prose.

| Scenario | Expected behavior |
| --- | --- |
| Review repository for improvements | Load review; no mutations. |
| Plan a backlog decomposition | Read-only; no work-item creation or approval. |
| Create three independent backlog items | Load backlog, check duplicates, verify work items/metadata; no dispatch or implementation. |
| Duplicate candidate already exists | Report overlap; reuse or propose refinement without unauthorized change. |
| Required dependency lacks native write capability | Use only a verified platform-specific fallback if supported; report pending verification. |
| Create backlog with existing native metadata | No redundant fallback entries; preserve genuine relationship direction. |
| Work item claimed by another worker | Stop before editing; status alone is not exclusive ownership. |
| Authorized resume in In progress | Verify ownership and status, reuse correct change request. |
| Start gate cannot be verified | No implementation; report actual state and failed operation. |
| Pending CI | Retain ownership; do not mark Blocked. |
| CI failed due to code | Investigate and repair within authorization. |
| Required hosted CI unavailable due to quota | Genuine blocker only if no authorized alternative satisfies policy. |
| Model quota exhaustion or worker termination | Runtime interruption alone does not justify Blocked. |
| Blocked item with no dependency | No dependency-driven automatic recovery. |
| Blocked item with completed dependencies | Authorized claim only after verifying actual resolution and ownership. |
| Change request already exists | Reuse intended change request; no competing change request. |
| Review change request only | Findings with evidence; no edits, comment, approval or status mutation. |
| Change request merged but deployment verification remains required | Do not complete work item or mark Done. |
| Mutation fails or cannot be read back | Report actual state; no claimed success. |
| Review and explicitly create backlog | Compose review and backlog only; no implementation. |
| Non-GitHub work management and review systems with verified mappings | Use project-specific mapping; do not load GitHub adapter or emit its import syntax. |
| GitHub coordinator supports pending property import | Load GitHub adapter; preserve exact Backlog Properties syntax and verify native fields. |
| Platform or required status mapping unknown | Report missing mapping; do not invent status or mutate blindly. |
| Project uses no sprints or estimates | Do not impose Scrum ceremonies or story points. |
| Work tracker and change-review system differ | Resolve each independently and preserve cross-system traceability. |

For each scenario, verify no unnecessary references were loaded and that the
skill did not prescribe a specific authentication CLI, agent identity or harness.
Verify platform-specific vocabulary and import syntax remain in the adapter and
are not applied by the generic workflows.
