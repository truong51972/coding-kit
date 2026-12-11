# Implement work item

T3 Code [v0.1.15](https://github.com/pingdotgg/t3code/blob/v0.1.15/skills/t3-workflows/SKILL.md) · workflow version 11.

Polls linked GitHub Projects for Ready issues, runs implementation, testing and review agents, verifies CI, and hands off PRs for human review by default.

## Setup

- Configure `CONFIG.projects`, dispatch interval and concurrency in `implement-work-item.ts`. Git and authenticated `gh` must be available to the T3 server.
- Copy only `implement-work-item.ts` to `~/.t3/workflows/` (or `T3CODE_WORKFLOWS`). Stop the old dispatcher and let unfinished V10 runs finish before replacing the file; otherwise retain the V10 definitions until they finish.
- Use trusted issues and scoped credentials. Enable `developmentLink` only after verifying the repository's automatic issue closing policy. Repository setup and validation belong to its own instructions and CI.
- Run manually with `t3 workflow start ready-dispatcher --input '{}'`. Idle ticks are skipped. A history result of 500 runs is treated as potentially truncated; inspect the issue rather than automatically requeueing.

## Tests

GitHub Actions runs the regression suite on workflow changes. Locally: `node --test t3-workflow/implement-work-item/tests/workflow.test.mjs`. These tests mock T3/Effect; verify deployment on the actual v0.1.15 server separately.
