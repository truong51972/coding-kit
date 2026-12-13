#!/usr/bin/env python3
"""Small host adapters that re-surface Context Management routing.

The hook deliberately does not read or inject context shards. It only restores
small routing/continuity reminders at host lifecycle boundaries. Semantic
UNDERSTAND/AUDIT/SYNC/MAINTENANCE behavior stays in the skill.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


MANAGED_BLOCK_START = "<!-- context-management:start -->"
MANAGED_BLOCK_END = "<!-- context-management:end -->"

BOOTSTRAP_CONTEXT = (
    "Context Management is active in this repository. Read only the marker-managed "
    "Context Management block in AGENTS.md before non-trivial work. Use its Context "
    "Index to lazy-load only the shard needed next; verify decisions against owning "
    "source, which is authoritative. Hooks only restore routing/continuity; semantic "
    "audit, sync, and maintenance remain context-management skill behavior."
)

COMPACT_CONTEXT = (
    "Context Management continuity after compaction. Re-read the marker-managed "
    "block in AGENTS.md, then reload only the shard directly needed for the active "
    "task; do not bulk-load context. Treat owning source as authoritative and continue "
    "the existing task from the compacted summary. Audit, sync, and maintenance "
    "behavior remains unchanged and is not performed by this hook."
)

SUBAGENT_CONTEXT = (
    "Context Management applies in this subagent. Do not assume parent-loaded shards "
    "were inherited. Read the marker-managed block in AGENTS.md and lazy-load only the "
    "shard needed for this subtask; verify against owning source. Do not run audit or "
    "sync merely because this hook fired."
)


def _contains_managed_block(path: Path) -> bool:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return False
    # A partial/duplicated registration must not activate the skill. The
    # deterministic context validator requires exactly one ordered marker pair;
    # keep the lightweight hook probe consistent with that contract.
    if text.count(MANAGED_BLOCK_START) != 1 or text.count(MANAGED_BLOCK_END) != 1:
        return False
    start = text.index(MANAGED_BLOCK_START) + len(MANAGED_BLOCK_START)
    end = text.index(MANAGED_BLOCK_END)
    if end < start:
        return False
    # Keep the activation probe compatible with context_ops.managed_block.
    block = text[start:end]
    headings = (
        ("##", "Context Management"),
        ("###", "Startup"),
        ("###", "Context Index"),
        ("###", "Project Working Conventions"),
    )
    return all(
        re.search(rf"^{re.escape(level)}\s+{re.escape(title)}\s*$", block, re.MULTILINE)
        for level, title in headings
    )


def _managed_root(starts: list[str]) -> Path | None:
    seen: set[Path] = set()
    for raw in starts:
        if not raw:
            continue
        try:
            current = Path(raw).expanduser().resolve()
        except OSError:
            continue
        if current.is_file():
            current = current.parent
        for candidate in (current, *current.parents):
            if candidate in seen:
                continue
            seen.add(candidate)
            if _contains_managed_block(candidate / "AGENTS.md"):
                return candidate
    return None


def _starts_for(payload: dict[str, Any]) -> list[str]:
    starts: list[str] = []
    cwd = payload.get("cwd")
    if isinstance(cwd, str):
        starts.append(cwd)
    workspace_paths = payload.get("workspacePaths")
    if isinstance(workspace_paths, list):
        starts.extend(item for item in workspace_paths if isinstance(item, str))
    return starts


def _claude_codex(payload: dict[str, Any]) -> dict[str, Any] | None:
    managed = _managed_root(_starts_for(payload))
    if managed is None:
        return None

    event = payload.get("hook_event_name")
    if event in ("PostToolUse", "PostToolUseFailure"):
        # Only supported post-tool hosts should register this event. Never
        # inspect/modify full experience contents or write repository data.
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
        from failure_guard import handle_hook

        observation = dict(payload)
        observation["cwd"] = str(managed)
        return handle_hook(observation)
    if event == "SessionStart":
        context = COMPACT_CONTEXT if payload.get("source") == "compact" else BOOTSTRAP_CONTEXT
    elif event == "SubagentStart":
        context = SUBAGENT_CONTEXT
    else:
        return None

    return {
        "hookSpecificOutput": {
            "hookEventName": event,
            "additionalContext": context,
        }
    }


def _reflect(payload: dict[str, Any], host: str) -> dict[str, Any] | str | None:
    """Opt-in event bridge. Semantic memory writes remain agent-owned."""
    root = _managed_root(_starts_for(payload))
    if root is None:
        return None
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from reflection_hooks import handle

    return handle(root, payload, host)


def _antigravity(payload: dict[str, Any]) -> dict[str, Any]:
    # Antigravity has no SessionStart/compact event. PreInvocation is therefore used
    # only for invocation 0; later invocations remain a no-op despite the host calling
    # the command hook again.
    if payload.get("invocationNum") != 0:
        return {}
    if _managed_root(_starts_for(payload)) is None:
        return {}
    return {"injectSteps": [{"ephemeralMessage": BOOTSTRAP_CONTEXT}]}


def _agy(payload: dict[str, Any]) -> dict[str, Any]:
    """Normalize the AGY CLI hook contract without storing prompt or tool payloads."""
    root = _managed_root(_starts_for(payload))
    if root is None:
        return {}
    event = payload.get("hookEventName")
    if event == "SessionStart":
        return {"injectSteps": [{"systemMessage": {"systemMessage": BOOTSTRAP_CONTEXT}}]}
    session = payload.get("conversationId")
    if not isinstance(session, str) or not session:
        return {}
    # Keep subagent state separate and do not force child continuations.
    parent = payload.get("rootConversationId")
    if isinstance(parent, str) and parent != session:
        return {}
    normalized: dict[str, Any] = {"session_id": session}
    if event == "PreInvocation":
        if payload.get("invocationNum") != 0:
            return {}
        normalized["hook_event_name"] = "UserPromptSubmit"
    elif event == "PostToolUse":
        call = payload.get("toolCall")
        if not isinstance(call, dict):
            return {}
        args = call.get("args")
        args = dict(args) if isinstance(args, dict) else {}
        if isinstance(args.get("Path"), str):
            args["path"] = args["Path"]
        normalized.update(
            hook_event_name="PostToolUse", tool_name=call.get("name"),
            tool_input=args, is_error=bool(payload.get("error")),
        )
    elif event == "Stop":
        if payload.get("fullyIdle") is not True:
            return {}
        if payload.get("terminationReason") != "NO_TOOL_CALL":
            return {}
        # Only an explicitly initial execution can request continuation.
        active = payload.get("continuationActive")
        execution = payload.get("executionNum")
        if active is not False and active is not True:
            if not isinstance(execution, int) or isinstance(execution, bool):
                return {}
            active = execution > 0
        normalized.update(hook_event_name="Stop", stop_hook_active=active or (
            isinstance(execution, int) and execution > 0
        ))
    else:
        return {}
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from reflection_hooks import handle

    result = handle(root, normalized, "agy")
    if event == "Stop" and isinstance(result, dict) and result.get("decision") == "block":
        return {"decision": "continue", "reason": result["reason"]}
    return {}


def _opencode(payload: dict[str, Any]) -> tuple[dict[str, Any] | str | None, int]:
    """Rulesync V2 emits Claude-style events; Stop continues via exit code 2."""
    event = payload.get("hook_event_name")
    if event == "SessionStart":
        return _claude_codex(payload), 0
    result = _reflect(payload, "opencode")
    if event == "Stop" and isinstance(result, dict) and result.get("decision") == "block":
        return result["reason"], 2
    # Other events observe/reset state; no unsupported output channel is assumed.
    return None, 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--host",
        choices=("claude-codex", "antigravity", "claude-reflect", "codex-reflect", "agy", "opencode"),
        required=True,
    )
    args = parser.parse_args()

    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        return 0
    if not isinstance(payload, dict):
        return 0

    output: dict[str, Any] | str | None
    if args.host == "claude-codex":
        output = _claude_codex(payload)
    elif args.host == "antigravity":
        output = _antigravity(payload)
    elif args.host == "agy":
        output = _agy(payload)
    elif args.host == "opencode":
        output, code = _opencode(payload)
        if code == 2:
            sys.stderr.write(str(output))
            return code
    else:
        output = _reflect(payload, args.host.split("-")[0])

    if isinstance(output, str):
        sys.stdout.write(output)
    elif output is not None:
        sys.stdout.write(json.dumps(output, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
