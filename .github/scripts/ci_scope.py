"""Select existing CI check groups using the complete changed-path set."""
import json
import os
from pathlib import Path
import subprocess

GROUPS = ("context", "identity", "t3", "sdlc")


def select(paths):
    selected = set()
    for path in paths:
        if path.startswith((".github/workflows/", ".github/scripts/")):
            return set(GROUPS)
        if path == "README.md" or path.startswith("skills/context-management/"):
            selected.add("context")
        if path.startswith("skills/github-agent-identity/"):
            selected.add("identity")
        if path.startswith("t3-workflow/"):
            selected.add("t3")
        if path in ("README.md", "t3-workflow/work-item-dispatcher/README.md") or path.startswith(
            ("skills/agentic-sdlc/", "skills/agentic-sdlc-")
        ):
            selected.add("sdlc")
    return selected


def changed_paths(event_name, event):
    if event_name == "pull_request":
        pr = event["pull_request"]
        revision = f'{pr["base"]["sha"]}...{pr["head"]["sha"]}'
    elif event_name == "push":
        before, after = event["before"], event["after"]
        if not before or set(before) == {"0"} or not after or set(after) == {"0"}:
            return None
        revision = f"{before}..{after}"
    else:
        return None
    # Include both sides of a rename as delete/add; preserve filenames exactly.
    raw = subprocess.check_output(
        ["git", "diff", "--name-only", "--no-renames", "-z", revision, "--"]
    )
    return [os.fsdecode(path) for path in raw.split(b"\0") if path]


def main():
    try:
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
        paths = changed_paths(os.environ["GITHUB_EVENT_NAME"], event)
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError):
        # Unknown changes must never silently skip checks.
        print("Unable to determine changed paths; running all check groups.")
        paths = None
    selected = set(GROUPS) if paths is None else select(paths)
    print("Selected checks:", ", ".join(sorted(selected)) or "none")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        for group in GROUPS:
            print(f"{group}={str(group in selected).lower()}", file=output)
        print(f"python={str(bool(selected & {'context', 'identity', 'sdlc'})).lower()}", file=output)


if __name__ == "__main__":
    main()
