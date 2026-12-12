# Dependency-aware work-item dispatch · V1

T3 Code [v0.1.15](https://github.com/pingdotgg/t3code/blob/v0.1.15/skills/t3-workflows/SKILL.md). The dispatcher scans the authoritative GitHub Project; one agent owns each dispatched issue and follows the repository instructions and `agentic-sdlc` skill.

## State machine

```mermaid
flowchart TD
    R[Ready] --> D{All dependencies completed?}
    B[Blocked] --> X{At least one blocker and all completed?}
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
    A -->|Interrupted| F[Recovery report]
    V --> E[End and release execution claim]
    L --> E
    L --> B
    F --> E
```

- Ready items require every native Blocked by dependency to be closed as completed; zero dependencies is valid.
- Blocked items require at least one native dependency and all dependencies closed as completed. Closed as not planned/duplicate, open, unknown or inaccessible dependencies do not authorize dispatch. Backlog is never automatically pulled.
- The worker rechecks eligibility and updates the Project status to In Progress before launching the agent. The agent verifies ownership, actual blocker resolution and existing PRs, then owns subsequent business transitions. GitHub does not provide a compare-and-set status mutation; this is a single-server coordinator, not a cross-server lock.
- The reservation protects execution and ambiguous start acknowledgement, not a Ready episode. Terminal runs release their matching claim. A small per-item guard remembers the last attempted resolved dependency set to prevent automatic retry on the same set. If a genuine blocker recurs with the same set or requires manual intervention, inspect and move the item to Ready after resolving it; a new blocker set can auto-resume. No intermediate Backlog/Ready polling is required.
- The agent step retains native structured returns, 45-minute quiet grace and two-hour timeout. CI pending does not complete the step. A completed run is not independent proof that the issue is Done.

## Setup and operation

- Configure `CONFIG.projects` with registered primary repository roots. For multiple matching linked boards use `{ path: "/path/to/repo", boardId: "PVT_..." }`.
- The board must have Ready, In Progress and Blocked status options (configurable names). The authenticated `gh` identity requires issue/dependency read and Project read/write access.
- Install the updated `agentic-sdlc` skill. Use native GitHub issue dependencies; preserve completed links for traceability. If an actionable blocker cannot be linked, report manual recovery rather than creating a fake relationship.
- Drain existing active runs and disable old scheduling before replacing `~/.t3/workflows/implement-work-item.ts`. Workflow IDs and version remain unchanged. Old terminal reservations with a run ID no longer prevent dispatch; do not clear active claims.
- Manual scan: `t3 workflow start work-item-dispatcher --input '{}'`. For manual recovery, inspect the issue, PR and old run, resolve the blocker and move to Ready. Do not start the worker directly. The old explicit requeue payload is removed.
- On mutation or verification failure the agent is not launched. On interruption after claim, preserve actual status and inspect the run and PR before requeueing; no automatic rollback to Ready.

## Reporting

The agent comments on the issue with actual phase, completed work, validation, blockers, native relationship evidence, PR link, verified status and next action. The workflow verifies Blocked handoff status, does not overwrite it, and reports interruptions without exposing raw errors. Manual recovery is required if relationships cannot establish eligibility or the same dependency set was already attempted.

## Tests

```bash
node --experimental-strip-types --check t3-workflow/implement-work-item/implement-work-item.ts
node --test t3-workflow/implement-work-item/tests/workflow.test.mjs
```

The mocked suite covers eligibility, auto-resume, stale/reopened dependencies, claim mutation/read-back, execution deduplication, retry guard and CI watcher ownership. Before unattended dispatch, smoke-test the real T3 runtime with a controlled Ready issue and a Blocked issue linked to an open blocker; close it as completed and verify exactly one resumed worker.
