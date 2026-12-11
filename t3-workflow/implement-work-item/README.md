# Ready work-item dispatch · V1

T3 Code [v0.1.15](https://github.com/pingdotgg/t3code/blob/v0.1.15/skills/t3-workflows/SKILL.md). One workflow dispatches Ready GitHub Project issues; one agent owns each dispatched issue and follows the repository instructions and `agentic-sdlc` skill.

## State machine

```mermaid
flowchart TD
    R[Ready issue] --> D{Dispatcher: capacity and reservation}
    D -->|Already dispatched or active| S[Skip]
    D -->|New reservation| W[Start one agent run]
    W --> C{Still Ready and reservation owned?}
    C -->|No| S
    C -->|Yes| A[Agent in native worktree]
    A --> L[Agent owns SDLC lifecycle]
    L -->|Waiting for CI or background work| Q[Idle turn; retain run and slot]
    Q -->|Watcher wakes same thread| L
    L -->|Submit review-ready or blocked| H[Handoff and issue report]
    A -->|Interrupted or cancelled| F[Fallback issue comment]
    Q -->|Timeout or interruption| F
    H --> E[End run]
    F --> E
    E -->|Observed non-Ready then Ready, or explicit requeue| R
```

The workflow does not interpret plans, classify implementation blockers, run tests, poll CI, create PRs, merge, close issues, deploy, or change project status. The agent handles the actual SDLC and can delegate as appropriate. The agent step uses native T3 `returns` and a 45-minute `quiet` period (with the existing two-hour attempt timeout). Ending a turn while waiting for CI does not complete the step. The watcher wakes the same thread; the agent verifies the latest PR head, fixes failures and submits `review-ready` or `blocked` only at handoff. Pending CI alone is not a blocker. The quiet period is the idle grace before T3 prompts for a result, not a CI deadline. A completed run records the submitted outcome and summary, not independent proof that the issue is Done.

## Setup and operation

- Configure `CONFIG.projects` with registered primary repository roots. If multiple linked GitHub Projects have a Ready status, use `{ path: "/path/to/repo", boardId: "PVT_..." }`. Configure the Ready status, interval, agent timeout and concurrency as needed.
- The T3 server needs Git, authenticated `gh`, native worktree support, and a project configured with a suitable coding agent. Install the `agentic-sdlc` skill for that agent and ensure its workspace setup provides required local configuration.
- Copy `implement-work-item.ts` into the configured workflows directory (default `~/.t3/workflows/`). Stop scheduling old definitions and drain or cancel unfinished legacy runs before replacing them; do not load the old dispatcher alongside this one. The new workflow IDs are `work-item-dispatcher` and `work-item-agent`, both version 1, so old run journals are not reused. Inspect Ready items at cutover.
- Manual scan: `t3 workflow start work-item-dispatcher --input '{}'`.
- Explicit requeue after inspection: `t3 workflow start work-item-dispatcher --input '{"requeue":{"repository":"owner/repo","issueNumber":42}}'`. The issue must be Ready and no previous implementation run may still be active. Do not start the worker directly.
- A reservation prevents another dispatch while the issue remains Ready after a run ends. Observing it leave Ready rearms the reservation; bringing it back to Ready authorizes a new dispatch after prior runs end. A lost start acknowledgement reuses the same idempotency key. Idle ticks are skipped. Paused runs and active CI-waiting runs retain ownership and capacity.
- The worker rechecks Ready immediately before handing off to the agent. The agent must verify and manage the authoritative project status and existing PRs before editing. This workflow is a single-server coordinator, not a cross-server lock.

## Reporting

The agent comments on the originating issue with its actual phase, completed work, validation evidence, pending criteria, blockers, PR link, verified status and next action. It must distinguish implementation readiness from downstream deployment requirements. Never claim issue completion based on a PR alone.

If the agent is interrupted, the workflow publishes an idempotent fallback report with the known handoff state, run ID, impact and recovery guidance. It does not invent evidence or publish raw tool/agent output, and does not move the issue to Backlog. Inspect the original run and existing work before requeueing. Failures before the worker has recorded an authorized handoff may require inspection in T3 rather than an issue comment.

## Tests

```bash
node --experimental-strip-types --check t3-workflow/implement-work-item/implement-work-item.ts
node --test t3-workflow/implement-work-item/tests/workflow.test.mjs
```

The tests use a mocked T3/Effect and GitHub contract, including a pending structured agent step, dispatch capacity and blocked handoff. Smoke-test the real T3 server, installed skill, worktree setup and one controlled Ready issue before enabling unattended dispatch. Verify that the run stays active after an idle turn with a CI watcher, wakes on CI failure or success, and releases its slot only after a valid handoff or interruption. Drain existing runs before replacing the definition; already completed runs are not reopened.
