# Workflow Context

Use this optional convention for durable repository-specific procedures with
a clear activation boundary, such as issue-driven implementation, authorized
clean breaks, release preparation, or specialized operational reviews.

## Placement and routing

- Keep procedures in `.agents/contexts/workflows/<name>.md` when grouping
  them materially improves lazy loading. Preserve useful existing workflows
  when moving them; update relative links and all affected index references.
- Register `workflows/` as a folder in the marker-managed Context Index,
  with a short description of available task categories. A direct route is
  also valid if it improves discoverability; avoid unnecessary duplicate routes.
- Do not create empty folders or generic procedures for hypothetical tasks.
  No change to the starter template, hook behavior, or CLI is required.
- Select by task and filename; load each applicable shard individually when
  needed. Complementary procedures may compose (for example, issue-driven
  work and an authorized clean break). Do not preload bundles or load every
  workflow at startup or after compaction. Resolve overlap by scope and
  authoritative ownership; surface material conflicts rather than inventing
  precedence.

## Workflow shape

Keep the procedure concise and repository-specific:

1. Activation and exclusions: when to load it and when not to apply it.
2. Scope and prerequisites: authority, owning sources, and boundaries.
3. Steps: a small actionable sequence pointing to authoritative commands,
   contracts, or docs rather than copying their implementation.
4. Validation and completion: evidence, stop conditions, and limitations.

A workflow is a procedure, not a fact store, execution log, task scheduler,
experience lesson, separate skill, or authorization mechanism. Keep durable
architecture and conventions with their existing owners. Record verified
historical lessons in the experience catalog, not the workflow.

## Relationship to experiences

Workflows are a subtype of current context, not a third storage domain.
Keep verified historical lessons under `.agents/experiences/` (or the existing
personal notebook), with their independent catalog, applicability and retirement
rules. A workflow may be informed by a lesson, but the lesson remains evidence,
not an instruction.

During REFLECT, consider promotion only when the lesson is verified, its current
applicability is checked, and the procedure is explicitly adopted or supported
by authoritative repository policy. Use existing SYNC to update the owning
workflow or convention; retain the lesson and its provenance in the experience
catalog. Copy only necessary actionable guidance and optionally link to evidence;
do not duplicate the full lesson or create another workflow when an existing
owner suffices. Repetition alone does not authorize promotion. Review-only
work proposes changes without writing. No new lifecycle operation is needed.

## Authority

Loading a workflow does not grant permission to mutate external state, break
contracts, destroy data, or bypass higher-priority instructions. For example,
an explicitly authorized clean break can remove retired source contracts and
legacy tests in scope, but it does not itself authorize deleting deployed
databases or persistent volumes. Ordinary refactoring does not activate it.

## Maintenance

Use SYNC or MAINTENANCE for adopted procedures or routing changes. Preserve
still-valid content when relocating a shard, fix links, and run context lint,
validate, and advisory audit. Review semantic applicability separately.
