---
name: github-agent-identity
description: Use when a coding agent has a declared GitHub App identity or needs to configure, install, or troubleshoot it. Route repository writes through the configured profile and authorized Projects v2 operations through native gh.
---

# GitHub Agent Identity

Read the identity alias from the explicit thread/task declaration, not from an assumed bot name or repository instruction file. Example: ``You are Soren the Coder (`soren`). Consult the `github-agent-identity` skill before performing GitHub operations.``

## Daily operations

- Use native Git for local read-only operations (status, diff, log). Use `gha PROFILE git` for commits and Git network operations. Use `gha PROFILE gh` for repository-scoped GitHub operations, including PRs, issues, comments, reviews, relationships and Actions.
- Use native `gh project` or `gh api` for authorized Projects v2 operations only (item discovery, status, priority and other project fields). Use the existing user-authenticated CLI; verify the intended project, item, field and actual result. Personal Projects v2 are not repository-scoped. Do not use the user credential for repository mutations, even in a mixed GraphQL request.
- Push explicitly before creating a PR, then use `gha PROFILE gh pr create --head BRANCH --base main --title TITLE --body BODY`. Use the actual target base, not necessarily main.
- Use `-R OWNER/REPO` for GH outside a worktree. Git expects origin to identify one github.com repository. SSH origins are rewritten for the invocation only. Do not change the remote or shell configuration.
- If a profile, executable, permission, or authentication is missing, report the blocker. Never fall back to the user's Git or GH credentials for repository writes, direct GitHub API/MCP or another identity. If native `gh` lacks Project access, report the failed transition and actual state; do not request or expose tokens or switch identities automatically. Do not print tokens or read PEM content into context. Do not attempt setup or installation without user authorization. This is routing guidance, not a sandbox; host integrations (e.g. Orca) may bypass it.

## Install / update

Requires Python 3.10+, OpenSSL, Git and GH on Linux/WSL. The skill ships a standalone executable at `scripts/gha`. Resolve that path relative to this SKILL.md.

```sh
python3 /actual/skill/path/scripts/gha install
gha version
gha list
```

Install copies the executable into ~/.local/bin/gha, without sudo or editing PATH. After `skills update`, run the packaged executable's install again to update the copy; running the installed copy only reinstalls itself. Do not overwrite unrelated executables.

## Setup (explicit user request)

```sh
gha setup soren --app-id 123456 --key /secure/app.pem --name "Soren the Coder"
```

Use the actual App ID and key path. Omit options for interactive prompts; default display name is the App name. Setup verifies the key against GitHub and copies it into private per-profile storage under `$XDG_CONFIG_HOME/github-identity` (default ~/.config/github-identity). Setup never creates or edits agent instruction files. The caller or orchestrator must declare the identity in each new agent thread/task (the legacy T3 dispatcher is deprecated). The App must be installed on each intended repository with appropriate permissions. App authentication cannot perform user-only operations. The local user is the trust boundary.

## Migrating from Devbox

Before upgrading Devbox to a version without Agent Identity, exit activated agent shells, and install GHA. In a normal human shell, use the existing Devbox-managed key path (locally inspect only app_id and key_path in its config.json under $XDG_CONFIG_HOME/devbox-bootstrap/agent-identity). Run `gha setup PROFILE --app-id ID --key PATH` and verify setup succeeded. The new profile has its own verified copy of the PEM. Only then run the old `devbox agent identity remove --yes` to remove its owned Git/GH wrappers, key and cache. Remove legacy activation snippets and restart shells. If already upgraded, use the previous Devbox revision's removal command after migrating; do not blindly delete ~/.local/bin/git or gh. Run `gha PROFILE git var GIT_AUTHOR_IDENT` and `gha PROFILE gh api repos/OWNER/REPO --jq .full_name` to verify. Test real write operations in a disposable repository before relying on the identity. Skill removal does not delete the independently installed executable or credentials. When upgrading from the earlier GHA setup, manually remove only its old generated identity declaration from any affected instruction file; preserve all other instructions. Existing GHA profiles remain valid. See [README.md](README.md) for permission and thread setup.
