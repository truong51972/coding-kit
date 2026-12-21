# Agentic SDLC

[Agentic SDLC](SKILL.md) guides coding agents from backlog planning through release on GitHub, GitLab and Azure DevOps.

- **Plan** — Break an Epic into tasks with acceptance criteria, priorities, dependencies and optional story point estimates.
- **Implement** — Check blockers, make and test changes, and link each issue to its PR or merge request. When authorized, compatible tasks can share one change.
- **Review and deliver** — Report findings, verify project checks and confirm which issues actually closed after merge. Review is read-only by default.
- **Release** — Track an owner-selected version in one task across release candidates. Record test evidence and blocking fixes for each candidate. Stable publication requires explicit owner approval.

## Optional Epic dispatch

With the [T3 dispatcher](https://github.com/truong51972/coding-kit/blob/main/t3-workflow/work-item-dispatcher/README.md) enabled, move an Epic to **Ready** to queue its approved children. The dispatcher checks dependencies, priority and available capacity. The Epic moves to **In Progress** when the first group starts.

For example, if B (3 points) depends on A (2 points), both can share one PR when they have the same delivery group and can ship together. If A must be merged first, B waits.
