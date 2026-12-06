# Maintenance Lifecycle Operation

Run maintenance only when context quality needs broader structural cleanup.

## Trigger

Use maintenance when:

- A shard grows beyond roughly 4,000 tokens or 250 non-empty lines.
- There are many duplicate or near-duplicate facts.
- Shards are neither directly indexed nor covered by an indexed folder.
- Managed Context Index routing is wrong.
- Context contains substantial changelog or session noise.
- Repository architecture changed broadly.
- The user explicitly asks for cleanup or reset.

## Allowed

- Compact, merge, split, or rewrite shards inside `.agents/contexts/`.
- Retire a stale shard only after its durable facts are either intentionally
  removed or migrated to a clearly owned replacement.
- Update the managed Context Index when a direct file route or registered folder
  changes. Files inside an indexed folder need no individual index entries;
  do not leave dangling or duplicate routes.
- Keep the marker-managed block as the compact entry point and Context Index.
- Run lint, validate, and static audit after mutations.

## Assumption review is scoped

When an owning source changes, review only assumptions whose documented scope
or verification source is affected. Retire or resolve stale assumptions in
their designated task/ledger owner, not by bulk-copying them into durable
contexts. Unresolved operational holds are not assumptions and must remain in
their project-owned register. Do not sweep all assumptions on every task.

## Workflow maintenance

Review adopted procedures for applicability, overlapping scope and conflicting
instructions. Merge or update the current owner when useful; preserve distinct
activation boundaries. Do not turn historical lessons into mandatory procedures
without verified applicability and adoption. See [workflows.md](workflows.md).

## Experience maintenance is separate

For obsolete, duplicate, or no-longer-applicable lessons, use the experience
catalog to review them against current owning source. Manually merge distinct
lessons or retire a stale record with `experience_ops.py retire <slug>`. Do not
copy lesson content into `.agents/contexts/`, or interpret context-shard audit
as validation of experience semantics. See [experiences.md](experiences.md).

## Not Allowed Without Explicit Request

- Delete the entire context system.
- Reinitialize an existing context system.
- Delete many shards without replacement routing.
- Move shard ownership outside `.agents/contexts/` or managed routing outside
  the `AGENTS.md` marker block.

## Retirement and Reset

Shard retirement is not a reset. Prefer a small, auditable migration: verify
ownership, move any still-durable facts, update routing, then delete the obsolete
shard. If authority is ambiguous, stop rather than discarding information.

Reset is not routine maintenance. Ask for explicit confirmation before deleting
or replacing the existing context system.
