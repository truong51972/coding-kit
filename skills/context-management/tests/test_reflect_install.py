"""Installer regressions for default reflection and direct script registration."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/hook_ops.py"


def _run(repo: Path, host: str, action: str, *extra: str):
    return subprocess.run(
        [sys.executable, str(SCRIPT), host, action, "--project-root", str(repo), *extra],
        cwd=repo, text=True, capture_output=True, check=False)


def _events(path: Path, keyword: str) -> set[str]:
    config = json.loads(path.read_text(encoding="utf-8"))
    return {
        event
        for event, groups in config.get("hooks", {}).items()
        if any(keyword in handler.get("command", "") for group in groups
               for handler in group.get("hooks", []))
    }


def test_codex_default_install_reinstall_remove(tmp_path: Path) -> None:
    config = tmp_path / ".codex/hooks.json"
    expected = {"PostToolUse", "Stop", "UserPromptSubmit"}
    assert _run(tmp_path, "codex", "install").returncode == 0
    assert _events(config, "--host codex-reflect") == expected
    first = json.loads(config.read_text())
    assert _run(tmp_path, "codex", "install").returncode == 0
    assert json.loads(config.read_text()) == first
    assert "reflection: registered" in _run(tmp_path, "codex", "status").stdout
    # The previously published flag still works, but is no longer required.
    assert _run(tmp_path, "codex", "install", "--with-reflect").returncode == 0
    assert json.loads(config.read_text()) == first
    assert _run(tmp_path, "codex", "remove").returncode == 0
    assert not config.exists() or _events(config, "--host claude-codex") == set()
    assert not config.exists() or _events(config, "--host codex-reflect") == set()


def test_claude_reflect_coexists_with_failure_guard(tmp_path: Path) -> None:
    repo = tmp_path
    config = repo / ".claude/settings.json"
    config.parent.mkdir()
    config.write_text(json.dumps({"permissions": {"allow": ["Read"]}}))
    install = _run(repo, "claude", "install", "--with-failure-guard")
    assert install.returncode == 0, install.stderr
    assert _events(config, "--host claude-reflect") == {
        "PostToolUse", "PostToolUseFailure", "Stop", "PreCompact", "UserPromptSubmit"}
    assert _events(config, "--host claude-codex") == {
        "SessionStart", "SubagentStart", "PostToolUse", "PostToolUseFailure"}
    assert json.loads(config.read_text())["permissions"] == {"allow": ["Read"]}
    assert "reflection: registered" in _run(repo, "claude", "status").stdout
    assert _run(repo, "claude", "remove").returncode == 0
    assert json.loads(config.read_text())["permissions"] == {"allow": ["Read"]}


def test_reject_reflection_on_unsupported_host(tmp_path: Path) -> None:
    assert _run(tmp_path, "antigravity", "install", "--with-reflect").returncode != 0
    assert _run(tmp_path, "opencode", "install", "--with-reflect").returncode != 0


def test_reinstall_replaces_previous_portable_registration(tmp_path: Path) -> None:
    path = tmp_path / ".codex/hooks.json"
    path.parent.mkdir()
    path.write_text(json.dumps({"hooks": {"Stop": [
        {"hooks": [{"type": "command", "command":
                    "python3 .agents/hooks/context_provider.py --host codex-reflect"},
                   {"type": "command", "command": "echo unrelated"}]}
    ]}}))
    assert _run(tmp_path, "codex", "install").returncode == 0
    content = path.read_text()
    assert "python3 .agents/hooks/context_provider.py" not in content
    assert "echo unrelated" in content
    assert not (tmp_path / ".agents/hooks/context_provider.py").exists()
    assert _events(path, "--host codex-reflect") == {"PostToolUse", "Stop", "UserPromptSubmit"}


def test_status_requires_default_reflect_events(tmp_path: Path) -> None:
    path = tmp_path / ".codex/hooks.json"
    assert _run(tmp_path, "codex", "install").returncode == 0
    config = json.loads(path.read_text())
    del config["hooks"]["Stop"]
    path.write_text(json.dumps(config))
    assert _run(tmp_path, "codex", "status").returncode == 1
    assert _run(tmp_path, "codex", "install").returncode == 0
    assert _run(tmp_path, "codex", "status").returncode == 0
