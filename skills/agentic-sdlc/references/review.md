# Work-item and change review

Use for review, triage, assessment or planning without implementation authorization.

## Establish the contract

- Resolve the requested project, repository, work item, change request, base/head and relevant source. Read current requirements, discussions, dependencies, policy and evidence as applicable.
- Review only the requested scope; distinguish current change-head evidence from merged, deployed or operator-verified state. Identify missing or stale evidence rather than assume it passed.
- For backlog review, assess objective, scope, overlaps, dependency direction and testability; load [backlog.md](backlog.md) only when authoring/refinement or its detailed contract is needed.

## Evaluate and report

- Examine correctness, regressions, security, maintainability and relevant tests against acceptance criteria and project policy. Prioritize actionable findings by impact with file/line references or work-item/change evidence where available.
- Separate confirmed defects, risks, questions and optional improvements. State what was inspected, checks run, remaining uncertainty and whether requirements are satisfied.
- Review is read-only by default. Do not edit code, change lifecycle state, publish comments or reviews, approve, merge, create backlog items or complete work items unless the relevant mutation is explicitly authorized.
- If backlog creation from findings is requested, load [backlog.md](backlog.md) and preserve traceability. If implementation is separately authorized, load [implementation.md](implementation.md). Approval and delivery follow [delivery.md](delivery.md) when authorized.
