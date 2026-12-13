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
    assert set(config) == {"version", "hooks", "codexcli", "claudecode"}
    for handlers in actual.values():
        for handler in handlers:
            assert handler["command"].startswith('python3 "${AGENTS_HOME:-$HOME/.agents}/')
            assert handler["timeout"] == 3


def test_profile_is_hooks_only_and_preserves_unowned():
    config = read(PROFILE / "rulesync.jsonc")
    assert config["features"] == ["hooks"]
    assert config["targets"] == ["codexcli", "claudecode"]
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
