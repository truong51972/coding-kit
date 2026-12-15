# Stateful native work-item dispatcher

T3 Code [v0.1.16 workflow SDK](https://github.com/pingdotgg/t3code/blob/v0.1.16/skills/t3-workflows/SKILL.md) and [thread CLI](https://github.com/pingdotgg/t3code/blob/v0.1.16/apps/server/src/cli/thread.ts). GitHub owns work-item status, T3 owns execution, and this workflow owns dispatch and event routing.

## Flow

```mermaid
flowchart TD
    T[Dispatcher tick] --> S[Sync Backlog Properties]
    S --> B[Read board and stored mappings]
    B --> C{Existing native thread?}
    C -->|No| E{Ready or resolved Blocked and WIP available?}
    E -->|Yes| R[Reserve and verify In Progress]
    R --> N[t3 thread start in native worktree]
    N --> M[Persist thread ID]
    C -->|Yes| F{Actionable event?}
    F -->|Ready or new resolved blockers| A[Recheck and claim]
    A --> Q[t3 thread send]
    F -->|Trusted feedback or idle reminder| Q
    F -->|Ambiguous delivery| H[Reconcile or manual recovery]
    F -->|None| Z[End tick]
    M --> Z
    Q --> Z
    N -.-> W[Native PR watcher: CI conflict merge close]
    W -.-> Q2[Same native conversation]
```

One short-lived dispatcher, no worker agent workflow, no structured result schema,
no fixed initial agent model/effort or runtime mode, no agent timeout. Explicit quota exhaustion may reconfigure an already linked thread. Normal T3 turns,
subagents, worktree setup, permissions and native watcher behavior remain native.
New launches pass `--worktree origin/<default-branch> --branch soren/issue-<number>` to native T3 (for example, `soren/issue-235`). Before reserving or claiming the work item, the dispatcher checks actual local branch refs and live origin heads, including conflicting parent/child refs. An existing ref leaves the issue unclaimed and reports a collision; an unavailable ref lookup fails closed. The owner must reconcile or remove stale refs only after verifying they are no longer in use. No automatic adoption, deletion, renaming, or random suffix fallback. Git origin must be readable non-interactively. The check is not atomic with native launch: if a later conflict causes launch failure, the existing launch reservation requires normal recovery.

The branch name is recorded in new launch reservations and retained through recovery. Existing state without a branch remains valid; tracked threads continue on their existing branches. A reopened issue without a mapping can launch only after the deterministic name is available again.

Start omits `--wait`. Event delivery uses native `t3 thread send --json`: start idle threads, queue active turns, never explicitly steer. Messages use a single XML envelope (`<workflow-message source="work-item-dispatcher" event-id="..." event-type="...">...</workflow-message>`) with escaped content. A native PR watcher stays responsible for CI/conflicts/merge after the agent marks the change ready; idle recovery reconciles lost or unhandled lifecycle events without mutating the board itself. Check for pending input before reservation and immediately before send. T3 v0.1.16 can still answer a question that appears in the final race window; an `answered` acknowledgement is treated as a recovery-required failure, not a successful event, and is never retried blindly. XML is provenance guidance, not authentication or a guard against this race.

| Event | Owner / behavior |
| --- | --- |
| Ready / Blocked with all native blockers completed | Dispatcher verifies eligibility, reserves and claims In Progress; creates a thread or resumes its existing mapping |
| Issue feedback | Dispatcher forwards new trusted human comment links |
| PR general comments / inline feedback / submitted reviews | Dispatcher discovers trusted human links independently of thread sendability and retries unacknowledged feedback on subsequent ticks, including In Review |
| CI, head changes, conflict, PR merge/close | Native PR watcher (ask agent to watch until merged) |
| Idle work in progress | Generic dispatcher check-in after ten minutes of quiescence, regardless of PR state or watcher. Suppress live runs, known background work, user input, archived/settled/snoozed threads and cancelled turns. |
| Closed issue | Remove JSON state only after confirmed closure, quiescent thread and no unresolved reservation |
| Archived/missing board item | Stop routine routing; retain state unless closure is independently verified |
| Lost start or send acknowledgement | Reconcile; never blindly launch/send twice |

WIP is bounded by both the host-wide `CONFIG.concurrency` (default three across all enabled repositories) and each repository's `maxWip` (default three). Count open board items in configured In Progress/In Review states plus uncertain launch reservations not already counted. It is not T3 provider-level concurrency. Manual WIP counts. Blocked work releases its board WIP slot. Backlog
is never pulled. Dependencies must be closed as completed; Blocked requires at
least one dependency, and the same resolved dependency set is not retried
automatically. No merge, deployment or issue closure by the dispatcher. The agent
continues on the native watcher merge wake and follows repo-specific verification
policy; a separate deployment event source is not yet wired.

## Thread initialization and identity

Configure the [GitHub Agent Identity skill](../../skills/github-agent-identity/SKILL.md)
and local GHA profile `soren` before enabling unattended dispatch. The initial
brief declares identity from `CONFIG.agentName` and `CONFIG.agentProfile`,
references that skill and [Agentic SDLC](../../skills/agentic-sdlc/SKILL.md),
and provides the issue URL, verified claim and project-specific status mapping.
Only T3-specific instructions (native PR watcher after ready-for-review, normal CI waits and XML
notification semantics) are included. The skills own permission routing and SDLC
rules; repository instructions own local policy. Ensure both skills are available
in the agent's environment.

The dispatcher uses the existing authenticated `gh` for its coordination
operations and does not inject credentials into the thread. Agent identity is
routing guidance, not a security sandbox; see the identity skill for details.
Subsequent XML notifications carry the event type, identifier and concise event
context or feedback links, not a repeated copy of the skill instructions.

Host trust defaults to the authenticated native `gh api user` human, resolved on every discovery tick; no personal login or numeric account ID is built into the dispatcher. Use your own authenticated human account; explicit host allowlists are optional. Optionally set `T3_DISPATCH_COMMENT_AUTHOR_IDS` to a comma-separated explicit list of positive GitHub user IDs. Only GitHub User authors in this list are forwarded; bots, including Soren, are ignored by dispatcher. The existing property-import
author allowlist is independent. GitHub comments posted by a connector using
the same human account remain indistinguishable from that account's own comments.

T3 0.1.16 [PR watcher source](https://github.com/pingdotgg/t3code/blob/v0.1.16/apps/server/src/orchestration-v2/pullRequestWatch.ts)
filters remarks from the authenticated viewer (or PR author as fallback).
Therefore `events.prFeedback: true` is the repository default for a human-authenticated
T3 host. Dispatcher handles only human remarks on native-linked PRs in the
same repository, not CI/conflicts. If native T3 is configured with a separate
agent identity and verified to wake on human feedback, disable this flag to
avoid duplicate notifications. Native watcher may still wake on Soren comments
when using a human credential; agent must ignore its own bot feedback and
reconcile the PR before acting. Verify this on the live server before enabling.

## Persistent mapping and recovery

Dispatcher-owned files, relative to the deployed workflow definition:

```text
~/.t3/workflows/
├── work-item-dispatcher.ts
└── work-item-dispatcher/
    ├── projects.json
    └── state/
        └── owner/
            ├── omni-agent/
            │   ├── 255.json
            │   └── 256.json
            └── coding-kit/
                └── 42.json
```

The registry and state are host-local. State uses canonical lowercase owner/repo and numeric issue filenames. No T3 Workflow Store API or direct database access is used; T3 still journals durable workflow steps.
Values contain board/item ID, deterministic dispatch title, native thread ID,
issue comment cursor, seen PR remark IDs, launch/reminder times, last attempted
blocker fingerprint, and pending delivery metadata when applicable.
No mirrored Kanban state, conversation history or CI result storage. Writes use a unique same-directory temporary file, flush and atomic rename. State is validated on read and write; malformed or unreadable files block new claims. The dispatcher is the sole writer (`concurrency: 1`); do not edit files or run another dispatcher against the same directory concurrently. This is not a multi-file transaction or a distributed lock.

Reserve before changing status or launching. A lost launch acknowledgement
looks up the exact dispatch title in the registered native project; exactly
one matching top-level thread is adopted, otherwise keep the reservation
for manual recovery. Do not rename a thread while launch recovery is pending.
Eligibility drift (status, dependency set or newly pending board metadata)
observed before any claim or launch/send is reported as a non-error `skipped`
result, not a new event. The dispatcher releases only its own unclaimed
launch reservation or unsent resume marker on that path; existing linked
threads remain untouched. After an attempted mutation, launch or delivery,
failures keep the recovery reservation. The journal identifies the failed
operation and allowlisted/sanitized reason, never raw stderr or credentials.
Send reserves a marker before the CLI call; a lost acknowledgement is recovered
only if the corresponding user-message marker is visible in the latest 50
messages. An invisible queued delivery is ambiguous and is not resent. Accept native `started` and `queued` acknowledgements only. Recovery recognizes the XML envelope only.
Replay rereads the authoritative mapping and board item before routing.
These operations are not an atomic transaction with GitHub/T3; they fail
closed, preferring manual reconciliation to duplicate execution.

For recovery inspect `work-item-dispatcher/state/<owner>/<repo>/<issue>.json` beside the workflow,
`t3 thread list --project /path/to/repo --json` and
`t3 thread show THREAD_ID --messages 50 --json`. If the owner verifies no
thread was created, or no delivery occurred, repair the exact entry and actual
board status manually. Do not delete a mapping while a conversation may still
own the work. Closed issues are cleaned only after fresh issue closure checks and a quiescent native thread with no active run, pending request, background task, open PR or active watcher. Unresolved reservations, unreadable threads and open issues retain their state. A reopened Ready issue whose state was cleaned may create a fresh conversation; the previous T3 conversation remains intact. A settled conversation is not automatically woken. Moving its still-open issue back to Ready explicitly requests a replacement in the existing worktree, subject to the recovery guards below. Archived, snoozed and pending-input conversations are not automatically woken. Keep the native
watcher enabled for ready PRs; it can stop on merge/close, user stop, exhaustion
or read failure. In Progress recovery sends a generic check-in to the same
quiescent thread after the threshold (and not more often than that threshold).
It does not inspect PR/check state or external jobs, promote PRs, or change
board status itself. T3 v0.1.16 Waiting can be quiescent even with a native
watch. Its [thread detail projection](https://github.com/pingdotgg/t3code/blob/v0.1.16/apps/server/src/mcp/OrchestratorMcpService.ts#L1140-L1152) can expose a historical waiting run as `activeRunId`. Explicit issue/PR feedback can use native queue-mode send in Waiting even with that ID. A native `monitor` with exact `pull-request-watch:github.com/<owner>/<repo>#<number>` task ID matching a currently watched linked GitHub PR is not blocking background execution, including when `awaited: true`. Unknown, mismatched or mixed background execution tasks still block Waiting delivery; delegated thread waits, pending input and archived/settled/snoozed guards remain intact. Generic idle reminders also exempt these verified watches but retain the stricter active-run guard and remain In Progress only. In Review without new feedback is a valid wait, not a reason for periodic reminders. When delivery is guarded, the journal reports deferred feedback with allowlisted `blockingReasons` and its cursor stays unacknowledged, allowing the next tick to rediscover it directly from GitHub; no extra queue or state migration is needed. Deferred feedback also reevaluates due In Progress recovery against a fresh thread snapshot, without bypassing recovery guards or sending a second message after acknowledged feedback.
Feedback-read errors do not suppress a due check-in: failed feedback remains
eligible for retry, and the tick reports the failure. Before sending, the
dispatcher rechecks the board and then the thread. A failed read before
any send releases an unclaimed delivery reservation; ambiguous native
send acknowledgements still require reconciliation without blind replay.
The agent reconciles its actual work, including CI, external builds or training,
and verifies project gates before changing status. A valid external wait can
continue after the check-in.

## Backlog Properties sync

This is the bridge for issue authors such as ChatGPT whose connector can create
issues but cannot write every native GitHub property. No coding agent or LLM
is needed for the import. Each tick syncs open, non-archived issues from the
registered Project in Backlog, Ready or Blocked even when capacity is zero.

### Exact issue-body contract

The installable skill owns the author-facing [GitHub metadata import contract](../../skills/agentic-sdlc/adapters/github-backlog-import.md), including exact syntax and native property mapping. The dispatcher implements that contract; runtime-specific trust, sync and recovery rules are below.

### Sync and recovery rules

- The registered board must already contain the issue (use GitHub Project
  auto-add or add it manually). Status is not imported. The importer never
  approves work or dispatches a Backlog item.
- Only host-trusted property authors (author and last editor, when edited) can supply metadata. Default: authenticated native gh human. Set `T3_DISPATCH_PROPERTY_AUTHORS` to a comma-separated list of trusted GitHub logins if needed. Repository configuration cannot expand this allowlist.
- Native relationships are additive, including completed dependencies. Existing
  conflicting scalar values or parent assignments are not overwritten. Do not
  create missing types, Priority fields or options automatically. Priority
  currently targets a Project single-select, not an organization Issue Field.
- Reject legacy headings and nested subsections. Validate exact syntax and reference existence; check dependency and parent
  cycles before adding links. No reparenting. Coordinating parent issues with
  sub-issues are not autonomous dispatch candidates.
- Independent source/reference and eligibility reads run in batches of at most
  three; reference IDs and field definitions are reused for the tick. Native
  mutations stay sequential so cycle checks see preceding changes. Do not cache
  mutable dependency or status observations across writes.
- Read back each native property or relationship before consuming it. Retry
  verification within the tick after 0.5, 1, 2 and 4 seconds when needed; never
  blindly repeat a mutation. Partial failures leave only unverified fields or
  targets. Continue independent targets after deterministic rejection; defer
  remaining graph changes if a graph operation is uncertain. Already-applied
  links are harmless on retry. A body edit detected during import prevents
  cleanup, not rollback. GitHub has no body compare-and-set; avoid concurrent edits.
- A pending or invalid property import pauses new dispatch for that registered
  board (an inverse relationship could affect another item). The dispatcher
  also rechecks pending properties before each claim. Fix the issue body or native
  conflict and the next tick retries; other registered boards continue. After
  successful cleanup, re-read the board and dispatch in the same tick if eligible.
- The dispatcher journal reports synced fields, partial relationship targets and
  failed field/target reasons without raw CLI output or credentials. No issue
  comment is posted on every polling tick. Once consumed, native GitHub fields
  remain authoritative and are not overwritten by the workflow.
- Use native tools for labels, assignees and milestones. Status is owned by the
  SDLC lifecycle. Iteration, size, estimate and other property types are outside
  this contract.

## Setup and operation

- Add the primary checkout to T3, then register it with the dispatcher. The host-local `work-item-dispatcher/projects.json` lives under the deployed workflow directory (normally `~/.t3/workflows/`). Each tick reads the explicit absolute-path allowlist, validates the native project via CLI, and reads `t3-workflow.json` only at registered roots. No folder scans, database access or direct MCP calls. The registry is independent of T3 add/remove/archive; update it explicitly when projects change.

  From the primary repository root (not a linked worktree), register the current project without typing its absolute path:

  ```bash
  t3 workflow start work-item-dispatcher \
    --input "{\"addProject\":\"$PWD\"}" \
    --key "$(date +%s%N)"
  ```

  The shell expands `$PWD` to the current directory before invoking T3. Use the absolute-path form if registering or removing a different checkout:

  ```bash
  t3 workflow start work-item-dispatcher --input '{"addProject":"/path/to/project"}' --key "$(date +%s%N)"
  t3 workflow start work-item-dispatcher --input '{"removeProject":"/path/to/project"}' --key "$(date +%s%N)"
  ```

  Registration-only runs never claim work. Add requires an enabled root config and a resolvable native T3 project. The registry may also be edited directly as `{"projects":["/path/to/project"]}`; do not edit concurrently with registration. Empty or missing registry returns setup instructions; removal retains existing thread mappings.
- Opt in with `t3-workflow.yaml` (v2; see [JSON Schema](t3-workflow.schema.json)). Legacy JSON v1 remains supported; both files at once are invalid. Install the pinned YAML parser next to the deployed dispatcher before migrating (Node/npm on the host):
  `npm install --prefix ~/.t3/workflows --no-save --ignore-scripts yaml@2.8.2`.
  No parser is needed for existing JSON v1 files.

  ```yaml
  version: 2
  enabled: true
  maxWip: 3
  routing:
    profile:
      - "[codex]gpt-6-luna:high"
      - "[opencode]deepseek-v4-flash:high"
      - "[opencode]ember:high"
  ```

  The strings are ordered native provider instance/model/optional reasoning targets. Codex uses `reasoningEffort`, OpenCode uses `variant`; OpenCode shorthand expands to `opencode/<model>` (use a qualified native slug for other upstream providers). Verify the actual instance, slug and reasoning variant on the live host. No quota threshold or task-level routing. Initial dispatch still uses the native project default. Confirmed quota exhaustion suspends ordinary message delivery; the dispatcher reserves and read-backs a model change, then sends one resume message. It never retries the same model with another effort in that chain. If no candidate remains, execution pauses without changing board status. Unknown errors retain existing handling. The per-item chain and reservations survive restart; ambiguous delivery still fails closed.

  For explicit redispatch, settle the old thread and move the issue to Ready. The existing thread must be quiescent with no approvals, background tasks or active watcher; the branch and Git common directory must match. T3 v0.1.16 exposes `existing_worktree` via native MCP but not via the host CLI. Until the CLI exposes this operation, configure a host-only `~/.t3/workflows/work-item-dispatcher/mcp-client.json` (mode 0600) with `url` (loopback /mcp endpoint) and `token` (an authorized native T3 OAuth MCP client access token, not a pairing token). Do not commit it. The dispatcher never logs credentials or sends them to GitHub. Without this explicit host capability it leaves Ready unchanged and reports `replacement-client-required`. A new top-level conversation reuses the exact worktree and starts with a resume brief; the previous mapping is retained in history. It does not automatically replace threads left In Progress or In Review. Native watcher/feedback reconciliation is part of the new brief. Lost launch acknowledgements are reconciled by the reserved title and verified workspace, not blindly retried.

  Legacy v1 example:

  ```json
  {
    "version": 1,
    "enabled": true,
    "maxWip": 3
  }
  ```

  Optional overrides: `provider` (only `github`), `board.id` (required if multiple linked boards match), `board.statuses` (backlog, ready, inProgress, inReview, blocked), `board.priorityField`, `events.issueFeedback`, `events.prFeedback`, and `events.idleReminderMinutes` (default 10; 0 disables recovery). Existing explicit `idleReminderHours` is supported as a deprecated alternative; specifying both is invalid. Unknown fields, duplicate status names, invalid values and symlink configs are rejected. All five mapped status options must exist. Changes take effect on the next tick from the primary checkout. Removing/disabling the file stops routing and new claims for that repository, but never deletes its thread mapping or stops its native watcher. Only use trusted checkouts.
- The host owns global WIP, scheduling, credentials and trusted authors; set `T3_DISPATCH_AGENT_PROFILE` and `T3_DISPATCH_AGENT_NAME` if overriding Soren. Configured repositories with board/discovery errors are reported independently; when their WIP is unknown, new global claims fail closed, while valid repositories can still sync and reconcile existing events. No round-robin scheduling.
- Sync each intended repository config to its local T3 checkout; register each intended primary checkout.
- Install the updated `agentic-sdlc` and `github-agent-identity` skills, install
  GHA and verify the local `soren` profile and repository permissions first.
  See the [GHA quickstart](../../skills/github-agent-identity/README.md) for setup
  and Actions write access to rerun failed CI. Verify native `gh` has authorized
  Project write access and read-back on a disposable item. Remove any old
  generated identity line from instruction files; the dispatcher now supplies
  it per new thread.
  The local T3 server must be reachable via its own `t3` CLI on PATH.
- **Clean cutover:** stop automatic dispatch and drain all existing dispatcher runs before installing the new definition. Confirm there are no work items that still depend on prior thread mappings (including idle threads waiting for CI, review, or dependency resolution) and no unresolved delivery/launch reservations. Reconcile unfinished work manually before making it Ready. The dispatcher starts with fresh JSON state files; no previous native store mappings or cursors are read, migrated, or deleted. Register projects again in `work-item-dispatcher/projects.json` via the native workflow input, or populate that file manually. GitHub data, conversations and worktrees are not modified by the cutover.
- No custom MCP transport or token is required. Register intended projects before enabling unattended dispatch.
- Start with `CONFIG.autoDispatch: false` in the deployed copy; manual scan:
  `t3 workflow start work-item-dispatcher --input '{}' --key "$(date +%s%N)"`. Verify a disposable
  Ready issue, native launch and project defaults, GHA author on a real comment,
  native GH board transition and read-back,
  native delivery (idle, active, native PR watcher), human PR feedback, Soren comment filtering, watcher conflict
  wake, blocker resume and persistent state after restart. Then enable the
  interval. The checked-in default retains the existing automatic schedule. Validate project discovery and both WIP limits before enabling.
- The agent reports actual evidence, PR, blockers, board status and next action
  in the same conversation and on GitHub through GHA; the dispatcher journal
  reports coordination results without posting fallback comments as the owner.

## Tests

```bash
npm install --prefix t3-workflow/work-item-dispatcher --no-save --ignore-scripts yaml@2.8.2
node --experimental-strip-types --check t3-workflow/work-item-dispatcher/work-item-dispatcher.ts
node --test t3-workflow/work-item-dispatcher/tests/workflow.test.mjs
```

Mocked tests cover metadata import and native dependency checks, persistent
launch/resume, capacity, missing acknowledgement,
replayed delivery, human/bot comment routing including linked PR reviews,
pending input and idle reminder guards, explicit registry registration/removal, real temporary-directory JSON persistence, atomic write failure, malformed state, repository isolation, closed-issue cleanup and unresolved reservations, native CLI pending-question race with recovery, accepted queue/start acknowledgements and same-thread feedback during native PR watch. Live T3 v0.1.16, GHA installation,
native watcher identity and deployment-event integration are separate checks.
