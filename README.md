# Coding Kit

Reusable **Agent Skills** for reliable AI-assisted software delivery, repository knowledge management, tabular machine learning, and LLM prompt engineering.

Coding agents can implement changes quickly, but a new session may lose important project decisions, an assumption may become an apparent fact, and a passing check may be mistaken for verified delivery. Coding Kit addresses these problems with reusable engineering practices and explicit boundaries for context, verification, and authorization.

## Why Coding Kit

The goal is not to make agents more autonomous at any cost. It is to make AI-assisted engineering easier to continue, review, and trust while keeping the repository's own policies authoritative.

## Available skills

| Skill | Problem it addresses | Approach |
| --- | --- | --- |
| [`agentic-sdlc`](skills/agentic-sdlc/SKILL.md) | Implementation, review, and delivery can drift apart. | Connect tracked work to a change request, distinguish execution from authorization, and verify delivery through project-defined gates. |
| [`context-management`](skills/context-management/SKILL.md) | Project knowledge decays across sessions, or unverified assumptions become accepted facts. | Load context on demand, reflect on meaningful changes, and keep verified lessons separate from unresolved assumptions. |
| [`github-agent-identity`](skills/github-agent-identity/SKILL.md) | Agent repository writes can be misattributed or fall back to human credentials. | Use explicitly declared, opt-in GitHub App identity profiles with repository-scoped authentication through GHA. |
| [`mechanical-enforcement`](skills/mechanical-enforcement/SKILL.md) | Recurring mistakes survive prose rules and waste review effort. | Enforce durable invariants at the owning boundary and use lightweight, cost-aware CI checks for deterministic rules. |
| [`system-prompt-builder`](skills/system-prompt-builder/SKILL.md) | Prompts mix stable instructions, runtime inputs, schemas, and enforcement. | Separate responsibilities and select task-specific patterns for extraction, RAG, tool agents, routers, evaluators, and coding agents. |
| [`tabular-ml`](skills/tabular-ml/SKILL.md) | Data leakage and repeated tuning can inflate validation scores and hide costly decisions. | Audit feature availability, compare models on shared splits, evaluate decision thresholds, and verify prediction exports. |

