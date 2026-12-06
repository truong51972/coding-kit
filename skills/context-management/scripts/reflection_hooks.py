#!/usr/bin/env python3
"""Bounded, opt-in REFLECT signals for Claude Code / Codex hook adapters.

Never reads transcript text, calls an LLM, or mutates repository memory.
The host-specific provider is responsible for formatting hook output.
"""
from __future__ import annotations

import hashlib
import contextlib
import time
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

ACTIVITY_THRESHOLD = 2
WRITE_TOOLS = frozenset({"Write", "Edit", "MultiEdit", "NotebookEdit", "apply_patch"})
MEMORY_SEGMENTS = (".agents/contexts/", ".agents/experiences/", ".agents/assumptions/")
REASON = (
    "Run one bounded Context Management REFLECT before finalizing. Inspect only "
    "material current facts, adopted workflows, failed approaches, verified root causes, "
    "validated reusable resolutions and consequential assumptions from this turn. "
    "Deduplicate against relevant owners and verify evidence/applicability; "
    "respect the original request's read-only constraints. Use SYNC, verified "
    "CAPTURE, or TRACK_ASSUMPTION only when justified. NO_CHANGE is valid and "
    "must not create files. Do not repeat reflection after this continuation."
)
PROMPT_REMINDER = (
    "Context Management: after substantive work, run a bounded REFLECT on "
    "material current facts, verified lessons and decision-relevant unresolved "
    "assumptions. NO_CHANGE is normal; do not write memory for read-only tasks "
    "or promote an unsupported assumption."
)
COMPACT = (
    "Context Management: preserve concise pointers to unresolved, consequential "
    "assumptions and unprocessed knowledge candidates, with evidence and scope. "
    "Do not claim REFLECT/SYNC ran merely because this compaction hook fired. "
    "Do not copy entire context shards or tool transcripts into the summary."
)


def _state_path(root: Path, payload: dict[str, Any], host: str) -> Path | None:
    session = payload.get("session_id")
    if not isinstance(session, str) or not session or len(session) > 256:
        return None
    parent = Path(os.environ.get(
        "XDG_STATE_HOME", str(Path.home() / ".local" / "state")
    )) / "coding-kit" / "reflection-guard"
    key = hashlib.sha256(
        (str(root.resolve()) + "\0" + host + "\0" + session).encode()
    ).hexdigest()
    return parent / (key + ".json")


