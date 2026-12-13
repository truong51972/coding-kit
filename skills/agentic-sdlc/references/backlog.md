# Backlog management

Use for authorized creation, refinement, decomposition, prioritization or
dependency management. Planning and review alone do not authorize mutations.

## Quality gate

- Discover relevant project requirements, source/evidence, existing work items and intended planning view. Check duplicates and overlapping scope; reuse or propose refinement rather than create competing items. Never silently change an existing contract.
- Give each item an observable objective, bounded scope, expected outcome and testable acceptance criteria. Distinguish verified findings from hypotheses.
- Split large work by coherent deliverable or service boundary; prefer independently executable work where feasible. Use parent/child relationships for coordination and dependencies only for genuine prerequisites. Avoid speculative work and artificial sequencing.
- Use enabled structured type and priority values; base priority on impact and urgency, not arbitrary ordering. Do not invent fields or options.
- Preserve concurrent changes and acceptance evidence during refinement. Do not silently remove or weaken acceptance criteria; coordinate material scope changes with the owner.

## Work contract and metadata

Use these body sections: Objective, Scope, Expected, Acceptance criteria.
Include exclusions and implementation constraints in Scope. Record dependencies
as structured relationships, not duplicated prose, and only for actual
prerequisites, not priority or suggested ordering.

Prefer native structured metadata and verify writes. If a necessary capability
is unavailable, use a documented, explicitly supported metadata-import
contract from the applicable platform mapping or project policy. Record only
pending properties, preserve verified native data, and report pending imports.
If no supported fallback exists, report the missing capability and required
owner action. Never invent a format or assume an importer exists.
Resolve metadata conflicts that affect authorization, work scope, ownership,
actual prerequisites or explicit project gates before implementation. Other
tracking-only import failures are reported separately and do not independently
prevent directly authorized execution. Autonomous dispatch still follows the
coordinator's eligibility and import rules.

## Verification and readiness

Verify work-item creation, required planning-view membership, actual lifecycle
state and each mutation. Report links, verified properties and pending or
failed writes separately.

Backlog is unapproved for autonomous execution. Do not mark Ready, claim or
implement merely because authoring/refinement succeeded. When explicitly
authorized to approve work, verify clear scope and acceptance criteria,
resolved prerequisites, required metadata and project readiness policy before
setting the mapped Ready state. Exclusive ownership and capacity are checked
separately at execution time.
