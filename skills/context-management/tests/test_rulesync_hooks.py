"""Canonical registration parity and optional actual Rulesync v47 generation."""
from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "rulesync"
EVENTS = {
    "sessionStart": "SessionStart",
    "subagentStart": "SubagentStart",
    "beforeSubmitPrompt": "UserPromptSubmit",
    "postToolUse": "PostToolUse",
    "stop": "Stop",
    "preCompact": "PreCompact",
    "postToolUseFailure": "PostToolUseFailure",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def flatten(native):
    return {
        event: [
            {**handler, **({"matcher": group["matcher"]} if group.get("matcher") else {})}
            for group in groups for handler in group["hooks"]
        ]
        for event, groups in native.get("hooks", {}).items()
    }


@pytest.mark.parametrize("target,reflect_host,events", [
    ("codexcli", "codex-reflect",
     {"sessionStart", "subagentStart", "beforeSubmitPrompt", "postToolUse", "stop"}),
    ("claudecode", "claude-reflect", set(EVENTS)),
])
def test_canonical_contract(target, reflect_host, events):
    config = read(PROFILE / "hooks.jsonc")
    assert config["hooks"] == {}
    assert set(config) == {"version", "hooks", "codexcli", "claudecode", "opencode", "antigravity-cli"}
    actual = config[target]["hooks"]
    assert set(actual) == events
    for event, handlers in actual.items():
        assert len(handlers) == 1
        handler = handlers[0]
        host = "claude-codex" if event in {"sessionStart", "subagentStart"} else reflect_host
        assert f'--host {host};' in handler["command"]
        assert 'scope=project;' in handler["command"]
        assert handler["timeout"] == 3
    assert actual["sessionStart"][0]["matcher"] == "startup|resume|compact|fork"
    if target == "claudecode":
        assert actual["preCompact"][0]["matcher"] == "manual|auto"


def test_profile_is_hooks_only_and_preserves_unowned():
    config = read(PROFILE / "rulesync.jsonc")
    assert config["features"] == ["hooks"]
    assert config["targets"] == ["codexcli", "claudecode", "opencode", "antigravity-cli"]
    assert config["preserveUnownedHooks"] is True
    assert config["delete"] is False


@pytest.mark.skipif(not shutil.which("rulesync"), reason="standalone Rulesync not installed")
@pytest.mark.parametrize("target,relative", [
    ("codexcli", ".codex/hooks.json"),
    ("claudecode", ".claude/settings.json"),
])
def test_real_generation_preserves_unowned_and_is_idempotent(tmp_path, target, relative):
    path = tmp_path / relative
    path.parent.mkdir()
    external = {"type": "command", "command": "echo unrelated", "timeout": 3}
    path.write_text(json.dumps({"hooks": {"Stop": [{"hooks": [external]}]}}))
    command = [
        "rulesync", "generate", "--config", str(PROFILE / "rulesync.jsonc"),
        "--input-roots", str(PROFILE), "--targets", target, "--features", "hooks",
    ]

    def generate(*extra):
        result = subprocess.run(
            [*command, *extra], cwd=tmp_path, text=True, capture_output=True, timeout=60,
        )
        assert result.returncode == 0, result.stdout + result.stderr

    generate("--dry-run")
    assert flatten(read(path)) == {"Stop": [external]}
    generate()
    first = flatten(read(path))
    expected = read(PROFILE / "hooks.jsonc")[target]["hooks"]
    for event, handlers in expected.items():
        commands = [entry["command"] for entry in first[EVENTS[event]]]
        for handler in handlers:
            assert commands.count(handler["command"]) == 1
    assert [entry["command"] for entry in first["Stop"]].count("echo unrelated") == 1
    generate()
    assert flatten(read(path)) == first
    generate("--check")


@pytest.mark.parametrize("target,relative,events", [
    ("opencode", ".opencode/plugins/rulesync-hooks.js",
     {"sessionStart", "beforeSubmitPrompt", "postToolUse", "postToolUseFailure", "stop"}),
    ("antigravity-cli", ".agents/hooks.json",
     {"sessionStart", "preModelInvocation", "postToolUse", "stop"}),
])
def test_new_target_contract(target, relative, events):
    hooks = read(PROFILE / "hooks.jsonc")[target]["hooks"]
    assert set(hooks) == events
    assert all(len(handlers) == 1 for handlers in hooks.values())
    host = "agy" if target == "antigravity-cli" else "opencode"
    assert all(f"--host {host}" in handlers[0]["command"] for handlers in hooks.values())
    assert all("/scripts/context_provider.py" in handlers[0]["command"] for handlers in hooks.values())
    assert (ROOT / "scripts/context_provider.py").is_file()


@pytest.mark.skipif(not shutil.which("rulesync"), reason="standalone Rulesync not installed")
@pytest.mark.parametrize("target,relative", [
    ("opencode", ".opencode/plugins/rulesync-hooks.js"),
    ("antigravity-cli", ".agents/hooks.json"),
])
def test_new_target_generation(tmp_path, target, relative):
    command = [
        "rulesync", "generate", "--config", str(PROFILE / "rulesync.jsonc"),
        "--input-roots", str(PROFILE), "--targets", target, "--features", "hooks",
    ]
    def generate(*extra):
        result = subprocess.run(
            [*command, *extra], cwd=tmp_path, text=True, capture_output=True, timeout=60,
        )
        assert result.returncode == 0, result.stdout + result.stderr
    path = tmp_path / relative
    generate("--dry-run")
    assert not path.exists()
    generate()
    first = path.read_text()
    if target == "antigravity-cli":
        group = json.loads(first)["rulesync"]
        assert set(group) == {"SessionStart", "PreInvocation", "PostToolUse", "Stop"}
        assert "command" in group["SessionStart"][0]
        assert "command" in group["Stop"][0]
        assert "hooks" in group["PostToolUse"][0]
    else:
        assert "--host opencode" in first
        assert "experimental.idle" in first
    generate()
    assert path.read_text() == first
    generate("--check")


def _hook_command(target, event="stop"):
    return read(PROFILE / "hooks.jsonc")[target]["hooks"][event][0]["command"]


def _provider(base, label, code=0):
    path = base / "skills/context-management/scripts/context_provider.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "import sys\n"
        f"print({label!r} + ':' + sys.argv[-1] + ':' + sys.stdin.read())\n"
        f"sys.exit({code})\n",
        encoding="utf-8",
    )
    return path


