"""Regression tests for host-specific, bounded REFLECT hook signaling."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

PROVIDER = Path(__file__).resolve().parents[1] / "scripts/context_provider.py"
START = "<!-- context-management:start -->"
END = "<!-- context-management:end -->"


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "AGENTS.md").write_text(
        f"# Project\n{START}\n## Context Management\n### Startup\n### Context Index\n### Project Working Conventions\n{END}\n", encoding="utf-8")
    return root


def _event(root: Path, home: Path, host: str, event: str, **extra: object):
    env = os.environ.copy()
    env["XDG_STATE_HOME"] = str(home)
    payload = {"session_id": "s1", "cwd": str(root), "hook_event_name": event, **extra}
    result = subprocess.run(
        [sys.executable, str(PROVIDER), "--host", f"{host}-reflect"],
        cwd=root, env=env, input=json.dumps(payload), text=True,
        capture_output=True, check=False)
    assert result.returncode == 0, result.stderr
    if not result.stdout:
        return None
    if event == "PreCompact" and host == "claude":
        return result.stdout
    return json.loads(result.stdout)


def test_stop_is_once_per_substantive_write_turn(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    assert _event(root, home, "claude", "Stop") is None
    assert _event(root, home, "claude", "PostToolUse", tool_name="Edit",
                  tool_input={"file_path": "src/service.py"}) is None
    first = _event(root, home, "claude", "Stop")
    assert first["decision"] == "block"
    assert first["reason"] == (
        "Blocked by Context Management for REFLECT. "
        "Follow the skill's references/reflect.md once, then finalize."
    )
    assert _event(root, home, "claude", "Stop") is None
    assert _event(root, home, "claude", "Stop", stop_hook_active=True) is None
    # New user turn gets its own single bounded opportunity.
    reminder = _event(root, home, "claude", "UserPromptSubmit")
    assert reminder["hookSpecificOutput"]["hookEventName"] == "UserPromptSubmit"
    assert "read-only" in reminder["hookSpecificOutput"]["additionalContext"]
    assert _event(root, home, "claude", "PostToolUse", tool_name="Write",
                  tool_input={"file_path": "src/new.py"}) is None
    assert _event(root, home, "claude", "Stop")["decision"] == "block"


def test_reflect_memory_write_does_not_retrigger(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    _event(root, home, "codex", "PostToolUse", turn_id="turn-1",
           tool_name="Edit", tool_input={"file_path": "src/main.py"})
    assert _event(root, home, "codex", "Stop", turn_id="turn-1")["decision"] == "block"
    assert _event(root, home, "codex", "PostToolUse", turn_id="turn-1",
                  tool_name="Write", tool_input={"file_path": ".agents/contexts/project-baseline.md"}) is None
    assert _event(root, home, "codex", "Stop", turn_id="turn-1") is None
    # A different Codex turn has a distinct identity.
    _event(root, home, "codex", "PostToolUse", turn_id="turn-2",
           tool_name="Edit", tool_input={"file_path": "src/next.py"})
    assert _event(root, home, "codex", "Stop", turn_id="turn-2")["decision"] == "block"


def test_read_only_tools_and_plan_mode_do_not_trigger(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    _event(root, home, "codex", "PostToolUse", tool_name="Read",
           tool_input={"file_path": "src/main.py"})
    _event(root, home, "codex", "PostToolUse", tool_name="Edit",
           permission_mode="plan", tool_input={"file_path": "src/main.py"})
    assert _event(root, home, "codex", "Stop") is None


def test_precompact_is_nonblocking_and_does_not_claim_sync(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    _event(root, home, "claude", "PostToolUse", tool_name="Edit",
           tool_input={"file_path": "src/main.py"})
    output = _event(root, home, "claude", "PreCompact", trigger="auto")
    assert "unprocessed" in output and "Do not claim" in output
    # Still pending: precompact never consumes the Stop opportunity.
    assert _event(root, home, "claude", "Stop")["decision"] == "block"
    assert _event(root, home, "codex", "PreCompact", trigger="auto") is None


def test_invalid_marker_and_missing_session_are_silent(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    (root / "AGENTS.md").write_text(f"{START}\n{END}\n{START}\n{END}\n")
    assert _event(root, home, "claude", "Stop") is None
    (root / "AGENTS.md").write_text(f"# Repo\n{START}\n## Context Management\n### Startup\n### Context Index\n### Project Working Conventions\n{END}\n")
    env = os.environ.copy()
    env["XDG_STATE_HOME"] = str(home)
    result = subprocess.run(
        [sys.executable, str(PROVIDER), "--host", "claude-reflect"],
        cwd=root, env=env, input=json.dumps({"hook_event_name": "Stop", "cwd": str(root)}),
        text=True, capture_output=True, check=False)
    assert result.returncode == 0 and not result.stdout


def test_no_tool_payload_or_raw_transcript_saved(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    _event(root, home, "claude", "PostToolUse", tool_name="Edit",
           tool_input={"file_path": "src/main.py", "secret": "private API token"})
    files = list(home.rglob("*.json"))
    assert len(files) == 1
    text = files[0].read_text()
    assert "private API token" not in text
    assert "src/main.py" not in text
    assert json.loads(text)["pending"] is True


def test_codex_synthetic_continuation_does_not_rearm_guard(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    _event(root, home, "codex", "UserPromptSubmit", turn_id="turn-1",
           prompt="Implement worker changes")
    _event(root, home, "codex", "PostToolUse", turn_id="turn-1",
           tool_name="Edit", tool_input={"file_path": "src/worker.py"})
    blocked = _event(root, home, "codex", "Stop", turn_id="turn-1")
    assert blocked["decision"] == "block"
    # Codex can surface the Stop reason as a synthetic prompt. It may carry
    # another turn ID; it must not be treated as a new user request.
    assert _event(root, home, "codex", "UserPromptSubmit", turn_id="turn-2",
                  prompt=f"Hook continuation: {blocked['reason']}") is None
    _event(root, home, "codex", "PostToolUse", turn_id="turn-2",
           tool_name="Edit",
           tool_input={"file_path": ".agents/contexts/project-baseline.md"})
    # An eligible non-memory write must not re-arm the same continuation either.
    _event(root, home, "codex", "PostToolUse", turn_id="turn-2",
           tool_name="Edit", tool_input={"file_path": "src/worker.py"})
    assert _event(root, home, "codex", "Stop", turn_id="turn-2") is None
    _event(root, home, "codex", "UserPromptSubmit", turn_id="turn-3",
           prompt="Please implement another feature")
    _event(root, home, "codex", "PostToolUse", turn_id="turn-3",
           tool_name="Edit", tool_input={"file_path": "src/new.py"})
    assert _event(root, home, "codex", "Stop", turn_id="turn-3")["decision"] == "block"


def test_claude_shell_requires_observed_changed_files(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    _event(root, home, "claude", "PostToolUse", tool_name="Bash",
           tool_input={"command": "python update.py"}, tool_response={"stdout": "done"})
    assert _event(root, home, "claude", "Stop") is None
    _event(root, home, "claude", "PostToolUse", tool_name="Bash",
           tool_input={"command": "python update.py"},
           tool_response={"bashEditDiff": {"changedFiles": [
               ".agents/contexts/project-baseline.md"]}})
    assert _event(root, home, "claude", "Stop") is None
    _event(root, home, "claude", "PostToolUse", tool_name="Bash",
           tool_input={"command": "python update.py"},
           tool_response={"bashEditDiff": {"changedFiles": ["src/main.py"]}})
    assert _event(root, home, "claude", "Stop")["decision"] == "block"


def test_memory_write_does_not_discard_pending_source_changes(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    _event(root, home, "claude", "PostToolUse", tool_name="Edit",
           tool_input={"file_path": "src/main.py"})
    # A normal context update might be incomplete or precede more source edits.
    _event(root, home, "claude", "PostToolUse", tool_name="Write",
           tool_input={"file_path": ".agents/contexts/project-baseline.md"})
    _event(root, home, "claude", "PostToolUse", tool_name="Edit",
           tool_input={"file_path": "src/other.py"})
    assert _event(root, home, "claude", "Stop")["decision"] == "block"
    assert _event(root, home, "claude", "Stop") is None
    assert _event(root, home, "claude", "Stop", stop_hook_active=True) is None

    # A later turn that touches only memory does not re-arm the Stop hook.
    _event(root, home, "claude", "UserPromptSubmit", prompt="Reword a context entry")
    _event(root, home, "claude", "PostToolUse", tool_name="Write",
           tool_input={"file_path": ".agents/contexts/project-baseline.md"})
    assert _event(root, home, "claude", "Stop") is None


def test_claude_shell_memory_write_does_not_discard_pending(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    _event(root, home, "claude", "PostToolUse", tool_name="Edit",
           tool_input={"file_path": "src/core.py"})
    _event(root, home, "claude", "PostToolUse", tool_name="Bash",
           tool_input={"command": "python memory-sync.py"},
           tool_response={"bashEditDiff": {"changedFiles": [
               ".agents/contexts/project-baseline.md"]}})
    assert _event(root, home, "claude", "Stop")["decision"] == "block"


def test_codex_apply_patch_command_memory_only_and_mixed_targets(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    # Codex exposes apply_patch through tool_input.command, not .patch.
    memory_patch = (
        "*** Begin Patch\n"
        "*** Update File: .agents/contexts/project-baseline.md\n"
        "@@\n-old\n+new\n"
        "*** End Patch\n"
    )
    _event(root, home, "codex", "PostToolUse", tool_name="apply_patch",
           tool_input={"command": memory_patch})
    assert _event(root, home, "codex", "Stop") is None

    mixed_patch = (
        "*** Begin Patch\n"
        "*** Update File: .agents/contexts/project-baseline.md\n"
        "*** Update File: src/main.py\n"
        "*** End Patch\n"
    )
    _event(root, home, "codex", "PostToolUse", tool_name="apply_patch",
           tool_input={"command": mixed_patch})
    assert _event(root, home, "codex", "Stop")["decision"] == "block"


def test_codex_apply_patch_move_and_ambiguous_paths_are_not_suppressed(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    _event(root, home, "codex", "PostToolUse", tool_name="apply_patch",
           tool_input={"command": (
               "*** Begin Patch\n"
               "*** Update File: .agents/contexts/old.md\n"
               "*** Move to: src/new.md\n"
               "*** End Patch\n"
           )})
    assert _event(root, home, "codex", "Stop")["decision"] == "block"

    _event(root, home, "codex", "UserPromptSubmit", prompt="Modify another file")
    _event(root, home, "codex", "PostToolUse", tool_name="apply_patch",
           tool_input={"command": "*** Begin Patch\n(no target headers)\n*** End Patch"})
    assert _event(root, home, "codex", "Stop")["decision"] == "block"


def test_activity_only_and_failure_trigger_one_review(tmp_path: Path) -> None:
    root, home = _repo(tmp_path), tmp_path / "state"
    _event(root, home, "codex", "UserPromptSubmit", turn_id="a", prompt="Investigate")
    _event(root, home, "codex", "PostToolUse", turn_id="a", tool_name="Bash")
    assert _event(root, home, "codex", "Stop", turn_id="a") is None
    _event(root, home, "codex", "PostToolUse", turn_id="a", tool_name="mcp__repo__read")
    assert _event(root, home, "codex", "Stop", turn_id="a")["decision"] == "block"
    assert _event(root, home, "codex", "Stop", turn_id="a") is None
    _event(root, home, "claude", "PostToolUseFailure", tool_name="Bash")
    assert _event(root, home, "claude", "Stop")["decision"] == "block"
    assert _event(root, home, "claude", "Stop") is None
