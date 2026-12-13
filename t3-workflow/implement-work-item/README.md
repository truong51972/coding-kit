# Stateful native work-item dispatcher · V2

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
no fixed agent model/effort or runtime mode, no agent timeout. Normal T3 turns,
subagents, worktree setup, permissions and native watcher behavior remain native.
Start omits `--wait`; event delivery uses native MCP `t3_thread_send` with `mode: auto` (start an idle/completed thread, steer an active turn, or queue when T3 chooses), never the v0.1.16 CLI `thread send` (which can answer pending agent questions). A native PR watcher does not prevent feedback delivery; the watcher remains responsible for CI/conflicts/merge. If a question appears after the last read and T3 explicitly confirms nothing was sent, fall back to native `queue`; never answer the question or retry an ambiguous send.

| Event | Owner / behavior |
| --- | --- |
| Ready / Blocked with all native blockers completed | Dispatcher verifies eligibility, reserves and claims In Progress; creates a thread or resumes its existing mapping |
| Issue feedback | Dispatcher forwards new trusted human comment links |
| PR general comments / inline feedback / submitted reviews | Dispatcher forwards trusted human links when native T3 uses the human account |
| CI, head changes, conflict, PR merge/close | Native PR watcher (ask agent to watch until merged) |
| Idle work in progress | Dispatcher reminder after six hours, only with no active run, pending request, background task, open PR or active watcher |
| Closed/archived/missing board item | Stop routine routing; retain mapping for audit/reopen |
| Lost start or send acknowledgement | Reconcile; never blindly launch/send twice |

WIP is bounded by both the host-wide `CONFIG.concurrency` (default three across all enabled repositories) and each repository's `maxWip` (default three). Count open board items in configured In Progress/In Review states plus uncertain launch reservations not already counted. It is not T3 provider-level concurrency. Manual WIP counts. Blocked work releases its board WIP slot. Backlog
is never pulled. Dependencies must be closed as completed; Blocked requires at
least one dependency, and the same resolved dependency set is not retried
automatically. No merge, deployment or issue closure by the dispatcher. The agent
continues on the native watcher merge wake and follows repo-specific verification
policy; a separate deployment event source is not yet wired.

## Identity

Configure the restored [GitHub Agent Identity skill](../../skills/github-agent-identity/SKILL.md)
and local GHA profile `soren` before enabling unattended dispatch. GHA setup
only manages credentials, never instruction files. Each newly launched native
thread receives its identity declaration as the first line of the brief, from
`CONFIG.agentName` and `CONFIG.agentProfile`. The brief requires GHA for commits,
pushes, PRs, issue and review comments, and other
repository writes. No fallback to human repository-write credentials or native
host write tools that bypass GHA. This is routing guidance, not a security sandbox.
Dispatcher uses the existing authenticated `gh` for personal Project and
dependency operations; it does not inject that credential into the thread.
Agent board transitions use native `gh project` or `gh api` with existing
authorized user authentication, only for Projects v2 operations. Verify each
transition by reading back the actual status. Never use native `gh` for agent
repository writes, including mixed API mutations; report missing Project access
and the actual state rather than falling back. Board edits are attributed to the
user; repository comments and PRs remain attributed to Soren.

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

Store prefix: `work-item-dispatch/v2/<owner>/<repo>/<issue>`.
Values contain board/item ID, deterministic dispatch title, native thread ID,
issue comment cursor, seen PR remark IDs, launch/reminder times, last attempted
blocker fingerprint, and pending delivery metadata when applicable.
No mirrored Kanban state, conversation history or CI result storage.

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
messages. An invisible queued or steered delivery is ambiguous and is not resent. Accept native `started`, `steered` and `queued` acknowledgements before advancing the event cursor; a steer accepted but not yet read is still a successful native delivery.
Replay rereads the authoritative mapping and board item before routing.
These operations are not an atomic transaction with GitHub/T3; they fail
closed, preferring manual reconciliation to duplicate execution.

