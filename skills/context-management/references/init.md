# Init Operation

Use this operation when the user asks to create a fresh context system for a
repo, or repository instructions explicitly enable context management and
the managed context block is absent or the user asks to establish it.

If Context Management already exists but follows an older layout, do not use
`init` to rewrite it. Use [migrate.md](migrate.md) so existing knowledge and
custom shard routes are audited and preserved.

## Goal

Create `.agents/contexts/` starter shards plus only a minimal marker-managed
registration block in `AGENTS.md`. The registration block exists so hooks and
agents can detect that Context Management is enabled and discover the shard
index; it is not a repository-context payload.

Do not infer a full project baseline unless the user provides it in the request
or asks you to inspect source files.

## Steps

1. Locate the repo root from the current working directory unless the user provides a path.
2. If `AGENTS.md` exists without markers, insert the minimal generic registration
   block immediately after its H1 while preserving every other byte. If it is
   absent, create a minimal file with that block. A valid existing managed block
   is idempotent and is never overwritten, including with `--overwrite`.
3. If an existing managed block or legacy context layout needs structural or
   semantic conversion, stop initialization and run **MIGRATE** instead. Do not
   normalize old content mechanically through `init`.
4. Fail before writing when a present marker is missing its counterpart,
   markers are mismatched or duplicated, or when legacy
   `.agents/contexts/index.md` or `working-conventions.md` remains to be
   semantically migrated.
5. Run the helper script:

   ```bash
   python3 /path/to/context-management/scripts/context_ops.py init <repo-path>
   ```

6. If the user provided project details, place them in the correct shard as current-state baseline.
7. If `.agents/context.md` exists, treat it as migration input rather than copying it automatically.
8. Keep generated files minimal and generic.

## Starter File Intent

- `source-priority.md`: list recommended startup, source roles, source priority, and conflict rules once known.
- `project-baseline.md`: store durable purpose, audience, domain, system/content shape, scope, and success criteria once known.
- `active-assumptions.md`: store assumptions, constraints, defaults, and operating limits that future sessions must preserve.
- `AGENTS.md` managed block: activation marker plus concise shard index only. Do
  not store project conventions, architecture knowledge, assumptions, or task
  history there.

## Placement Guide

- Put source ownership, document roles, config/schema authority, and read conditions in `source-priority.md`.
- Put project identity, architecture/content shape, scope boundaries, and durable narrative in `project-baseline.md`.
- Put live constraints, accepted defaults, and future-affecting assumptions in `active-assumptions.md`.
- Add optional shards when more targeted lazy loading becomes useful. Register
  individual Markdown files or specific folders (trailing `/`) in the managed
  Context Index; a folder route covers all nested Markdown shards without
  registering each file. Do not register the contexts root as a catch-all.
- When a real recurring or specialized procedure needs targeted loading, use
  optional `workflows/` shards as described in [workflows.md](workflows.md).
  Do not create an empty workflow folder or starter procedures speculatively.
- Keep the `AGENTS.md` block registration-only even when repository context grows.

## Adaptation Examples

- For a code repo, source roles may include package manifests, framework configs, entrypoints, schemas, migrations, tests, API specs, and deployment files.
- For a document repo, source roles may include final artifacts, drafts, reference docs, prompt helpers, checklists, and generated outputs.
- For a mixed repo, keep context organized by ownership and read conditions rather than file type alone.

## Avoid

- Do not auto-migrate legacy `.agents/context.md` or silently replace a legacy
  context layout; hand it to the MIGRATE workflow.
- Do not invent project-specific shards before the repo needs them.
- Do not fill context files with placeholder prose that future sessions must clean up.
- Do not grow the managed `AGENTS.md` block into a second context shard.
- `--overwrite` is compatibility-only. It may skip starter shards that still
  match the shipped templates, but it must fail rather than overwrite any
  modified/developed shard or managed block.
