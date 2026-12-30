---
name: agentic-sdlc-code-review
description: Independently review code, diffs, PRs or MRs for defects, regressions and acceptance gaps. Use for read-only code review.
---

# Code review

Apply the [shared agreement](../agentic-sdlc/references/shared.md). Review the current revision against the original request. Derive findings independently of author conclusions.

1. Resolve requested scope, repository/item/change, base and head, contract, discussions and available evidence. Identify missing or stale evidence.
2. For code, inspect correctness, regressions, security (trust boundaries, authorization, input validation, secrets and data exposure as relevant), maintainability and test coverage against the contract.
3. Prioritize actionable findings by impact: critical (unsafe or severe failure), high (material correctness/acceptance risk), medium (bounded risk), low (minor improvement). Cite file/line or item/change evidence, impact and a targeted correction; distinguish confirmed defects, risks, questions and optional improvements. State uncertainty when evidence is incomplete.
4. Report inspected scope, checks actually performed, findings and acceptance assessment using the shared report fields. If no actionable findings are supported, say so and state residual risks or unverified checks; do not invent findings or imply approval.

Review, triage and planning are read-only unless a specific mutation is authorized. Do not publish comments/reviews, approve, edit code, change status, create backlog, merge or complete work by inference. Compose other references only for authorized outcomes.
