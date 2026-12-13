# Hook-Assisted Context Delivery

Hooks are an optional runtime adapter for Context Management. They reduce the
chance that an agent forgets startup context, loses routing after compaction, or
starts a subagent without the repository context contract. REFLECT is a separate
agent reasoning procedure: see [reflect.md](reflect.md). The Codex/Claude adapters offer once-per-turn Stop reflection enabled by default when explicitly installed
continuation after observed substantive activity or failure. This remains a semantic *request* to
the agent, not proof that SYNC, CAPTURE, or TRACK_ASSUMPTION occurred.

Hooks do **not** replace the lifecycle in `SKILL.md`:

- hooks answer **when to re-surface context routing**;
- `understand` decides **what context is needed**;
- semantic audit decides whether context and source still agree;
- `sync` and maintenance decide whether durable context must change.

A hook must never claim that audit, REFLECT or sync happened, and current
routing hooks must never mutate `.agents/contexts/` automatically. Stop/idle
hooks must be per-host tested, bounded against recursion, and respect read-only
intent; pre-compaction is not guaranteed to allow
normal tool-driven persistence.

## Delivery contract

Keep hook output deliberately small:

1. Detect that `AGENTS.md` contains one valid `context-management` marker pair.
2. Inject a short routing/continuity reminder, not a context shard.
3. Tell the agent to re-read the managed block and lazy-load only the shard needed
   next.
4. Re-establish source authority after compaction or subagent creation.
5. Stay silent when Context Management is not initialized.

Do not inject all of `.agents/contexts/`, do not mirror the managed Context Index,
and do not run a hook on every model request when the host provides a narrower
lifecycle event.

## Supported host adapters

| Host | Adapter | Behavior |
| --- | --- | --- |
| Claude Code | `hooks/claude-codex-hooks.json`; opt-in `hooks/claude-failure-guard-hooks.json` | `SessionStart`/`SubagentStart` continuity; optional Bash post-tool failure detection. |
| Codex | `hooks/claude-codex-hooks.json` | Same command-hook contract; `SessionStart(source=compact)` restores routing immediately after compaction. |
| Antigravity / `agy` | `hooks/antigravity-hooks.json` | Uses `PreInvocation`, but injects only when `invocationNum == 0`. There is no native compaction event, so compact recovery is not guaranteed. |
| OpenCode V1 | `hooks/opencode/v1.ts` | Injects once per session, enriches the compact checkpoint, then performs one continuity injection after compaction. |
| OpenCode V2 | `hooks/opencode/v2.ts` | Injects once per session+agent, enriches the compact checkpoint, then performs one continuity injection after compaction. |

The adapters intentionally do not add a default `PreToolUse(Edit/Write)` path
router. That can be added later if repository experience shows it is necessary;
leaving it out keeps V1 deterministic and avoids context noise during exploration.

## Rulesync registration (canonical for Codex, Claude Code, OpenCode V2, AGY CLI)

Use the standalone Rulesync **v47.0.0 or later** CLI. The bundled
[canonical hooks](../rulesync/hooks.jsonc) use the original command providers;
Rulesync owns registration and its ownership lock, not semantic memory.
The visible `rulesync/` source directory is shipped with the skill (no
repository clone or remote executable hook source is required).

Install/update the skill globally with Skills CLI, then from the target
repository run the following (choose only installed targets):

```sh
CM="${AGENTS_HOME:-$HOME/.agents}/skills/context-management"
test -f "$CM/hooks/context_provider.py" && test -f "$CM/rulesync/hooks.jsonc"
rulesync generate --config "$CM/rulesync/rulesync.jsonc" \
  --input-roots "$CM/rulesync" --targets codexcli --features hooks --dry-run
rulesync generate --config "$CM/rulesync/rulesync.jsonc" \
  --input-roots "$CM/rulesync" --targets codexcli --features hooks
rulesync generate --config "$CM/rulesync/rulesync.jsonc" \
  --input-roots "$CM/rulesync" --targets codexcli --features hooks --check
```

