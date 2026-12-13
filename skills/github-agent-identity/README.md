# GitHub Agent Identity (GHA)

Use a GitHub App as a separate coding-agent identity without replacing your personal Git or GitHub CLI credentials. Example profile: `soren`.

## 1. Create and configure the GitHub App

Open [GitHub Apps](https://github.com/settings/apps) → **New GitHub App** (or edit an existing App). Choose a name and homepage URL, disable the webhook if unused, and restrict installation to your account for a personal agent.

Under **Permissions & events → Repository permissions**, grant the following in the same order as the GitHub UI:

| Permission | Access |
| --- | --- |
| Actions | Read and write |
| Checks | Read-only |
| Commit statuses | Read-only |
| Contents | Read and write |
| Issues | Read and write |
| Metadata | Read-only (mandatory) |
| Pull requests | Read and write |
| Workflows | Read and write |

Actions write access allows the agent to rerun failed CI jobs (and grants other workflow-run management capabilities). Workflows write access is needed only when the agent edits GitHub Actions workflow files. Keep all other repository, organization, account and enterprise permissions at **No access**; no event subscriptions are required by GHA. Save changes and approve any updated permissions on existing installations. A previously cached installation token may not include the newly approved permission: wait for token refresh, or when GHA operations are idle remove only the profile's token cache (`${XDG_CONFIG_HOME:-$HOME/.config}/github-identity/soren/tokens.json`) so GHA obtains a new token. Do not remove the profile or PEM.

## 2. Install the App on repositories

In the App settings, select **Install App** → your account → **Only select repositories** → select the repositories the agent may access → **Install** (or **Save** for an existing installation).

Creating the App alone does not grant repository access. In **General**, note the App ID and generate/download a private key (PEM). Keep the key out of repositories and agent context.

## 3. Install GHA (Linux/WSL)

Requires Python 3.10+, OpenSSL, Git and GitHub CLI.

From the coding-kit repository root:

```sh
python3 skills/github-agent-identity/scripts/gha install
gha version
```

The executable is installed at `~/.local/bin/gha`. Ensure that directory is on PATH. To update GHA, rerun the install command from the updated skill source.

## 4. Configure the profile

On WSL, first copy the downloaded PEM into the Linux filesystem with restricted permissions (replace the source path with your actual download):

```sh
mkdir -p ~/.ssh
chmod 700 ~/.ssh
install -m 600 /path/to/downloaded-key.pem ~/.ssh/soren.pem
gha setup soren
```

Enter the App ID and `~/.ssh/soren.pem`. Setup verifies the App and stores a private managed copy of the key. It never creates or edits `AGENTS.md` or other instruction files. The source PEM must be a regular user-owned file with mode 0600 or 0400. Do not commit keys.

If migrating from Devbox, follow the migration section in [SKILL.md](SKILL.md) to migrate the PEM before removing old Git/GH wrappers.

## 5. Declare the identity when starting a thread

The T3 dispatcher injects the following as the first line of every newly launched work-item thread:

```text
You are Soren the Coder (`soren`). Consult the `github-agent-identity` skill before performing GitHub operations.
```

For manually started agent threads, include the same declaration in the initial prompt (adjust the name and alias for other profiles). Do not put the identity in a shared instruction file. When upgrading, remove only the old generated declaration from affected `AGENTS.md` files; preserve the rest of the file. Existing profiles do not require setup again.

## 6. Verify and use

Run from a target repository:

```sh
gha list
gha soren git var GIT_AUTHOR_IDENT
gha soren gh api repos/OWNER/REPO --jq .full_name
gha soren gh pr list -R OWNER/REPO
gha soren gh run list -R OWNER/REPO --limit 5
```

Replace `OWNER/REPO` with an installed repository. Read checks do not prove write permissions; test a real write in a disposable repository before unattended operation.

Use `gha soren git` for commits and pushes and `gha soren gh` for repository operations (PRs, issues, comments, reviews, relationships and Actions). Use native `gh project` or `gh api` only for authorized Projects v2 operations, including Status, Priority and other project fields. Never fall back to personal credentials for repository writes. Project writes use the authenticated user identity, not Soren. Projects (classic) repository permission does not grant Personal Projects v2 access.

In a human shell, verify the existing native GH authentication has access to the intended project; if needed, the owner can authorize the `project` scope:

```sh
gh auth refresh -s project
gh project view PROJECT_NUMBER --owner OWNER
```

A read check does not prove write permission. Verify an authorized field update and read it back on a disposable project item before unattended operation. Do not automatically refresh authentication or obtain credentials from agent threads.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Private key permission error | Move the PEM to the Linux filesystem, set mode 0600, and verify ownership. |
| Legacy Devbox wrapper error | Run `type -a git gh`; follow the migration guide in [SKILL.md](SKILL.md). |
| Authentication or execution failed | Verify the App installation includes the target repository and updated permissions were approved. Check App ID/key and network if needed. |
| Project Status remains unchanged | Use native user-authenticated `gh` for Projects v2, verify the project/item/field and read back the mutation; report missing access without falling back for repository writes. |
| HTTP 403 when rerunning CI | Grant Actions read and write, approve the installation permission update and refresh the cached token. |

For T3, configure the agent profile (e.g. `soren`) and ensure its server environment can find GHA. See [SKILL.md](SKILL.md) for agent routing rules.
