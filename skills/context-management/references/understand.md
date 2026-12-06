# Understand Lifecycle Operation

Run this operation automatically before non-trivial repository work when
`AGENTS.md` contains the valid context-management managed marker pair.

## Goal

Load the smallest useful amount of context needed to work accurately.
`understand` is lazy-loading: parse the marker-managed block in `AGENTS.md`,
then open one linked shard only when the current task gives a clear reason.

## Hook-assisted activation

A host hook may inject a short reminder at session start, subagent start, or
after compaction. Treat that reminder only as an activation/routing signal. It
does not replace reading the managed block, it does not mean any shard is
loaded, and it does not prove that source was verified.

After compaction, use the compacted task state to continue the current task,
then re-read the managed block and only the shard directly needed next. In a
subagent, do not assume that parent-loaded shards were inherited. Keep the same
lazy-loading and source-verification rules below.

## Trigger

Run before:

- Implementation that touches multiple files or repository contracts.
- Debugging that depends on repository structure.
- Code review.
- Architecture or system design work.
- Refactoring.
- Test design.
- Repository documentation work.
- Planning that affects source, workflow, or durable repo behavior.

Skip for independent syntax questions, text rewriting unrelated to the repo, and
trivial tasks that do not need repository knowledge.

## Steps

1. Read the marker-managed block in `AGENTS.md` first. Use its Context Index as
   the sole shard-routing source.
2. Determine the task scope from the user request and repository paths already
   implicated by the task.
3. Decide from the index which file or folder, if any, is needed next.
   For a folder route (trailing `/`), discover Markdown paths in that folder
   only when it is relevant; choose the matching file by path/name before
   opening its contents. A registered folder includes nested subfolders.
   Never read all files from a folder just to discover what is available.
   Load shards individually; do not preload a multi-shard bundle merely because
   the task matches a broad category.
   For an indexed `workflows/` folder, choose a procedure only if its activation
   conditions match the task; loading a procedure does not grant authorization.
   Load complementary workflows individually if the task needs both, not as a
   default bundle.
4. Read `source-priority.md` only when the task involves source ownership,
   canonical read order, resolving conflicting documentation, or
   detecting/repairing context drift.
5. If `source-priority.md` is loaded, follow its source roles to decide which
   source files to open.
6. Read any other shard only when it directly affects the current task.
   For debugging, recurrent failures, or explicit past-experience requests, run
   `experience_ops.py list --query '<symptom>'` against the project/personal
   notebook. Open only a relevant full lesson with `show`; the **Context Index**
   does not enumerate experience files. See [experiences.md](experiences.md).
7. Open source files when they own the requested change or are needed to verify context.
8. If context and source files disagree, trust the owning source and treat the
   affected context fact as stale.
9. If source files disagree with each other, use explicit ownership and priority
   rules from `source-priority.md`. Recency alone is not authority. If no rule
   resolves the conflict, keep the ambiguity visible and ask rather than guess.
10. Keep a note for the later sync phase when a durable context fact appears
    drifted.

## Stop condition

Stop context loading once **task scope, relevant constraints, and the owning
source(s) that need verification** are identified. Each additional context
shard must answer a specific unresolved question, not satisfy a ritual read
quota. A complete managed block already supplied in the active prompt may
serve as the routing entry point if its provenance and completeness are clear;
an injected reminder is never a substitute for the block itself.

An indexed shard may link to a project-delegated register, dataset policy,
task artifact or assumption ledger. Follow that link when relevant without
reclassifying its contents as an experience or durable context. Inspect
decision-relevant provisional assumptions only when they affect the task;
their presence does not grant them factual authority. See
[assumptions.md](assumptions.md).

## Selection Heuristics

- Load `source-priority.md` for source ownership, read order, file roles, source-of-truth conflicts, or drift repair.
- Load `project-baseline.md` for product, domain, architecture, document narrative, scope, or audience questions.
- Load `active-assumptions.md` when decisions depend on constraints, defaults,
  limits, or **accepted durable** operating assumptions. Provisional assumptions
  remain with the task or a separately designated ledger.
- Load optional context shards only when the managed Context Index routes to
  their file or containing folder. A folder listing is discovery metadata, not
  permission to load its contents. Retrieve experiences separately through the
  metadata catalog.

## Source Verification

Open owning source before relying on a context fact that directly affects an
implementation or review decision. Context can route you to source, but source
is authoritative.

## If Context Is Missing

If the managed marker block is absent or invalid, say that no context system is
initialized. Do not create it unless the user asks for `init` or clearly
requests setup.

## Avoid

- Do not load every shard, every file in an indexed folder, or every experience by default.
- Do not make task categories eager-loading shortcuts for several shards.
- Do not read `source-priority.md` automatically after the managed block; it is also lazy-loaded.
- Do not treat a hook reminder as proof that a shard is loaded or current.
- Do not treat context files as proof that source files are current.
- Do not edit context during `understand` unless the user explicitly asks.