Choose a comma-separated subset of `codexcli,claudecode,opencode,antigravity-cli`.
OpenCode V2 requires 2.2.1+ for active Stop continuation; use the V1 native
fallback for V1. AGY uses the current CLI hook schema. Add `--global` to each command for
user-scope output. Prefer one scope, not both. Commands resolve the shared
skill under `${AGENTS_HOME:-$HOME/.agents}` at **runtime**, without a
machine-specific Python or checkout path. The global skill installation is
the supported baseline; a nonstandard/project-local installation must set
`AGENTS_HOME` to its containing agent directory in the runtime environment
or explicitly adapt the canonical commands. Do not enable a global hook
that dynamically executes arbitrary repository-local scripts.

### One-time migration

1. Back up the native hook configuration and inspect project and user scopes
   (including inline Codex `[hooks]` in config.toml). Check for prior
   Rulesync-owned hooks and existing Context Management registrations.
2. **Before** first generation, remove only old Context Management entries
   using the legacy `hook_ops.py <provider> remove` with the original scope
   (including `opencode` and `antigravity`). Back up the old native plugin first. If a registration was manually added elsewhere, remove
   that entry explicitly. Do not remove unrelated hooks, and do not run
   the legacy installer afterward. Do not remove a Rulesync-managed entry
   using the legacy helper after migration.
3. Use the bundled config above (or an existing reviewed Rulesync config
   with `preserveUnownedHooks: true`, `delete: false`, and only hooks).
   Rulesync preserves unowned native entries such as Impeccable and RTK.
   It does **not** merge hook files across input roots: if your project
   already owns hooks through Rulesync, combine the desired definitions
   into ONE reviewed canonical file before generation. Do not run this
   standalone profile over a target with other Rulesync-owned hooks:
   they may be retired by its ownership reconciliation.
4. Review generated diffs, ownership lock, exact commands, and event counts;
   restart the runtime, explicitly trust hooks if required, and smoke-test.
   If generation fails, restore the backup instead of leaving a half-migrated
   registration. Use Rulesync for future generation and drift checks.

Only hooks are generated; do not enable other features on this profile.
The optional Claude failure guard remains opt-in: add its Bash-filtered
`postToolUse` and `postToolUseFailure` handlers from
[the legacy guard template](../hooks/claude-failure-guard-hooks.json) to the
Claude override arrays if desired, preserving the default REFLECT handlers.

### Compatibility boundary

The canonical profile now includes OpenCode V2 and Antigravity CLI. Do not
run a legacy native adapter alongside its generated replacement.

- OpenCode V2 uses SessionStart, prompt reset, completed/failed tool observations
  and Stop. Stop translates the shared REFLECT decision into exit code 2 and
  stderr feedback. OpenCode 2.2.1+ is required for continuation. Rulesync may
  miss SessionStart on cold start/resume and caches startup output into model
  requests. Keep startup/REFLECT routing in AGENTS.md as the baseline.
  Generated hooks do not yet reproduce the native sparse compaction checkpoint
  or per-agent inline reminder. Do not claim behavioral parity.
- AGY uses SessionStart with nested systemMessage, PreInvocation (invocation 0
  resets the activity guard), PostToolUse and Stop with decision=continue.
  Only fully idle, normal completion can continue; continuationActive prevents
  repeated continuation. No CLI compaction hook exists. Validate repeated turns
  and continuation on the installed AGY version.
- Commands use the shared skill path, not hook process cwd. AGY may run from
  .agents/; OpenCode wraps its command in POSIX sh for shell expansion.
- First migrate in a disposable project. Keep native rollback files until live
  startup, resume, compaction, repeated turns and worktree isolation have been
  checked. Generate only once per effective scope.

