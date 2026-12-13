# Hook-Assisted Context Delivery

Hooks restore small routing reminders and request bounded REFLECT after
substantive activity. They never audit, sync, or write durable knowledge.
AGENTS.md and the skill remain the baseline even when runtime events are missed.

## Registration

Rulesync v47+ is the only registration manager for this skill.
The canonical source is [rulesync/hooks.jsonc](../rulesync/hooks.jsonc);
runtime handlers live in [scripts/context_provider.py](../scripts/context_provider.py)
and [scripts/reflection_hooks.py](../scripts/reflection_hooks.py).
Skills CLI installs the skill, not its host registrations.

From the target repository, after installing/updating the shared skill:

```sh
CM="$(git rev-parse --show-toplevel)/.agents/skills/context-management"
test -f "$CM/scripts/context_provider.py"
rulesync generate --config "$CM/rulesync/rulesync.jsonc" \
  --input-roots "$CM/rulesync" --targets codexcli,opencode --features hooks --dry-run
rulesync generate --config "$CM/rulesync/rulesync.jsonc" \
  --input-roots "$CM/rulesync" --targets codexcli,opencode --features hooks
rulesync generate --config "$CM/rulesync/rulesync.jsonc" \
  --input-roots "$CM/rulesync" --targets codexcli,opencode --features hooks --check
```

Choose only installed targets: codexcli, claudecode, opencode (V2),
antigravity-cli. The bundled canonical profile is for **project scope**.
The POSIX command resolves the provider from the hook process's current Git
worktree (including a nested cwd such as .agents), then from AGENTS_HOME
if set, then from HOME/.agents. No manual environment export is needed.
If the script is absent or unreadable everywhere, or python3 is unavailable,
the command exits 0 without output. A real provider's exit status and streams
are preserved, including OpenCode's intentional exit 2.

For a global skill installation, set CM to the installed global skill path
when generating **project-scoped** hooks; the same runtime fallback works.
For user-scope hook registration, use a reviewed copy of the canonical source
with the literal scope=project; replaced by scope=global; in every command
before generating with --global. This disables worktree lookup so a global
hook cannot implicitly execute code from an untrusted repository. Keep
AGENTS_HOME pointing only to a trusted shared installation. Do not generate
the unmodified project profile with --global, and do not register both scopes.
The resolver uses the hook process cwd, not arbitrary paths supplied in JSON.

## Migration and removal

1. Back up native configurations and the Rulesync ownership lock. Inspect both
   project and global scopes: Codex hooks.json and inline config.toml; Claude
   settings.json; AGY .agents/hooks.json; OpenCode .opencode/plugins/.
2. Remove only old manually registered Context Management entries and native
   context-management.ts plugins before enabling the generated replacement.
   Preserve unrelated handlers, permissions and settings. Update any existing
   canonical commands from the old provider path to scripts/context_provider.py
   in the same migration as the skill update.
3. If a project already owns hooks through Rulesync, combine desired handlers
   into its single canonical hooks file. Input roots replace entire hook files;
   they do not merge handlers. Keep preserveUnownedHooks: true and delete: false.
4. Dry-run, generate, review the diff and lock, restart the host, and explicitly
   trust hooks where required. Run --check and smoke-test actual delivery.
5. To remove generated hooks, remove just the desired definitions from the
   canonical source and regenerate for the same targets/scope. Verify unrelated
   entries survive. Roll back by restoring matching configuration/lock backups
   and the previous skill version if necessary, not by running a second installer.

## Host contracts and limits

| Target | Events and behavior |
| --- | --- |
| codexcli | SessionStart (including compact), SubagentStart, prompt reset, PostToolUse, Stop JSON block decision. |
| claudecode | Same continuity and REFLECT, plus failure observation and PreCompact guidance. |
| opencode | V2 startup, prompt reset, tool observation, Stop continuation via exit code 2 and stderr. |
| antigravity-cli | SessionStart, PreInvocation reset, PostToolUse, Stop decision=continue at normal fully-idle completion. |

OpenCode V2 requires 2.2.1+ for active Stop. Rulesync can miss SessionStart at
cold start/resume and may cache startup output into model requests. The
generated profile does not reproduce the former native sparse compaction or
per-agent inline reminder. OpenCode V1 is no longer bundled. AGY has no
compaction lifecycle and may run hooks from .agents/. Verify payloads and
repeated turns in the actual host before rollout. Preserve prior installations
as external backups until acceptance, not as parallel registration sources.

## REFLECT and optional failure guard

The shared state machine tracks bounded activity, failure signals and turn IDs,
isolated by host/session/worktree with locking. A successful source edit,
confirmed failure, or two non-memory tool observations can arm one continuation.
Known memory-only edits and plan-mode calls are excluded. The first eligible
Stop consumes the opportunity before requesting reflection; repeated Stops and
synthetic continuation prompts must not re-arm it. No transcript or tool
payload is stored. No hook guarantees execution after crashes or interrupts.
Read-only intent forbids durable writes; NO_CHANGE is normal.

For Claude Code only, optionally append a Bash-filtered command handler to
each canonical claudecode postToolUse and postToolUseFailure array. Copy the
sessionStart command (host claude-codex), replace its matcher with Bash,
and keep the existing REFLECT entries. Dry-run and generate. To disable,
remove only those optional entries and regenerate. The failure_guard.py
observe CLI remains available to other hosts. No eager experience injection.

## Verification

Run the Python regression tests and optional actual-binary generation tests:

```sh
python3 -m pytest -q skills/context-management/tests
```

The latter require Rulesync on PATH and generate only in disposable directories.
Neither registration nor synthetic event tests prove runtime delivery.
In a disposable managed project, check cold startup/resume, read-only work,
memory-only edits, substantive edits, one bounded continuation, the next
independent turn, compaction where supported, separate worktrees, and removal
while preserving unrelated registrations. Record actual host versions and
event payload contracts. Keep output pointer-oriented; never inject full
context shards or persist operational checkpoints.

Upstream: [Rulesync configuration](https://github.com/dyoshikawa/rulesync/blob/v47.0.0/docs/guide/configuration.md),
[Codex](https://developers.openai.com/codex/hooks),
[Claude Code](https://code.claude.com/docs/en/hooks),
[AGY](https://antigravity.google/docs/hooks),
[OpenCode V2](https://opencode.ai/v2/docs/build/plugins).