def _read(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {}


def _save(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, name = tempfile.mkstemp(prefix=".reflect-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, separators=(",", ":"))
        os.chmod(name, 0o600)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def _memory_only(tool_input: Any, *, patch_command: bool = False) -> bool:
    """Ignore known memory-only edits; unknown or mixed targets stay eligible."""
    if not isinstance(tool_input, dict):
        return False
    targets = [
        tool_input.get("file_path"), tool_input.get("path"),
        tool_input.get("notebook_path"),
    ]
    patch = tool_input.get("patch") or tool_input.get("patch_text") or tool_input.get("patchText")
    if patch_command and not isinstance(patch, str):
        # Codex PostToolUse uses tool_input.command for apply_patch, not .patch.
        # Never treat arbitrary Bash command text as a patch.
        patch = tool_input.get("command")
    if isinstance(patch, str):
        targets += re.findall(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", patch, re.M)
        targets += re.findall(r"^\*\*\* Move to: (.+)$", patch, re.M)
    paths = [str(x).replace("\\", "/").removeprefix("./") for x in targets if isinstance(x, str)]
    if not paths or any(".." in p.split("/") for p in paths):
        # Missing targets or traversal-like paths must fail open to REFLECT.
        return False
    return all(
        any(("/" + p).find("/" + m) >= 0 for m in MEMORY_SEGMENTS)
        or any(p.startswith(m) for m in MEMORY_SEGMENTS)
        for p in paths
    )


@contextlib.contextmanager
def _locked(path: Path):
    """Bound concurrent state transitions per host/session/worktree."""
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with path.with_suffix(".lock").open("a+b") as lock:
        lock.seek(0, os.SEEK_END)
        if lock.tell() == 0:
            lock.write(b"0")
            lock.flush()
        deadline = time.monotonic() + 0.5
        while True:
            try:
                lock.seek(0)
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise TimeoutError("reflection state busy")
                time.sleep(0.02)
        try:
            yield
        finally:
            lock.seek(0)
            if os.name == "nt":
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def handle(root: Path, payload: dict[str, Any], host: str) -> dict[str, Any] | str | None:
    """Advisory signal only; never persist repository knowledge."""
    path = _state_path(root, payload, host)
    if path is None:
        return None
    try:
        with _locked(path):
            return _handle(path, payload, host)
    except OSError:
        return None


def _handle(path: Path, payload: dict[str, Any], host: str) -> dict[str, Any] | str | None:
    event = payload.get("hook_event_name")
    if event not in {"PostToolUse", "PostToolUseFailure", "Stop", "PreCompact", "UserPromptSubmit"}:
        return None

    current = _read(path)
    turn = payload.get("turn_id")
    turn = turn if isinstance(turn, str) and len(turn) < 256 else None

    if event == "UserPromptSubmit":
        # Codex presents a Stop-hook continuation as a new user-style prompt.
        # It must NOT reset the guard; otherwise reflection writes could trigger
        # a second continuation in the same logical turn.
        prompt = payload.get("prompt")
        if isinstance(prompt, str) and REASON[:55] in prompt:
            if current.get("requested"):
                _save(path, {"pending": False, "requested": True,
                             "turn": turn or current.get("turn")})
            return None
        # A genuinely new prompt opens a new opportunity. No prompt body is
        # persisted: state contains only turn IDs and Boolean flags.
        _save(path, {"pending": False, "requested": False, "turn": turn})
        return {
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": PROMPT_REMINDER,
            }
        }

    if event in ("PostToolUse", "PostToolUseFailure"):
        if payload.get("permission_mode") == "plan":
            return None
        tool = payload.get("tool_name")
        if not isinstance(tool, str) or not tool:
            return None
        if turn is not None and current.get("turn") != turn:
            current = {}
        if current.get("requested"):
            return None
        response = payload.get("tool_response")
        response = response if isinstance(response, dict) else {}
        code = response.get("exit_code", response.get("exitCode"))
        failed = (event == "PostToolUseFailure" or payload.get("is_error") is True
                  or bool(payload.get("tool_error")) or
                  (isinstance(code, int) and not isinstance(code, bool) and code != 0))
        source_changed = False
        if tool in WRITE_TOOLS:
            if _memory_only(payload.get("tool_input"), patch_command=tool == "apply_patch"):
                return None
            source_changed = not failed
        elif tool in ("Bash", "PowerShell") and host == "claude":
            diff = response.get("bashEditDiff")
            paths = diff.get("changedFiles") if isinstance(diff, dict) else None
            touched = [p for p in paths if isinstance(p, str)] if isinstance(paths, list) else []
            if touched and all(_memory_only({"path": p}) for p in touched):
                return None
            source_changed = bool(touched) and not failed

        # Tool activity is an eligibility signal, not proof of semantic value
        # or recovery. Store no command, path, payload or transcript.
        previous = current.get("activity", 0)
        count = min(ACTIVITY_THRESHOLD, (previous if isinstance(previous, int) else 0) + 1)
        failure_seen = bool(current.get("failure_seen")) or failed
        pending = (bool(current.get("pending")) or source_changed
                   or count >= ACTIVITY_THRESHOLD or failed)
        _save(path, {"pending": pending, "requested": False, "turn": turn,
                     "activity": count, "failure_seen": failure_seen})
        return None

    if event == "PreCompact":
        if current.get("pending"):
            if host == "claude":
                return COMPACT
            # Codex PreCompact has no summary-instruction channel; don't pretend
            # 'systemMessage' persists as part of the checkpoint.
        return None

    if payload.get("stop_hook_active") is True:
        # This is the one permitted continuation. No Stop-loop feedback.
        if current.get("pending") or current.get("requested"):
            _save(path, {"pending": False, "requested": True, "turn": turn})
        return None
    if payload.get("permission_mode") == "plan":
        return None
    if not current.get("pending") or current.get("requested"):
        return None
    if turn is not None and current.get("turn") not in (None, turn):
        # Old stale dirty event from a previous turn.
        return None
    # Consume BEFORE asking the host to continue: duplicate Stop is a no-op.
    _save(path, {"pending": False, "requested": True, "turn": turn})
    return {"decision": "block", "reason": REASON}