Install the [eight Agentic SDLC skills together](skills/agentic-sdlc/README.md). Other skills can be installed independently with the [`skills` CLI](https://github.com/vercel-labs/skills). Skills are not tied to Codex: choose a supported agent (for example, Codex, Claude Code, or OpenCode). Task-specific references are loaded on demand; optional host integrations require separate setup.

**Design boundaries:** Skills guide engineering decisions; they do not grant permissions, replace repository policy, or guarantee correct agent behavior. Use deterministic enforcement where possible and retain explicit authorization for side effects. Optional hooks provide bounded guidance rather than automatically persisting knowledge or claiming delivery success.

## Quick start

**Prerequisite:** Node.js 22.20+ with `npm`/`npx`. No custom Coding Kit installer, Python virtual environment, or repository clone is required just to install skills.

From a project directory, run:

```sh
npx skills add truong51972/coding-kit
```

This opens the CLI's interactive selection for skills and target agents. **Project-local installation is the default.** To make a skill available across projects, add `-g`:

```sh
npx skills add truong51972/coding-kit -g -a codex
```

Install specific skills without prompts:

```sh
npx skills add truong51972/coding-kit \
  --skill context-management \
  -g -a codex -y
```

Or install all available skills for a chosen agent:

```sh
npx skills add truong51972/coding-kit --skill '*' -a codex -g -y
```

`--all` is different: it selects **all skills and all supported agents** without prompts. Use it only when that is your intention.

## Discover, manage, and update

```sh
# Inspect this repository's skills without installing them
npx skills add truong51972/coding-kit --list

# Show installed skills (or only global installs)
npx skills list
npx skills ls -g

# Check for updates, then update installed skills
npx skills check
npx skills update -g
```

Use `npx skills update` for the interactive project/global update flow, or `npx skills update -p` for project-only updates. See the [CLI reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) for all supported agents, scopes, and flags.

## Optional integrations

**GitHub Agent Identity (GHA)** is opt-in. Install the `github-agent-identity` skill, then follow its [setup guide](skills/github-agent-identity/README.md) to install the user-local CLI and configure a verified GitHub App profile (for example, `soren`). Declare the identity in the initial thread/task prompt, not in shared instruction files (the legacy [`t3-workflow/work-item-dispatcher`](t3-workflow/work-item-dispatcher/README.md) integration is deprecated and no longer used). Use `gha soren git` and `gha soren gh` for agent repository writes; use native `gh` with existing authorized user authentication only for Projects v2 operations. Never fall back to human credentials for repository writes. Native host integrations may bypass GHA; verify their identity separately before enabling automatic comment routing.

**Context Management** is a repo-level knowledge workflow, not an automatically populated memory database. Its REFLECT procedure proactively evaluates meaningful knowledge deltas (including consequential unverified assumptions) and chooses NO_CHANGE, SYNC or verified experience capture. REFLECT is an agent procedure, not an execution checkpoint. Optional, bounded Stop hooks are available for Codex/Claude, and OpenCode plugins add inline reflection reminders after supported write tools. Its activation uses a managed marker/Context Index in the target repository's `AGENTS.md`, with lazy-loaded current-state shards in `.agents/contexts/`. Follow [`init.md`](skills/context-management/references/init.md) for first-time setup. Optional host hooks re-surface routing after startup, subagent creation, or compaction; see the [hook setup guide](skills/context-management/references/hooks.md).

**Verified Experiences** are now managed by `context-management`, **not installed as a separate skill**. Historical lessons remain in the target repository's `.agents/experiences/` or optional personal `$AGENTS_HOME/experiences/` notebook. The standard-library `experience_ops.py` supports metadata-first lookup, capture, lint, and retirement:

```sh
python3 ~/.agents/skills/context-management/scripts/experience_ops.py list --query pytest
python3 ~/.agents/skills/context-management/scripts/experience_ops.py lint
```

The optional Claude Code post-tool failure guard only *advises* after repeated matching failures; it never blocks commands or automatically captures experiences. Enable it explicitly by adding the optional Bash-filtered handlers to the Claude Rulesync override (see hook setup). For applicability, source authority, and host support, see [experience guidance](skills/context-management/references/experiences.md) and [hook setup](skills/context-management/references/hooks.md).

To register continuity and default Stop-based REFLECT after installing the global skill,
use the standalone [Rulesync](https://github.com/dyoshikawa/rulesync) CLI (v47.0.0+):

```sh
CM="${AGENTS_HOME:-$HOME/.agents}/skills/context-management"
rulesync generate --config "$CM/rulesync/rulesync.jsonc" \
  --input-roots "$CM/rulesync" --targets codexcli --features hooks
```

Choose `claudecode` for Claude or both targets separated by a comma. Review the
[one-time migration and scope guidance](skills/context-management/references/hooks.md#rulesync-registration-recommended-codex-and-claude-code)
before generation in a repository with existing hooks. Keep the native OpenCode
and Antigravity adapters pending behavioral parity. The legacy hook installer
is retained for removal/rollback and those adapters, not for new Codex/Claude registration.

For optional cross-task assumption tracking, initialize a Markdown ledger
explicitly with `assumption_ops.py --repo . init`; provisional assumptions
are **not** automatically promoted to facts.

Installing a skill with `npx skills` installs its files; **it does not necessarily register runtime hooks** in Codex, Claude Code, OpenCode, or other hosts. Hook commands and paths depend on the agent, installation scope, and platform. Resolve the actual installed skill directory before configuring hooks. Do not assume that Claude's `PostToolUse` hook contract is available in Codex or T3 Code.

[`templates/AGENTS.template.md`](templates/AGENTS.template.md) is a standalone set of engineering-agent instructions. Copy it to a project's root as `AGENTS.md` to use it. Its name and location keep agents from discovering it by default in this repository. It is **not** one of the installable skills and is not automatically copied into projects by `npx skills`.

## Repository structure

```text
coding-kit/
├── README.md
├── LICENSE
├── .github/workflows/          # Targeted regression checks
├── templates/                  # AGENTS.md template for other projects
└── skills/
    ├── agentic-sdlc/
    ├── agentic-sdlc-backlog-create/
    ├── agentic-sdlc-work-item-burn/
    ├── agentic-sdlc-bug-create/
    ├── agentic-sdlc-bug-fix/
    ├── agentic-sdlc-code-review/
    ├── agentic-sdlc-product-test/
    ├── agentic-sdlc-release/
    ├── context-management/
    ├── github-agent-identity/
    ├── mechanical-enforcement/
    └── system-prompt-builder/
```

Each `skills/<name>/SKILL.md` defines the skill's entry point. There is **no repository-specific `install.sh`**; use `npx skills add` to install from this source.

## Contributing and local development

CI uses one `verify` job with a shared checkout and Python 3.12 / Node.js 22 setup only when needed. Pull requests and pushes to `main` always evaluate changed paths; only affected check groups run. Root README changes run Context Management and Agentic SDLC. CI configuration or routing-script changes, manual dispatch, and unavailable change ranges run all groups. Superseded PR runs are canceled; main pushes are not canceled by other pushes. GHA still supports Python 3.10+ at runtime, but hosted tests now use 3.12.

```sh
git clone https://github.com/truong51972/coding-kit.git
cd coding-kit

# Preview skills discovered from the local checkout
npx skills add . --list

# Run Context Management and Experiences regression tests (stdlib unittest)
python3 -m unittest discover -s skills/context-management/tests -v

# Run GHA offline regression tests
python3 -m unittest discover -s skills/github-agent-identity/tests -v
```

Local Agentic SDLC validation requires Python 3.9+ and its development-only dependency (use a virtual environment). Hosted CI uses Python 3.12:

```sh
python3 -m pip install -r skills/agentic-sdlc/evals/requirements.txt
python3 skills/agentic-sdlc/evals/lint_skill.py
python3 -m unittest discover -s skills/agentic-sdlc/evals -p 'test_*.py' -v
```

The hosted skill gate runs static lint and the validator's unit tests. Neither executes agent behavior. The link check covers simple inline relative Markdown links (including quoted titles), unique ATX heading anchors outside fenced code, and inbound links from this README to the skill. Reference-style links, duplicate heading suffixes and full GitHub slugging are not supported; this is not a repository-wide Markdown validator.

For prompt authoring, see [`system-prompt-builder`](skills/system-prompt-builder/README.md) and its [linter](skills/system-prompt-builder/scripts/README.md). For skill validation, inspect each `SKILL.md` frontmatter and follow the relevant skill-specific tests. Keep the package's portable install flow in the upstream `skills` CLI rather than adding another installer here.