For recovery inspect `t3 workflow store list work-item-dispatch/v2/`,
`t3 thread list --project /path/to/repo --json` and
`t3 thread show THREAD_ID --messages 50 --json`. If the owner verifies no
thread was created, or no delivery occurred, repair the exact entry and actual
board status manually. Do not delete a mapping while a conversation may still
own the work. A settled, archived, snoozed or pending-input conversation is
not automatically woken; explicitly reopen/answer it first. Keep the native
watcher enabled for the PR; it can stop on merge/close, user stop, exhaustion
or read failure. Re-enable manually when required.

## Backlog Properties sync

This is the bridge for issue authors such as ChatGPT whose connector can create
issues but cannot write every native GitHub property. No coding agent or LLM
is needed for the import. Each tick syncs open, non-archived issues from the
registered Project in Backlog, Ready or Blocked even when capacity is zero.

### Exact issue-body contract

```markdown
## Objective

Describe the outcome.

## Scope

Describe boundaries and exclusions.

## Expected

Describe implementation results.

## Acceptance criteria

- [ ] Verifiable requirement.

### Backlog Properties

- Type: Task
- Priority: P1
- Blocked by: #224, #227
- Blocking: #229
- Parent issue: #220
- Sub-issues: #231, #232
```

All fields are optional; omit empty fields/section. Append exactly one final
`### Backlog Properties` block containing only flat key-value bullets, with no
subheadings or prose. Use exact field keys and same-repository `#123` references
to real issues; no PR numbers, URLs, internal database IDs or cross-repo writes
in V2. The examples are illustrative, not actual dependencies to apply.

| Property | Native GitHub mapping |
| --- | --- |
| Type | Enabled repository Issue Type; dynamically discovered |
| Priority | Named Project single-select field and existing option; dynamically discovered |
| Blocked by | Current issue depends on referenced issues |
| Blocking | Referenced issues depend on current issue |
| Parent issue | Current issue is a sub-issue of one referenced issue |
| Sub-issues | Referenced issues become children of current issue |

