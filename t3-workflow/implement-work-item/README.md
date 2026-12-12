# Dependency-aware work-item dispatch · V1

T3 Code [v0.1.15](https://github.com/pingdotgg/t3code/blob/v0.1.15/skills/t3-workflows/SKILL.md). The dispatcher scans the authoritative GitHub Project; one agent owns each dispatched issue and follows the repository instructions and `agentic-sdlc` skill.

## State machine

```mermaid
flowchart TD
    T[Dispatcher tick] --> M[Sync Backlog Properties on Backlog Ready Blocked]
    M -->|Pending or failed| S[Skip]
    M -->|Verified| R[Ready]
    M -->|Verified| B[Blocked]
    R --> D{All dependencies completed?}
    B --> X{At least one blocker and all completed?}
    X -->|Yes| C{Capacity and execution claim}
    D -->|Yes| C
    D -->|No| S[Skip]
    X -->|No| S
    C -->|Unavailable or duplicate| S
    C --> W[Start worker]
    W --> P[Recheck status and relationships]
    P -->|Eligible| I[Set and verify In Progress]
    P -->|Not eligible| S
    I --> A[Agent in native worktree]
    A -->|Pending CI| Q[Retain run and slot]
    Q --> A
    A -->|Review-ready| V[Agent sets In Review]
    A -->|Genuine blocker| L[Link unresolved blockers and set Blocked]
    A -->|Failed| H[Preserve In Progress or verified Blocked; manual recovery]
    A -->|Interrupted| F[Recovery report]
    V --> E[End and release execution claim]
    L --> E
    L --> B
    H --> E
    F --> E
```

- Ready items require every native Blocked by dependency to be closed as completed; zero dependencies is valid.
- Blocked items require at least one native dependency and all dependencies closed as completed. Closed as not planned/duplicate, open, unknown or inaccessible dependencies do not authorize dispatch. Backlog is never automatically pulled.
- The worker rechecks eligibility and updates the Project status to In Progress before launching the agent. The agent verifies ownership, actual blocker resolution and existing PRs, then owns subsequent business transitions. GitHub does not provide a compare-and-set status mutation; this is a single-server coordinator, not a cross-server lock.
- The reservation protects execution and ambiguous start acknowledgement, not a Ready episode. Terminal runs release their matching claim. A small per-item guard remembers the last attempted resolved dependency set to prevent automatic retry on the same set. If a genuine blocker recurs with the same set or requires manual intervention, inspect and move the item to Ready after resolving it; a new blocker set can auto-resume. No intermediate Backlog/Ready polling is required.
- The agent step retains native structured returns, 45-minute quiet grace and two-hour timeout. CI pending does not complete the step. Structured terminal outcomes are `review-ready`, `blocked`, and `failed`. A genuine blocker such as billing or missing permissions may have no native issue dependency; keep it Blocked for manual recovery. A submitted `failed` result is not a runtime interruption: preserve In Progress or verified Blocked, keep existing work/PR, report the failure and release the run. A completed run is not independent proof that the issue is Done.

## Backlog Properties sync

This is the bridge for issue authors such as ChatGPT whose connector can create
issues but cannot write every native GitHub property. No coding agent or LLM
is needed for the import. Each tick syncs open, non-archived issues from the
registered Project in Backlog, Ready or Blocked even when capacity is zero.

### Exact issue-body contract

```markdown
## Objective

Describe the outcome.

## Scope

Describe boundaries and exclusions.

## Expected

Describe implementation results.

## Acceptance criteria

- [ ] Verifiable requirement.

### Backlog Properties

- Type: Task
- Priority: P1
- Blocked by: #224, #227
- Blocking: #229
- Parent issue: #220
- Sub-issues: #231, #232
```

All fields are optional; omit empty fields/section. Append exactly one final
`### Backlog Properties` block containing only flat key-value bullets, with no
subheadings or prose. Use exact field keys and same-repository `#123` references
to real issues; no PR numbers, URLs, internal database IDs or cross-repo writes
in V1. The examples are illustrative, not actual dependencies to apply.

| Property | Native GitHub mapping |
| --- | --- |
| Type | Enabled repository Issue Type; dynamically discovered |
| Priority | Named Project single-select field and existing option; dynamically discovered |
| Blocked by | Current issue depends on referenced issues |
| Blocking | Referenced issues depend on current issue |
| Parent issue | Current issue is a sub-issue of one referenced issue |
| Sub-issues | Referenced issues become children of current issue |

See [GitHub issue GraphQL API](https://docs.github.com/en/graphql/reference/issues)
and [Projects API](https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/using-the-api-to-manage-projects).

### Sync and recovery rules

- The registered board must already contain the issue (use GitHub Project
  auto-add or add it manually). Status is not imported. The importer never
  approves work or dispatches a Backlog item.
- Only explicit `CONFIG.propertyAuthors` (author and last editor, when edited)
  can supply metadata. Configure this allowlist for your trusted writers and
  the workflow's authenticated identity before enabling imports. Do not use
  broad public contributor access.
- Native relationships are additive, including completed dependencies. Existing
  conflicting scalar values or parent assignments are not overwritten. Do not
  create missing types, Priority fields or options automatically. Priority
  currently targets a Project single-select, not an organization Issue Field.
- Validate exact syntax and reference existence; check dependency and parent
  cycles before adding links. No reparenting. Coordinating parent issues with
  sub-issues are not autonomous dispatch candidates.
- Independent source/reference and eligibility reads run in batches of at most
  three; reference IDs and field definitions are reused for the tick. Native
  mutations stay sequential so cycle checks see preceding changes. Do not cache
  mutable dependency or status observations across writes.
- Read back each native property or relationship before consuming it. Retry
  verification within the tick after 0.5, 1, 2 and 4 seconds when needed; never
  blindly repeat a mutation. Partial failures leave only unverified fields or
  targets. Continue independent targets after deterministic rejection; defer
  remaining graph changes if a graph operation is uncertain. Already-applied
  links are harmless on retry. A body edit detected during import prevents
  cleanup, not rollback. GitHub has no body compare-and-set; avoid concurrent edits.
- A pending or invalid property import pauses new dispatch for that registered
  board (an inverse relationship could affect another item). A queued worker
  also checks for pending properties before claim. Fix the issue body or native
  conflict and the next tick retries; other registered boards continue. After
  successful cleanup, re-read the board and dispatch in the same tick if eligible.
- The dispatcher journal reports synced fields, partial relationship targets and
  failed field/target reasons without raw CLI output or credentials. No issue
  comment is posted on every polling tick. Once consumed, native GitHub fields
  remain authoritative and are not overwritten by the workflow.
- Use native tools for labels, assignees and milestones. Status is owned by the
  SDLC lifecycle. Iteration, size, estimate and other property types are outside
  this V1 contract. Existing legacy prose sections are not migrated automatically.

## Setup and operation

- Configure `CONFIG.projects` with registered primary repository roots. For multiple matching linked boards use `{ path: "/path/to/repo", boardId: "PVT_..." }`.
- The board must have Ready, In Progress and Blocked status options (configurable names). The authenticated `gh` identity requires issue/dependency and Project read/write access for metadata imports.
- Before replacing the workflow, drain pending imports or manually convert old
  `## Backlog Properties` blocks to the flat final heading. Old syntax is rejected
  (not silently ignored). Install the updated workflow and `agentic-sdlc` skill
  together. Use native GitHub issue dependencies; preserve completed links for traceability. If an actionable blocker cannot be linked, report manual recovery rather than creating a fake relationship.
- Drain existing active runs and disable old scheduling before replacing `~/.t3/workflows/implement-work-item.ts`. Workflow IDs and version remain unchanged. Old terminal reservations with a run ID no longer prevent dispatch; do not clear active claims. Check the installed workflow source against the merged revision before starting new runs. An existing run may still use the schema with which its agent step started; do not assume replacing the file changes an in-flight contract. If a run rejects `blocked` or `failed`, preserve its issue/PR and reconcile the run and installed schema before requeueing; never submit a false `review-ready`.
- Manual scan: `t3 workflow start work-item-dispatcher --input '{}'`. For manual recovery, inspect the issue, PR and old run, resolve the blocker and move to Ready. Do not start the worker directly. The old explicit requeue payload is removed.
- On mutation or verification failure the agent is not launched. On interruption after claim, preserve actual status and inspect the run and PR before requeueing; no automatic rollback to Ready.

## Reporting

The agent comments on the issue with actual phase, completed work, validation, blockers, native relationship evidence, PR link, verified status and next action. The workflow verifies Blocked handoff status and checks that a submitted failed result preserves In Progress or Blocked. It does not overwrite the board and reports runtime interruptions without exposing raw errors. Manual recovery is required if relationships cannot establish eligibility or the same dependency set was already attempted.

## Tests

```bash
node --experimental-strip-types --check t3-workflow/implement-work-item/implement-work-item.ts
node --test t3-workflow/implement-work-item/tests/workflow.test.mjs
```

The mocked suite covers flat Backlog Properties parsing, same-tick recovery from stale reads, per-target partial reconciliation, native imports, partial failure, authorization, conflict and cycle detection, zero-capacity synchronization, pending inverse relationship protection, eligibility, auto-resume, stale/reopened dependencies, claim mutation/read-back, execution deduplication, retry guard and CI watcher ownership. Before unattended dispatch, smoke-test the real T3 runtime with a controlled Ready issue and a Blocked issue linked to an open blocker; close it as completed and verify exactly one resumed worker.