See upstream [input roots](https://github.com/dyoshikawa/rulesync/blob/v47.0.0/docs/guide/separate-input-root.md)
and [configuration](https://github.com/dyoshikawa/rulesync/blob/v47.0.0/docs/guide/configuration.md).
Run the optional binary integration regression with
`python3 -m pytest -q skills/context-management/tests/test_rulesync_hooks.py`
when Rulesync is installed; it generates only into a disposable project.

## Legacy Claude Code and Codex registration (migration / rollback only)

Both hosts accept the same command-hook shape for the events used here. Merge
`hooks/claude-codex-hooks.json` into the appropriate host configuration rather
than replacing existing hooks.

Typical locations:

- Claude Code: `~/.claude/settings.json` or `<repo>/.claude/settings.json`.
- Codex project: `<repo>/.codex/hooks.json`.
- Codex global: `${CODEX_HOME:-$HOME/.codex}/hooks.json`.

Project-local Codex hooks are the default for Context Management because the
provider is useful only in repositories that opted into the managed marker. Codex
loads project-local hooks only for trusted projects.

### Legacy registration after `npx skills` (not for new setups)

Installing with `npx skills` provides the skill files; it does not automatically
run this installer or register these runtime hooks. Use an explicit chained
command, setup task, or user-approved bootstrap. No skill startup should silently
modify host settings or bypass hook trust. The commands below assume the conventional
global `~/.agents/skills/` location; for a project-local or agent-specific
installation, replace that prefix with the actual installed skill path.
Run the helper from that directory. With no arguments it opens a small menu:

```bash
python3 ~/.agents/skills/context-management/scripts/hook_ops.py
```

The menu asks for the action and scope. Defaults are:

```text
Action: Install
Scope:  Project
```

Project scope resolves the Git root when available, falls back to the current
working directory, and writes `<project>/.codex/hooks.json`.

For scripting, use the explicit CLI. Project remains the default scope:

```bash
python3 ~/.agents/skills/context-management/scripts/hook_ops.py codex install
python3 ~/.agents/skills/context-management/scripts/hook_ops.py codex status
python3 ~/.agents/skills/context-management/scripts/hook_ops.py codex remove
```

Use global scope explicitly when the hook should apply to every Codex project:

```bash
python3 ~/.agents/skills/context-management/scripts/hook_ops.py \
  codex install --scope global
```

For non-Git projects or automation, override the project root explicitly:

```bash
python3 ~/.agents/skills/context-management/scripts/hook_ops.py \
  codex install --project-root /path/to/project
```

`CODEX_HOME` and `--codex-home` apply only to global scope. The helper discovers
`context_provider.py` relative to itself, so it does not hard-code whether the
skill was installed under `~/.agents/skills/`, `~/.codex/skills/`, or another
location.

To combine installation and explicit activation (from the project root):

```sh
npx skills add truong51972/coding-kit --skill context-management -g -y && \
  python3 ~/.agents/skills/context-management/scripts/hook_ops.py \
    codex install
```

Adjust the skill path if installed elsewhere. Review and trust the resulting
host hooks separately. Do not repeat registration on every agent startup.

The operation is idempotent. It removes stale Context Management registrations,
adds the continuity and REFLECT entries, and preserves
unrelated hook events, handlers, and top-level JSON fields. Invalid existing JSON
fails without rewriting the file.

`status` returns success only when the required continuity and REFLECT events
are registered. `remove` deletes only managed Context Management command
handlers; unrelated hooks remain intact.

Hook registration does not bypass Codex hook trust or managed-policy controls.
Review/trust the installed hook when Codex asks. The helper also does not modify
`config.toml` or enable feature flags on the user's behalf.

The shipped manual hook template assumes this conventional global install
location:

```text
${AGENTS_HOME:-$HOME/.agents}/skills/context-management/
```

If the skill lives elsewhere (including a project-local `npx skills` install),
prefer `hook_ops.py` from that directory; it resolves the provider path
relative to itself. Review template commands before enabling them: `npx skills`
does not rewrite host-specific hook configuration.

The shared Python provider handles only `SessionStart` and `SubagentStart`:

- startup/resume: inject the small routing reminder;
- compact: inject a compact-continuity reminder;
- subagent: remind the child that parent-loaded shards are not assumed inherited.

No context shard content is copied into the hook response.

## Experiences: shared provider, optional Claude post-tool observer

Experience lookup is intentionally **not** injected into SessionStart, and is
not listed in the Context Index. UNDERSTAND queries `experience_ops.py list`
only when the current task involves repeated failures or historical lessons.

The same `context_provider.py` can process a Claude Code Bash
`PostToolUse`/`PostToolUseFailure` event using `failure_guard.py`. To
enable this extra runtime guard, opt in explicitly:

```bash
python3 ~/.agents/skills/context-management/scripts/hook_ops.py \
  claude install --with-failure-guard
```

This installs the default continuity and REFLECT hooks **plus** a Claude-only
post-tool loop observer; no second SessionStart handler and no experience files
injected. Without the flag, only the separate failure-loop observer is omitted. The helper
removes stale handlers that point to the **old** standalone
`skills/experiences/hooks/experience_provider.py` when reinstalling; it keeps
unrelated hooks untouched. Review host-specific support before adding this
hook to Codex/T3; it is **not enabled** for them by default. Reinstalling
without the flag removes the separate failure-loop observer, not REFLECT.

The optional guard only emits a non-blocking suggestion after repeated errors;
it does not capture, edit or delete lessons. State is local to the session and
written outside the repository. Unknown exit statuses are ignored if the event
does not imply failure. For hosts without a compatible post-tool lifecycle,
use `failure_guard.py observe` manually or omit the runtime guard.

After updating from the former separate `experiences` skill, remove that old
skill installation via your skill manager when convenient. Its existing
`.agents/experiences/` and personal notebook data require **no migration**.

## Antigravity / `agy` (legacy rollback only)

Merge `hooks/antigravity-hooks.json` into `.agents/hooks.json` or the global
Antigravity hooks configuration.

The legacy Antigravity template uses `PreInvocation` rather than the current
`SessionStart`. The legacy adapter therefore executes at each
invocation boundary but emits context only for `invocationNum == 0`; later calls
return an empty object. This keeps token overhead near zero after bootstrap, but
there is still a small process-spawn cost for the configured command hook.

Do not emulate compaction detection by scraping the transcript. The transcript is
host-owned runtime data and would make this integration brittle. Until the host
exposes a compact lifecycle event, rely on the agent's compacted state plus normal
`understand` behavior.

## OpenCode (native V1 fallback / V2 rollback)

OpenCode exposes the compact boundary directly, which is the most important hook
for this integration. Two thin adapters are shipped because V1 and V2 use
different plugin APIs:

- V1: `experimental.chat.system.transform` plus
  `experimental.session.compacting`;
- V2: `ctx.session.hook("context")` plus `ctx.session.hook("compaction")`.

Choose the adapter that matches the installed OpenCode major version and copy or
symlink it into the repository plugin directory. For V1:

```bash
mkdir -p .opencode/plugins
cp ~/.agents/skills/context-management/hooks/opencode/v1.ts \
  .opencode/plugins/context-management.ts
```

For V2:

```bash
mkdir -p .opencode/plugins
cp ~/.agents/skills/context-management/hooks/opencode/v2.ts \
  .opencode/plugins/context-management.ts
```

OpenCode automatically loads local plugins from `.opencode/plugins/`. The
adapters keep small in-memory sets so bootstrap is injected once per session
(V1) or session+agent (V2), while a compaction marks the session for exactly one
continuity refresh.

On compaction the adapter asks the checkpoint to preserve only the active
objective, decisions, blockers/next move, and names or purpose of context shards
that materially affect the task. It explicitly avoids copying whole shards into
the summary. The first model request after compaction receives one small
continuity reminder, then normal zero-injection operation resumes.

V1 and V2 plugin implementations are not interchangeable. Re-check the upstream
plugin contract when upgrading across those major APIs.

## Proactive REFLECT adapters

The Rulesync profile registers continuity and bounded `Stop` reflection for
Claude Code and Codex by default. The commands below are legacy rollback
examples only; never combine them with generated registrations:

```sh
python3 ~/.agents/skills/context-management/scripts/hook_ops.py \
  codex install
python3 ~/.agents/skills/context-management/scripts/hook_ops.py \
  claude install
# Claude Code can also enable --with-failure-guard
```

These adapters register `UserPromptSubmit` (reset per-turn state and
inject a short non-blocking REFLECT reminder, including for read-only
investigations), `PostToolUse` for tool activity, and `Stop`. Claude also observes `PostToolUseFailure`.
Claude also gets `PreCompact` summary guidance. A successful source edit, a
confirmed failure, or two observed non-memory tool events make a turn eligible
for one Stop REFLECT continuation. This includes shell/MCP investigations
without source edits. A single ordinary tool call and plan-mode calls do not
arm the guard. Known memory-only edits are excluded, including Claude's
changed-files metadata where available; unknown shell writes are not inferred
from command text. Signals are eligibility only, not proof of root cause,
recovery, or completed REFLECT.

State contains bounded activity counts, Boolean signals and turn IDs, scoped
by host/session/worktree; no tool payloads, prompts or transcript are stored.
Per-state locking bounds concurrent transitions. The first eligible Stop
consumes the opportunity before requesting continuation. Repeated Stop and
`stop_hook_active=true` are silent. Synthetic Codex continuation prompts do
not reset the guard. The agent reviews current facts, adopted workflows,
failed approaches and verified reusable resolutions using existing REFLECT,
SYNC and CAPTURE. Read-only intent still forbids durable writes; NO_CHANGE is
normal. Pure conversation relies on agent-level REFLECT. No automatic capture
or second Experience Stop handler is installed.

Claude's pre-compaction adapter emits summary instructions for pending
knowledge candidate pointers; Codex PreCompact is intentionally not used as
a persistence opportunity. No host hook guarantees reflection after a crash,
interrupt, permission rejection, or unobserved external write. Verify hook behavior against the installed host version.

`status` reports registration, **not** proof of observed execution. Run
`remove` to remove managed hooks while preserving unrelated handlers.
Reinstall to reconcile existing continuity-only or previous launcher-based
registrations with the current default. An existing launcher file is not deleted.

The native OpenCode V1 fallback and V2 rollback plugins inject a small
REFLECT reminder into the **next available model context** after an observed
successful write/edit tool call; this does not create a new model turn at idle.
Compaction preserves pending candidate pointers. OpenCode V1 and V2 plugin
APIs differ; match the installed major version and verify locally. No generic
T3-specific completion hook contract has been established. Execution
checkpoints and retries remain the host/project's responsibility.

## Host smoke-test checklist (manual)

CI validates Python hook state transitions and representative Codex/Claude
event payloads, plus OpenCode TypeScript parsing. It does **not** start a real
host process or prove the host delivered these events. Before rolling out the hooks, test the installed host version in a disposable repository
with a valid Context Management managed block in `AGENTS.md`:

1. **Register and restart:** install the matching host adapter, run
   `hook_ops.py <host> status`, then restart the host so it reads the
   updated config. Status must say reflection **registered**, not executed.
2. **Read-only turn:** ask for a code review without edits. Confirm no new durable memory; a review with sufficient activity may receive
   one bounded REFLECT continuation.
3. **Source edit:** make one edit through a supported tool. Confirm exactly
   one bounded Stop REFLECT continuation; a repeated Stop must not loop.
4. **Mixed source/memory sequence:** edit source, write a context shard,
   edit source again, and stop. Confirm the pending source signal survives
   the memory write and only one bounded REFLECT runs. A later memory-only
   turn must not request a Stop continuation.
5. **Codex patch contract:** use `apply_patch` on a memory-only file (no
   Stop); then a source file or a mixed patch (one Stop). Check actual host
   payloads rather than relying on synthetic test fixtures alone.
6. **Compaction:** trigger compaction with a pending candidate. Verify
   concise pointers survive, but no persisted SYNC is falsely reported.
   Test OpenCode V1 and V2 separately with their matching plugin versions.
7. **Uninstall and compare:** run `hook_ops.py <host> remove` and confirm
   unrelated hooks survive. Record any host version, observed event names,
   duplicate reminders and latency before wider rollout.

No hook may silently write memory or turn operational CHECKPOINT into an
implicit responsibility. If an expected event is unavailable in the
installed host, leave REFLECT at the agent-procedure level.

## Overhead budget

Treat hook injection as a sparse cache invalidation mechanism, not a prompt layer.
A normal session should see approximately:

```text
startup             one small reminder
subagent start       one small reminder per child/agent
compaction           one small compact instruction + one continuity reminder
ordinary tool calls  no context injection; optional Claude Bash guard can emit
                     a single advisory when repeated failures are detected
```

The provider should remain much smaller than the shard it points to. If a future
adapter starts repeatedly injecting full context, remove or redesign that adapter.

## Failure and security rules

- No valid managed marker pair: no-op.
- Malformed hook input: fail open with no context mutation.
- Hook failure must not rewrite repository context.
- Keep command hooks read-only with respect to the repository.
- Review hook files before trusting them; they execute with the host process's
  local permissions.
- Host-specific adapters are runtime compatibility code. Durable repository facts
  remain in `AGENTS.md` and `.agents/contexts/`, not in hook scripts.

## Upstream references

- Claude Code hooks: <https://code.claude.com/docs/en/hooks>
- Codex hooks: <https://developers.openai.com/codex/hooks>
- Antigravity hooks: <https://antigravity.google/docs/hooks>
- OpenCode V1 plugins/hooks: <https://opencode.ai/docs/plugins/>
- OpenCode V2 plugins/hooks: <https://opencode.ai/v2/docs/build/plugins>