See [GitHub issue GraphQL API](https://docs.github.com/en/graphql/reference/issues)
and [Projects API](https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/using-the-api-to-manage-projects).

### Sync and recovery rules

- The registered board must already contain the issue (use GitHub Project
  auto-add or add it manually). Status is not imported. The importer never
  approves work or dispatches a Backlog item.
- Only host-trusted property authors (author and last editor, when edited) can supply metadata. Default: authenticated native gh human. Set `T3_DISPATCH_PROPERTY_AUTHORS` to a comma-separated list of trusted GitHub logins if needed. Repository configuration cannot expand this allowlist.
- Native relationships are additive, including completed dependencies. Existing
  conflicting scalar values or parent assignments are not overwritten. Do not
  create missing types, Priority fields or options automatically. Priority
  currently targets a Project single-select, not an organization Issue Field.
- Validate exact syntax and reference existence; check dependency and parent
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
  this contract. Existing legacy prose sections are not migrated automatically.

## Setup and operation

- Add the primary checkout to T3. Each tick calls the native paginated `t3_project_list` MCP tool, skips archived/deleted projects, and reads only `t3-workflow.json` at each registered root. No extra registry, folder scans, or direct database access.
- Opt in with this root file (see [JSON Schema](t3-workflow.schema.json)):

  ```json
  {
    "version": 1,
    "enabled": true,
    "maxWip": 3
  }
  ```

  Optional overrides: `provider` (only `github`), `board.id` (required if multiple linked boards match), `board.statuses` (backlog, ready, inProgress, inReview, blocked), `board.priorityField`, `events.issueFeedback`, `events.prFeedback`, and `events.idleReminderHours` (0 disables reminders). Unknown fields, duplicate status names, invalid values and symlink configs are rejected. All five mapped status options must exist. Changes take effect on the next tick from the primary checkout. Removing/disabling the file stops routing and new claims for that repository, but never deletes its thread mapping or stops its native watcher. Only use trusted checkouts.
- The host owns global WIP, scheduling, credentials and trusted authors; set `T3_DISPATCH_AGENT_PROFILE` and `T3_DISPATCH_AGENT_NAME` if overriding Soren. Configured repositories with board/discovery errors are reported independently; when their WIP is unknown, new global claims fail closed, while valid repositories can still sync and reconcile existing events. No round-robin scheduling or extra registry.
- Before installing this change, merge and sync each intended repository config to its local T3 checkout; ensure the MCP transport can list projects. Preserve the V2 store namespace and existing native threads.
- Install the updated `agentic-sdlc` and `github-agent-identity` skills, install
  GHA and verify the local `soren` profile and repository permissions first.
  See the [GHA quickstart](../../skills/github-agent-identity/README.md) for setup
  and Actions write access to rerun failed CI. Verify native `gh` has authorized
  Project write access and read-back on a disposable item. Remove any old
  generated identity line from instruction files; the dispatcher now supplies
  it per new thread.
  The local T3 server must be reachable via its own `t3` CLI on PATH.
- **Rollout:** disable the V1 scheduler, drain all old worker and dispatcher
  runs, and reconcile any active V1 reservations or existing PRs/threads before
  replacing `~/.t3/workflows/implement-work-item.ts`. V2 registers only
  `work-item-dispatcher` (version 2); do not replace the V1 file while its runs
  still need its definitions. Legacy active workers prevent new dispatch,
  unresolved legacy reservations block the affected item, and the old blocker
  guard is respected. V1 thread mappings are not silently inferred. For
  existing work in progress, finish the old native conversation or reconcile
  its ownership manually before making it Ready.
- Configure a local, explicitly authorized MCP client for event delivery. Set `T3_DISPATCH_MCP_ENDPOINT` (the running server's `/mcp` URL) and `T3_DISPATCH_MCP_AUTHORIZATION` (its Bearer authorization header) in the T3 server process environment, not in the workflow file, GitHub, or the workflow store. Use credentials authorized to send to these threads. The dispatcher passes them only to the native `t3 acp-mcp-call` helper. No automatic credential issuance or fallback to `t3 thread send`. Both values are now required for project discovery as well as delivery. Without them the tick reports `project-discovery-transport-required` and makes no new claims or sends; configure the transport and retry the next tick. Verify this on your host before enabling unattended dispatch.
- Start with `CONFIG.autoDispatch: false` in the deployed copy; manual scan:
  `t3 workflow start work-item-dispatcher --input '{}'`. Verify a disposable
  Ready issue, native launch and project defaults, GHA author on a real comment,
  native GH board transition and read-back,
  auto delivery (idle, active, native PR watcher), human PR feedback, Soren comment filtering, watcher conflict
  wake, blocker resume and persistent state after restart. Then enable the
  interval. The checked-in default retains the existing automatic schedule. Validate project discovery and both WIP limits before enabling.
- The agent reports actual evidence, PR, blockers, board status and next action
  in the same conversation and on GitHub through GHA; the dispatcher journal
  reports coordination results without posting fallback comments as the owner.

## Tests

```bash
node --experimental-strip-types --check t3-workflow/implement-work-item/implement-work-item.ts
node --test t3-workflow/implement-work-item/tests/workflow.test.mjs
```

Mocked tests cover metadata import and native dependency checks, persistent
launch/resume, capacity, old worker protection, missing acknowledgement,
replayed delivery, human/bot comment routing including linked PR reviews,
pending input and idle reminder guards, paginated legacy history, and a pending-question race during native MCP auto delivery with explicit queue fallback, accepted steer/queue/start acknowledgements and same-thread feedback during native PR watch. Live T3 v0.1.16, GHA installation,
native watcher identity and deployment-event integration are separate checks.
