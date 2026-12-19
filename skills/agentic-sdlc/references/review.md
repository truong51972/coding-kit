# Review, triage and planning

1. Resolve requested scope, repository/item/change, base and head, contract, discussions and available evidence. Identify missing or stale evidence.
2. For code, inspect correctness, regressions, security (trust boundaries, authorization, input validation, secrets and data exposure as relevant), maintainability and test coverage against the contract. For backlog/triage, inspect scope, overlap, real dependencies, impact and testability.
3. Prioritize actionable findings by impact: critical (unsafe or severe failure), high (material correctness/acceptance risk), medium (bounded risk), low (minor improvement). Cite file/line or item/change evidence, impact and a targeted correction; distinguish confirmed defects, risks, questions and optional improvements. State uncertainty when evidence is incomplete.
4. For planning, propose coherent deliverables, ordering, prerequisites and testable acceptance criteria; identify assumptions and open decisions. Use [backlog](backlog.md) for proposals and refinement. Write to the tracker only when explicitly authorized.
5. Report inspected scope, checks actually performed, findings and acceptance assessment using the shared report fields. If no actionable findings are supported, say so and state residual risks or unverified checks; do not invent findings or imply approval.

Review, triage and planning are read-only unless a specific mutation is authorized. Do not publish comments/reviews, approve, edit code, change status, create backlog, merge or complete work by inference. Compose other references only for authorized outcomes.
