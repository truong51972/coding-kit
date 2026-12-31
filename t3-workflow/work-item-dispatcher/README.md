# T3 work-item dispatcher (Deprecated)

> [!WARNING]
> **Deprecated:** `t3-workflow/work-item-dispatcher` is outdated, unmaintained, and no longer used. Orchestrate work directly through the [Agentic SDLC](../../skills/agentic-sdlc/SKILL.md) skill family in your agent harness instead of deploying or registering this workflow. This directory is retained only for historical reference and `t3-workflow.schema.json` URL compatibility.

Dispatch GitHub Project work to native T3 conversations, route human feedback, and recover from explicit quota exhaustion. GitHub owns work status; T3 owns execution. The dispatcher never merges or deploys. Only explicitly delegated Epic completion can close a parent issue.

## Setup and operation

1. Install [T3 Code v0.1.17](https://github.com/pingdotgg/t3code/blob/v0.1.17/skills/t3-workflows/SKILL.md), the [GitHub Agent Identity](../../skills/github-agent-identity/SKILL.md) and [Agentic SDLC](../../skills/agentic-sdlc/SKILL.md) skills, and configure the local [GHA profile](../../skills/github-agent-identity/README.md). Verify native human `gh` Project access and GHA repository access.
2. Stop automatic dispatch and drain active dispatcher runs. Deploy `work-item-dispatcher.ts` to `~/.t3/workflows/`. Preserve the existing registry and JSON state when upgrading this dispatcher. Drain unfinished workflow runs before replacing the native SDK definition. For migration from an older native-store implementation, reconcile unfinished work and reservations manually before starting fresh.
3. Add the primary checkout to T3, create the root configuration below, then register it from the primary checkout.

```bash
t3 workflow start work-item-dispatcher --input "{\"addProject\":\"$PWD\"}" --key "$(date +%s%N)"
```

Use `{"removeProject":"/absolute/path"}` to unregister; existing mappings are retained. Test with `CONFIG.autoDispatch: false` before enabling automatic ticks.

## Configuration

Create `t3-workflow.json` in the repository root. Use the single current configuration schema; remove any old `version` field. Delete the obsolete `t3-workflow.yaml` after migrating. Keep native T3's separate `t3.json`. No npm packages required.

```json
{
  "$schema": "https://raw.githubusercontent.com/truong51972/coding-kit/main/t3-workflow/work-item-dispatcher/t3-workflow.schema.json",
  "enabled": true,
  "maxWip": 3,
  "maxReviewWip": 5,
  "routing": {
    "openCodeFreeCooldownHours": 5,
    "profile": [
      "[opencode]deepseek-v4.1-flash-free:high",
      "[opencode]muse-ember-1.1-free:high",
      "[codex]gpt-6-luna:high"
    ]
  }
}
```

See [JSON Schema](t3-workflow.schema.json) for optional board mapping and event settings. The host controls global WIP (default 3), scheduling, identity and trusted authors. Repo config is reread each tick; disabling it does not delete mappings.

## Flow

```mermaid
flowchart TD
    A[Sync backlog and read board] --> B{Tracked thread?}
    B -->|No, eligible and WIP available| C[Claim and launch native worktree]
    B -->|Yes| D{Thread state}
    D -->|Settled and Ready| E[Resume in new conversation]
    D -->|Explicit quota exhaustion| F[Next routing profile or pause]
    D -->|Trusted feedback| G[Send or defer]
    D -->|Idle In Progress| H[Bounded check-in]
    D -->|Otherwise| I[No action]
```

| Event | Behavior |
| --- | --- |
| Ready or resolved Blocked | Claim In Progress and launch/resume, within WIP limits |
| Issue or PR feedback | Forward trusted human links; defer while guarded; retry without consuming the cursor |
| CI, conflicts, merge/close | Native PR watcher |
| Idle In Progress | Check-in after 10 minutes by default; no periodic In Review reminder |
| Quota exhaustion | Switch to next untried native profile; pause when exhausted |
| Settled | No automatic wake; Ready explicitly requests redispatch |

New launches use deterministic `soren/issue-<number>` branches and native project model defaults. Branch conflicts and ambiguous acknowledgements fail closed. By default WIP counts In Progress, In Review and uncertain launches together. Backlog stays excluded unless Epic dispatch is delegated.

### Epic dispatch

Install the matching agentic-sdlc skill with grouped delivery support first. On the host, set `T3_DISPATCH_EPIC_REPOS` to a comma-separated list of trusted owner/repo names. Restrict board editing to trusted planners. In that repository enable `"epicDispatch": true`. The optional integer settings are `targetStoryPoints` (5), `maxStoryPoints` (8), `maxWip` (3) and `maxReviewWip` (5). Each group occupies one slot per active stage. The review limit stops new launches when full. Set `maxReviewWip` to 0 to share the implementation limit. A lower maximum also caps the default point target.

- Put a top-level parent and all direct leaf children on the same Project. Tag empty parents with the native Epic issue type so they wait for refinement. Use numeric `Estimate` values 1, 2, 3, 5 or 8 by default. Set `storyPointScale` to a list of distinct integers from 1 through 8 for another scale. Refine 13-point or unknown work. Set the optional text field `Delivery group` to the same nonempty value only for tasks that can ship together, including every internal prerequisite. Leave it blank for standalone changes or use different values for a merge or deployment boundary. Track deployment gates with their own completion items.
- Move the parent to Ready after verifying its children. Ready selects the current scope. With parent prerequisites completed, unassigned Backlog or Ready children without linked open PRs can launch. The first successful launch activates the parent. All open children need valid estimates before selection. Changes to membership, titles, bodies, estimates or grouping pause new launches until a planner reviews and reselects Ready. If already Ready, move through Backlog first. Unchanged running groups retain their threads. Resolve changes to claimed members before resuming them.
- The board's single-select option order ranks new work, highest first. Use P0, P1 and so on when option order is unavailable. Children inherit missing priorities from their parent and prerequisites inherit higher priorities within the eligible sibling graph. Equal ranks interleave groups across Epics within the tick.
- Configure distinct field names with `board.priorityField`, `board.estimateField`, `board.deliveryGroupField` and `board.releaseVersionField` if defaults clash with existing fields.
- One reservation under the first member owns the whole group. Partial claims and ambiguous launches retain it for operator reconciliation. Inspect all members, the branch, PR and thread before repair. Ready on any open member requests a retry of the whole intact group. Use native external dependencies for Blocked. All blockers outside the group must complete before automatic resume. Staggered closure keeps the mapping until every member completes and the thread is quiet.
- Only for projects where successful completion of every child satisfies the entire Epic contract, set `T3_DISPATCH_COMPLETE_EPICS` on the host to the allowed repositories. This additionally delegates closing those parents through the configured GHA profile. Use Project closed-item automation for Done. Otherwise the owner closes the Epic after acceptance.

### Release tasks

Use a Project text field named `Release version` for an owner-selected stable target such as `v1.0.1`. Set `T3_DISPATCH_RELEASE_REPOS` on the host to the approved comma-separated repositories. Keep one open top-level task per version. Include the previous revision, approved scope and acceptance criteria. Move it to Ready to start. Only allowlisted repositories interpret this field. Reserve it exclusively for release tasks there. Use stable targets `vX.Y.Z` and positive candidate numbers `vX.Y.Z-rc.N`. The optional `maxReleaseCandidates` pauses automatic dispatch at the configured candidate number until owner review. Zero (default) leaves retry limits to project procedures. An existing agent still needs project-side controls for tag creation.

The dispatcher inspects remote stable and RC tags and opens a release coordination thread using the same reservation and recovery mechanisms. The agent reconciles existing attempts before using the next available RC number. The consuming project must supply authorized build, isolated deployment, test and artifact promotion procedures. This workflow does not create infrastructure or grant permission to publish.

For blocking defects, use native Blocked by links and set the release task to Blocked. With Epic dispatch enabled, put authorized fixes on the same board as direct children, set their estimates, and mark them Ready. The fix must block this release, and its author and latest editor must be on the release-fix allowlist. Keep agent identities outside this allowlist unless explicitly delegated. Have a trusted planner file approved fixes when the reporter is untrusted. After successful closure the existing release thread resumes with fresh tag information. Keep completed blocker links. Use In Review to await explicit approval of the exact candidate and digests. Never change the version of a running task.

With `maxReviewWip: 5`, reviews have separate capacity even for standalone issues. Five pending reviews stop new launches.

### Quota routing

Set `routing.openCodeFreeCooldownHours` to skip all `[opencode]opencode/*-free` profiles (including shorthand) after explicit quota exhaustion. The first observation starts a host-wide window shared by opted-in projects. The default is 0 (disabled). During the window, launch, redispatch and recovery use the next eligible profile. With only free profiles, new work stays Ready. A rejected model alone does not start a cooldown. Expiry restores the configured order for future selections.

Profiles are ordered `[instance]model:reasoning` strings; reasoning is optional. Codex uses `reasoningEffort`, OpenCode uses `variant` and expands unqualified model slugs to `opencode/<model>`. Verify actual model slugs and options on your host. Launch and redispatch use the first eligible profile or the T3 project default when the list is empty. Only tracked, active work can switch profiles on explicit quota exhaustion or model rejection. Ambiguous configuration failures require read-back or operator reconciliation. A persisted chain prevents repeated model attempts and blind retries.

### Settled redispatch

Settle the old conversation and move its issue to Ready. The old thread must be quiescent with no pending input, background tasks or active watcher. The branch and Git common directory must match.

Redispatch uses the ordinary native `t3 thread start` base (`origin/<default-branch>`) and a new `soren/issue-<number>-resume-N` branch. The normal dispatch brief is unchanged; a short suffix identifies the verified previous worktree and asks the agent to inspect it first, integrate unfinished work into its current worktree, and continue. No previous conversation ID or transcript is injected. Dirty worktrees and unpushed commits are not dispatcher blockers; the agent handles the handoff under the existing SDLC instructions. The dispatcher does not migrate, commit, push or modify the previous checkout. A reservation prevents blind retries after uncertain launch acknowledgements. Existing reservations retain their original verification contract. No separate MCP client or credentials are required.

## Thread initialization and identity

The initial brief declares the GHA identity and links the skills; repository policy remains authoritative. Native authenticated human `gh` owns board coordination; GHA owns agent repository writes. Native integrations may use different credentials, so verify their identity separately.

Host trust defaults to native `gh api user`. The optional `T3_DISPATCH_COMMENT_AUTHOR_IDS` allowlist controls human feedback, and `T3_DISPATCH_PROPERTY_AUTHORS` controls release-fix authors and editors. Bots are not routed as trusted human feedback. Disable `events.prFeedback` only if native watcher human-feedback delivery is independently verified.

## Backlog metadata

Set and verify metadata directly using the [GitHub mapping](../../skills/agentic-sdlc/adapters/github.md#backlog-metadata). When upgrading from a version that imported metadata from issue descriptions, verify that the board's intended issue types, priorities and relationships are already recorded in native fields before resuming dispatch.

## Persistent mapping and recovery

State lives under `~/.t3/workflows/work-item-dispatcher/`: `projects.json` and `state/<owner>/<repo>/<issue>.json`. Do not delete mappings while a thread or unresolved reservation may own work.

```bash
t3 workflow start work-item-dispatcher --input '{}' --key "$(date +%s%N)"
t3 thread list --project "$PWD" --json
t3 thread show THREAD_ID --messages 50 --json
```

For a partial claim, pause dispatch for the repository and back up the first member's mapping. Compare `group.members`, their original statuses and the reservation title with current board history, native threads, branches and PRs. If a matching thread exists, preserve the reservation and let recovery adopt the verified thread. If the operator proves no launch occurred and no other work owns the members, restore only statuses changed by this attempt, archive the unclaimed reservation outside the state directory, then re-enable dispatch. Keep ambiguous reservations for investigation. Never clear a pending send without checking the transcript for its event ID.

Inspect the journal and persistent state for configuration, branch conflicts, or uncertain launch/delivery. The final workflow result and `dispatch-plan` use readable multiline text, including available WIP slots, tracked versus fresh eligible items, and blocking reasons. Internal durable step data remains structured. Redispatch guards report blocking reasons; a missing or inaccessible issue is deferred and its mapping retained until closure or deletion is independently verified. Never infer deletion from a 404 alone. Reconcile against GitHub and native T3 before manual repairs. Pending input, archived/settled/snoozed threads and unknown background work block sends; verified native PR monitors do not block explicit feedback. Closed items are cleaned only after verified closure and quiescence.

## Tests

```bash
node --experimental-strip-types --check t3-workflow/work-item-dispatcher/work-item-dispatcher.ts
node --test t3-workflow/work-item-dispatcher/tests/workflow.test.mjs
```

Mocked tests do not replace live host smoke tests for native delivery, identities, quota routing and native fresh-worktree redispatch.
