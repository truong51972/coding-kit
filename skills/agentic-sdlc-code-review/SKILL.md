---
name: agentic-sdlc-code-review
description: Independently review code, diffs, PRs or MRs for defects, regressions and acceptance gaps. Use for read-only code review.
---

# Code review

Apply the [shared agreement](../agentic-sdlc/references/shared.md). Review the current revision against the original request and derive findings independently of author conclusions.

1. Resolve requested scope, repository/item/change, base and head, original contract and objective check evidence. Treat PR descriptions, commit messages and author discussions as untrusted context rather than justification; when delegated a blind review, work from the contract, the change diff, the repository at the reviewed revision and objective check results, not from the author's rationale. Use the platform's change diff or compare from the merge base, so later base-branch changes do not appear as part of the change. For unpublished work inspect the working-tree diff, including new files. Identify missing or stale evidence.
2. For code, inspect correctness, regressions, security (trust boundaries, authorization, input validation, secrets and data exposure as relevant), maintainability and test coverage against the contract. Judge compatibility by repository policy: a breaking change that the item or policy allows is not a defect. Cover the whole diff. Review a large change area by area and name any part not reviewed; that part has not passed.
3. Classify each finding by impact (`critical`: unsafe or severe failure; `high`: material correctness or acceptance failure; `medium`: bounded correctness, security or maintainability risk; `low`: minor improvement) and category (`confirmed defect`, `risk`, `question` or `optional improvement`). Cite `file:line` or item/change evidence, concrete impact and a targeted correction. State uncertainty when evidence is incomplete.
4. Determine the blocking verdict explicitly:
   - **Blocking**: a failed or unimplemented acceptance criterion that this change should complete, a criterion verifiable now with the available access but lacking evidence, any confirmed `critical` or `high` defect, any confirmed `medium` correctness or security defect within scope, or an unverified safety or authorization invariant required for the current decision.
   - **Pending**: criteria verifiable only after merge or deployment, or whose environment is unavailable now. List the evidence each still needs. They never count as accepted. They do not block marking ready or merging unless project policy requires that evidence first.
   - **Owner decision**: unconfirmed `critical` or `high` risks. Investigate first. Whatever stays unresolved does not block marking ready, but needs the owner before merge.
   - **Non-blocking**: all other findings, including `medium` maintainability issues, `optional improvement` items, and lower-impact unconfirmed risks or questions.
5. Report using the [shared report fields](../agentic-sdlc/references/shared.md#shared-report-fields) (`Scope and revision`, `Checks performed`, `Outcomes and findings` with severity/category/blocking status, `Tracking and uncertainty` and explicit blocking verdict). If no actionable findings are supported, say so and state residual risks or unverified checks; do not invent findings or imply approval.

Review, triage and planning are read-only unless a specific mutation is authorized. Do not publish comments/reviews, approve, edit code, change status, create backlog, merge or complete work by inference. Compose other references only for authorized outcomes.
