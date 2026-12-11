# Implement work item

T3 Code [v0.1.15](https://github.com/pingdotgg/t3code/blob/v0.1.15/skills/t3-workflows/SKILL.md) · workflow V12. Automates implementation of Ready GitHub Project issues.

## State machine

```mermaid
flowchart TD
    R[Ready] --> D{Dispatcher: capacity and ownership}
    D -->|No actionable work| S[Skip tick]
    D -->|Claim| A[In Progress: Analysis]
    A -->|Ready to implement| I[Development]
    I --> T[Testing]
    T -->|Pass| P[Publish PR]
    P --> C[CI]
    C -->|Pass| V[Review]
    T -->|Fixable failure| F{Fix budget left?}
    C -->|Fixable failure| F
    V -->|Changes requested| F
    F -->|Yes| X[Fix in development thread]
    X --> T
    V -->|Approved; final checks pass| H[In Review]
    H -->|Default| M[Complete run; manual merge]
    H -->|Auto merge enabled| G{Human approval}
    G -->|Approved; checks pass| Z[Merge PR; complete run]
    G -->|Rejected or timed out| B[Blocked or Backlog]
    A -->|Blocker| B
    F -->|No| B
    I -->|Terminal failure| B
    B -->|Deliberate requeue| R
```

- Other terminal failures after claiming the issue also return it to Blocked (if available) or Backlog; preserve any published PR. Paused runs keep ownership until resolved.
- Idle ticks are hidden; pre-claim transient failures can retry within a bounded budget. No automatic issue closure or deployment.
- Each phase starts directly in a native T3 worktree. The workflow resolves the path using T3 thread metadata and checks Git revision/branch; fixes reuse the development thread.

## Setup

- Configure `CONFIG.projects`, dispatch interval and concurrency. The T3 server needs Git, authenticated `gh` and `t3` CLI access to the same local server.
- Copy only `implement-work-item.ts` into `~/.t3/workflows/` (or `T3CODE_WORKFLOWS`). Drain unfinished old runs or retain their definitions before replacing the file.
- Manual tick: `t3 workflow start ready-dispatcher --input '{}'`. A 500-row history may be truncated: inspect before requeueing. Use trusted issues and scoped credentials; enable `developmentLink` only after checking auto-close policy.

## Tests

CI: `node --test t3-workflow/implement-work-item/tests/workflow.test.mjs`. Tests mock T3/Effect; smoke-test the actual server separately.
