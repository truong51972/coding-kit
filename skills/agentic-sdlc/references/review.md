# Work-item and PR review

Use for review, triage, assessment, or planning without implementation authorization.

## Establish the contract

- Resolve the requested repository, issue, PR, base/head and relevant source. Read current requirements, discussions, dependencies, repository policy and existing evidence as applicable.
- Review only the requested scope; distinguish the current PR head from merged, deployed or operator-verified state. Identify missing or stale evidence rather than assume it passed.
- For backlog review, assess objective, scope, overlaps, dependency direction and testability; load [backlog.md](backlog.md) only when authoring/refinement or its detailed contract is needed.

## Evaluate and report

- Examine correctness, regressions, security, maintainability and relevant tests against acceptance criteria and repository policy. Prioritize actionable findings by impact with file/line references or issue/PR evidence where available.
- Separate confirmed defects, risks, questions and optional improvements. State what was inspected, what checks were run, any remaining uncertainty and whether requirements are satisfied.
- A review is read-only by default. Do not edit code, change issue/project status, post comments or reviews, approve, merge, create backlog items or close issues unless the relevant mutation is explicitly authorized.
- If the user requests backlog creation from findings, load [backlog.md](backlog.md) and preserve traceability. If implementation is separately authorized, load [implementation.md](implementation.md). Approval and delivery follow [delivery.md](delivery.md) when authorized.
