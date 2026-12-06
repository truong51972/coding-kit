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
- Select by task and filename; load only the matching shard when needed.
  Do not load every workflow at startup or after compaction.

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
