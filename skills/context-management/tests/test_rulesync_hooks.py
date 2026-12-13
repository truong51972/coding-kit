"""Canonical registration parity and optional actual Rulesync v47 generation."""
from __future__ import annotations

import json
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


@pytest.mark.parametrize("target,template", [
    ("codexcli", "codex-reflect-hooks.json"),
    ("claudecode", "claude-reflect-hooks.json"),
])
def test_canonical_matches_original_native_contract(target, template):
    config = read(PROFILE / "hooks.jsonc")
    expected = flatten(read(ROOT / "hooks/claude-codex-hooks.json"))
    expected.update(flatten(read(ROOT / "hooks" / template)))
    actual = {EVENTS[event]: handlers for event, handlers in config[target]["hooks"].items()}
    assert actual == expected
    # An unselected host must not inherit hooks with another host's contract.
    assert config["hooks"] == {}
    assert set(config) == {"version", "hooks", "codexcli", "claudecode", "opencode", "antigravity-cli"}
    for handlers in actual.values():
        for handler in handlers:
            assert handler["command"].startswith('python3 "${AGENTS_HOME:-$HOME/.agents}/')
            assert handler["timeout"] == 3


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
