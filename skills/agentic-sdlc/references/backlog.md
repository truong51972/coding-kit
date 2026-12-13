# Backlog management

Use for authorized creation, refinement, decomposition, prioritization or dependency management. Planning and review alone do not authorize issue mutations.

## Quality gate

- Discover relevant repository requirements, source/evidence, existing issues and the intended project. Check for duplicates and overlapping scope; reuse or propose refinement rather than create competing items. Never silently change an existing contract.
- Give each item an observable objective, bounded scope, expected outcome and testable acceptance criteria. Distinguish verified findings from hypotheses.
- Split large work by coherent deliverable or service boundary; prefer independently executable work where feasible. Use parent/child relationships for coordination and dependencies only for genuine prerequisites. Avoid speculative work and artificial sequencing.
- Use enabled native type and priority values; base priority on impact and urgency, not arbitrary ordering. Do not invent unavailable fields or options.
- Preserve concurrent changes and existing acceptance evidence during refinement. Do not silently remove or weaken acceptance criteria. Coordinate material scope changes with the owner.

## Issue body and property import

Use these issue-body sections: Objective, Scope, Expected, Acceptance criteria,
and (only if native metadata cannot be set directly) a final `### Backlog Properties` block.
Include exclusions and implementation constraints in Scope; use native
dependencies for actual prerequisites, not for priority or suggested ordering.
Do not use separate Dependencies and exclusions or Planning sections.

Prefer setting and verifying native fields directly. When the client lacks
the necessary write capability and the registered coordinator supports import,
append only pending properties using this exact Markdown contract. Use one final
level-three heading and flat bullets only; omit unused lines and omit the whole
block if no properties are pending:

```markdown
### Backlog Properties

- Type: Task
- Priority: P1
- Blocked by: #224, #227
- Blocking: #229
- Parent issue: #220
- Sub-issues: #231, #232
```

Use actual enabled issue type and Project single-select Priority option names.
References are same-repository issue numbers, not database IDs or PRs.
Blocked by means the current issue depends on the referenced issues; Blocking
is the inverse. Parent issue is singular; Sub-issues is its inverse.
Do not declare both directions redundantly. Declare only genuine relationships.
Status, assignees, labels, milestones, iteration, size and estimate are not
part of this import contract; manage them through native tools as applicable.
Do not use the section to authorize dispatch or other lifecycle transitions.

The coordinator imports trusted pending metadata on open registered Project
items in Backlog, Ready or Blocked, before dispatch. It verifies native writes
and consumes verified entries or individual relationship targets, keeping failures
pending. Legacy headings and nested subsections are not accepted. Native properties
remain authoritative; never recreate already-consumed metadata. Resolve any
conflict or import failure before implementation. If the issue is not yet on
the registered board, arrange for it to be added through native automation or
an authorized user. Keep new items in Backlog until approved.

## Verification and readiness

Verify the issue, intended board membership, actual status and each native mutation. Report issue links, verified properties and any pending imports or failed writes. Distinguish an issue created from an issue successfully added to the board.

Backlog is unapproved for autonomous execution. Do not mark Ready, claim or implement merely because authoring/refinement succeeded. When explicitly authorized to approve work, verify clear scope and acceptance criteria, resolved prerequisites, required metadata and repository readiness policy before setting the mapped Ready status. Exclusive ownership and capacity are checked separately at execution time.
