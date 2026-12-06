#!/usr/bin/env python3
"""Project launcher: resolve the installed skill, never install or grant trust."""
from pathlib import Path
import os
import sys


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    global_agents = Path(os.environ.get("AGENTS_HOME") or Path.home() / ".agents").expanduser()
    for agents in (root / ".agents", global_agents):
        provider = agents / "skills/context-management/hooks/context_provider.py"
        if provider.is_file():
            os.execv(sys.executable, [sys.executable, str(provider), *sys.argv[1:]])
    print("Context Management provider not installed; install/update the skill.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
