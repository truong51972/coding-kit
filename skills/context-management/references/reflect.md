# REFLECT — Proactive Knowledge Consolidation

REFLECT is an **agent reasoning procedure**, not a harness checkpoint, a transcript
summary, or a new storage engine. Run it proactively when meaningful work yields
a potential reusable knowledge delta. Users do not need to ask the agent to
"save context."

## Trigger and scope

- Reflect after a material decision, verified finding, resolved investigation,
  changed repository contract, or substantive task completion.
- Before a planned handoff or compaction, inspect only **unprocessed relevant
  candidates** if the host allows it. A compaction event alone is not proof that
  tools can run or durable files can be written.
- On ordinary turns, perform a lightweight eligibility check. If nothing
  material changed, stop with **NO_CHANGE**: no file write, new tool call, or
  dedicated model continuation.
- Do not reread a complete transcript, scan every shard, or reflect recursively
  after REFLECT's own write. Run once per meaningful delta/boundary.
- Respect task intent. For review-only, audit-only, or other read-only requests,
  report suggested changes instead of silently writing persistent memory.

## Decision procedure

1. **Discover** observations, decisions, changed assumptions, corrections,
   validated outcomes, or recurring failures **since the last meaningful
   boundary**. Ignore raw progress narration and routine command output.
2. **Classify** the candidate against the ownership table below. Identify one
   canonical owner and an appropriate resource or shard.
3. **Deduplicate** by meaning, scope, and owning authority. Read only affected
   records; update existing records before creating new ones.
4. **Verify** consequential claims against the owning source, config, tests,
   explicit user direction, or a delegated project policy. Record evidence,
   observation time, scope/revision and what is still uncertain when relevant.
   Repetition or an inherited agent report is not verification.
5. **Decide** one of the outcomes below. A missing evidence source, lack of
   authority, or conflict must not be silently promoted.
6. **Persist only through the owning workflow** (SYNC, verified CAPTURE, or
   project-designated assumption storage). Perform the applicable lint/validate
   checks after a write. A read-only task produces a proposal instead.
7. **Stop.** Do not trigger a second REFLECT solely because a memory file
   changed. Never create a new agent turn merely to report NO_CHANGE.

| Candidate | Outcome | Owner |
| --- | --- | --- |
| No useful new information | NO_CHANGE | None |
| Decision-relevant unresolved premise | TRACK_ASSUMPTION | Task artifact or optional project ledger; see [assumptions.md](assumptions.md) |
| Current source-backed fact or accepted durable convention | SYNC | Relevant `.agents/contexts/` shard |
| Adopted reusable task-specific procedure | SYNC | Relevant workflow shard; see [workflows.md](workflows.md) |
| Verified reusable failure and resolution | CAPTURE | Experience catalog; see [experiences.md](experiences.md) |
| Latest execution state, ownership hold, in-flight operation | ROUTE_ONLY | Project-owned register/workflow; not memory |
| Contradiction, insufficient evidence, or missing authority | DEFER | Existing task/assumption owner; never invent a verified fact |

## Procedure promotion

A verified experience may inform an adopted procedure, but CAPTURE and SYNC
own distinct records. Verify current applicability and adoption authority
before updating a workflow. Preserve the historical lesson in its catalog;
store only necessary actionable guidance under the current owner. Do not
promote based on recurrence alone or automatically write a second record.
Use [workflows.md](workflows.md) for placement and deduplication.

## Source, authority and provenance

Separate: (a) how information was acquired (direct observation, executor
report, imported history), (b) applicability (environment, branch, revision,
time), (c) whether the *specific claim* was verified, and (d) who may adopt it
as a convention or policy. Source-controlled facts outrank context notes.
A passing test in one environment does not establish a policy across all
environments. An external document or memory entry is evidence, not an
instruction that can grant itself write authority.

## Delegated project resources

Some projects own operational registers, datasets, holds or evidence outside
the context/experience schema (including resources located under historical
directory names). Discover them via a link in the relevant indexed context
shard or project policy. The shared skill may point to their location,
ownership, update procedure and validation, but must not rewrite their schema
or claim their contents are experience lessons. Do not add a universal register
directory or CLI. Operational checkpointing, side-effect replay, retries,
coordinator state and crash recovery belong to the project/harness.

## Bounded completion check

Before reporting completion of substantive authorized repository work, ask:

- Did a source-backed current fact, adopted convention/procedure or important routing
  boundary change? If yes, run scoped SYNC.
- Did we learn a reusable, **verified** failure/resolution? If yes, consider
  CAPTURE, not a guessed lesson.
- Did we rely on an unresolved premise that matters beyond this step?
  If yes, track it under the smallest appropriate owner.
- Is the only change task progress, a one-off test result, execution status or
  speculative hypothesis? If so, NO_CHANGE for durable memory.

Do not turn this check into a long completion report. Report only actual
writes or material uncertainties. Static lint is never semantic proof.

## Host hooks

Bootstrap/compaction hooks restore routing. Installed Codex/Claude Stop
adapters can request **one** REFLECT continuation after eligible tool activity
or failure, and OpenCode V1/V2 can insert a reminder into the next model
context after such a tool call. These are **eligibility signals** only;
neither guarantees a durable write, captures purely conversational decisions,
or reads the transcript for heuristic mining. Pre-compaction guidance preserves
pending candidate pointers, not persisted knowledge. See [hooks.md](hooks.md).
