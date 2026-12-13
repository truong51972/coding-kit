from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


HOOK_SCRIPT = Path(__file__).resolve().parents[1] / "hooks" / "context_provider.py"
START = "<!-- context-management:start -->"
END = "<!-- context-management:end -->"


def _managed_repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    (path / "AGENTS.md").write_text(
        f"# Repo\n\n{START}\n## Context Management\n### Startup\n### Context Index\n### Project Working Conventions\n{END}\n",
        encoding="utf-8",
    )
    return path


def _run(host: str, payload: dict, cwd: Path) -> dict | None:
    result = subprocess.run(
        [sys.executable, str(HOOK_SCRIPT), "--host", host],
        cwd=cwd,
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout) if result.stdout.strip() else None


def test_claude_codex_is_silent_without_managed_marker(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("# Repo\n", encoding="utf-8")
    output = _run(
        "claude-codex",
        {"hook_event_name": "SessionStart", "source": "startup", "cwd": str(tmp_path)},
        tmp_path,
    )
    assert output is None


def test_claude_codex_bootstraps_from_nested_cwd(tmp_path: Path) -> None:
    repo = _managed_repo(tmp_path / "repo")
    nested = repo / "apps" / "api"
    nested.mkdir(parents=True)
    output = _run(
        "claude-codex",
        {"hook_event_name": "SessionStart", "source": "startup", "cwd": str(nested)},
        nested,
    )
    text = output["hookSpecificOutput"]["additionalContext"]
    assert "Context Management is active" in text
    assert "lazy-load only the shard needed next" in text
    assert ".agents/contexts" not in text


def test_compact_session_gets_continuity_not_full_context(tmp_path: Path) -> None:
    repo = _managed_repo(tmp_path / "repo")
    output = _run(
        "claude-codex",
        {"hook_event_name": "SessionStart", "source": "compact", "cwd": str(repo)},
        repo,
    )
    text = output["hookSpecificOutput"]["additionalContext"]
    assert "after compaction" in text
    assert "do not bulk-load context" in text


def test_subagent_gets_non_inheritance_reminder(tmp_path: Path) -> None:
    repo = _managed_repo(tmp_path / "repo")
    output = _run(
        "claude-codex",
        {"hook_event_name": "SubagentStart", "cwd": str(repo)},
        repo,
    )
    text = output["hookSpecificOutput"]["additionalContext"]
    assert "Do not assume parent-loaded shards were inherited" in text


def test_post_tool_guard_is_managed_only_and_advisory(tmp_path: Path) -> None:
    repo = _managed_repo(tmp_path / "repo")
    payload = {
        "hook_event_name": "PostToolUseFailure", "cwd": str(repo),
        "session_id": "worker-test", "tool_name": "Bash",
        "tool_input": {"command": "uv run pytest"},
        "tool_response": {"stderr": "ModuleNotFoundError: sample"},
    }
    # Three repeated failed commands; state isolated by session and repo.
    assert _run("claude-codex", payload, repo) is None
    assert _run("claude-codex", payload, repo) is None
    output = _run("claude-codex", payload, repo)
    assert "Potential failure loop" in output["hookSpecificOutput"]["additionalContext"]
    assert _run("claude-codex", payload, repo) is None
    (repo / "AGENTS.md").write_text("# no marker\n")
    assert _run("claude-codex", payload, repo) is None


def test_antigravity_injects_only_on_first_invocation(tmp_path: Path) -> None:
    repo = _managed_repo(tmp_path / "repo")
    first = _run(
        "antigravity",
        {"invocationNum": 0, "workspacePaths": [str(repo)]},
        repo,
    )
    later = _run(
        "antigravity",
        {"invocationNum": 4, "workspacePaths": [str(repo)]},
        repo,
    )
    assert "Context Management is active" in first["injectSteps"][0]["ephemeralMessage"]
    assert later == {}


def test_agy_session_and_bounded_reflect(tmp_path, monkeypatch):
    repo = _managed_repo(tmp_path / "repo")
    hook_dir = repo / ".agents"
    hook_dir.mkdir()
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    common = {"cwd": str(repo), "conversationId": "agy-test", "workspacePaths": [str(repo)]}

    def event(name, **extra):
        return _run("agy", {**common, "hookEventName": name, **extra}, hook_dir)

    assert "Context Management is active" in event("SessionStart")["injectSteps"][0]["systemMessage"]["systemMessage"]
    stop = {"fullyIdle": True, "terminationReason": "NO_TOOL_CALL", "continuationActive": False, "executionNum": 0}
    event("PreInvocation", invocationNum=0)
    event("PostToolUse", toolCall={"name": "edit_file", "args": {"Path": ".agents/contexts/a.md"}})
    assert event("Stop", **stop) == {}
    event("PreInvocation", invocationNum=0)
    event("PostToolUse", toolCall={"name": "edit_file", "args": {"Path": "src/app.py"}})
    assert event("Stop", **{**stop, "fullyIdle": False}) == {}
    assert event("Stop", **{**stop, "terminationReason": "USER_CANCELED"}) == {}
    assert event("Stop", **stop)["decision"] == "continue"
    assert event("Stop", **stop) == {}
    assert event("Stop", **{**stop, "continuationActive": True, "executionNum": 1}) == {}
    event("PreInvocation", invocationNum=0)
    event("PostToolUse", toolCall={"name": "edit_file", "args": {"Path": "src/next.py"}})
    assert event("Stop", **stop)["decision"] == "continue"
    assert not (repo / ".agents" / "contexts").exists()


def test_opencode_exit_contract_and_turn_reset(tmp_path, monkeypatch):
    repo = _managed_repo(tmp_path / "repo")
    other = _managed_repo(tmp_path / "other")
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))

    def event(name, root=repo, **extra):
        payload = {"hook_event_name": name, "cwd": str(root), "session_id": "oc-test", **extra}
        return subprocess.run(
            [sys.executable, str(HOOK_SCRIPT), "--host", "opencode"],
            cwd=root, input=json.dumps(payload), text=True, capture_output=True,
        )

    start = event("SessionStart")
    assert start.returncode == 0
    assert "Context Management is active" in json.loads(start.stdout)["hookSpecificOutput"]["additionalContext"]
    assert event("UserPromptSubmit", prompt="review").returncode == 0
    assert event("PostToolUse", tool_name="patch", tool_input={"patchText": "*** Update File: .agents/contexts/a.md"}).returncode == 0
    assert event("Stop", stop_hook_active=False).returncode == 0
    assert event("UserPromptSubmit", prompt="edit").returncode == 0
    assert event("PostToolUse", tool_name="edit", tool_input={"path": "src/app.py"}).returncode == 0
    assert event("Stop", root=other, stop_hook_active=False).returncode == 0
    result = event("Stop", stop_hook_active=False)
    assert result.returncode == 2
    assert "Context Management for REFLECT" in result.stderr
    assert not result.stdout
    assert event("Stop", stop_hook_active=False).returncode == 0
    assert event("Stop", stop_hook_active=True).returncode == 0
    assert event("UserPromptSubmit", prompt="next").returncode == 0
    assert event("PostToolUseFailure", tool_name="shell").returncode == 0
    assert event("Stop", stop_hook_active=False).returncode == 2