def _run_command(command, cwd, env):
    return subprocess.run(
        shlex.split(command), cwd=cwd, env=env, input="payload", text=True,
        capture_output=True, timeout=5,
    )


@pytest.mark.skipif(not shutil.which("git") or not shutil.which("sh") or not shutil.which("python3"),
                    reason="POSIX shell, git and python3 required")
@pytest.mark.parametrize("target,host", [
    ("codexcli", "codex-reflect"), ("claudecode", "claude-reflect"),
    ("opencode", "opencode"), ("antigravity-cli", "agy"),
])
def test_command_resolves_current_worktree_then_agent_home_then_global(tmp_path, target, host):
    repo = tmp_path / "main repo"
    worktree = tmp_path / "linked worktree"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
         "commit", "--allow-empty", "-qm", "init"], cwd=repo, check=True,
    )
    subprocess.run(["git", "worktree", "add", "-q", "--detach", str(worktree)],
                   cwd=repo, check=True)
    nested = worktree / ".agents"
    nested.mkdir()
    home = tmp_path / "home space"
    custom = tmp_path / "custom agents"
    env = {**os.environ, "HOME": str(home), "AGENTS_HOME": str(custom)}
    _provider(repo / ".agents", "main")
    local = _provider(nested, "worktree")
    override = _provider(custom, "custom")
    fallback = _provider(home / ".agents", "global")
    command = _hook_command(target)

    def expect(label):
        result = _run_command(command, nested, env)
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == f"{label}:{host}:payload"

    expect("worktree")
    local.unlink()
    expect("custom")
    override.unlink()
    expect("global")
    fallback.unlink()
    missing = _run_command(command, nested, env)
    assert (missing.returncode, missing.stdout, missing.stderr) == (0, "", "")


@pytest.mark.skipif(not shutil.which("git") or not shutil.which("sh") or not shutil.which("python3"),
                    reason="POSIX shell, git and python3 required")
def test_global_scope_never_executes_repository_provider(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    _provider(repo / ".agents", "untrusted")
    home = tmp_path / "home"
    _provider(home / ".agents", "global")
    env = {**os.environ, "HOME": str(home)}
    env.pop("AGENTS_HOME", None)
    command = _hook_command("codexcli").replace("scope=project;", "scope=global;", 1)
    result = _run_command(command, repo, env)
    assert result.returncode == 0
    assert result.stdout.strip() == "global:codex-reflect:payload"


@pytest.mark.skipif(not shutil.which("sh") or not shutil.which("python3"),
                    reason="POSIX shell and python3 required")
def test_opencode_continuation_exit_code_is_preserved(tmp_path):
    home = tmp_path / "home"
    _provider(home / ".agents", "reflect", code=2)
    env = {**os.environ, "HOME": str(home)}
    env.pop("AGENTS_HOME", None)
    command = _hook_command("opencode")
    result = _run_command(command, tmp_path, env)
    assert result.returncode == 2
    assert result.stdout.strip() == "reflect:opencode:payload"


@pytest.mark.skipif(not shutil.which("sh"), reason="POSIX shell required")
def test_missing_python_is_fail_open(tmp_path):
    home = tmp_path / "home"
    _provider(home / ".agents", "not executed")
    env = {**os.environ, "HOME": str(home), "PATH": str(tmp_path / "empty")}
    env.pop("AGENTS_HOME", None)
    # Launch sh with its absolute path; the hook itself has no python3 in PATH.
    args = shlex.split(_hook_command("codexcli"))
    args[0] = shutil.which("sh")
    result = subprocess.run(args, cwd=tmp_path, env=env, text=True, capture_output=True)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")
