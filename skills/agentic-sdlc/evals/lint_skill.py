"""Dependency-free static validation; does not evaluate agent behavior."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def lint(root: Path) -> list[str]:
    errors = []
    entry = root / "SKILL.md"
    if not entry.is_file():
        return ["Missing SKILL.md"]
    text = entry.read_text(encoding="utf-8")
    match = re.match(r"\A---\nname: ([a-z0-9-]+)\ndescription: ([^\n]+)\n---\n", text)
    if not match or match[1] != root.name or not 1 <= len(match[2].strip()) <= 1024:
        errors.append("SKILL.md: expected matching name and 1–1024 character description")
    for relative in ("references/backlog.md", "references/implementation.md",
                     "references/review.md", "references/delivery.md",
                     "references/coordinator.md", "adapters/github.md",
                     "adapters/gitlab.md", "adapters/azure-devops.md",
                     "adapters/github-backlog-import.md", "evals/scenarios.md"):
        if not (root / relative).is_file():
            errors.append(f"Missing {relative}")
    for doc in sorted(root.rglob("*.md")):
        body = re.sub(r"(?ms)^\s*\x60{3}[^\n]*\n.*?^\s*\x60{3}\s*$", "", doc.read_text(encoding="utf-8"))
        for target in re.findall(r"\]\(([^\s)]+)\)", body):
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            path, _, fragment = target.partition("#")
            dest = (doc.parent / path).resolve() if path else doc
            if not dest.is_relative_to(root.resolve()) or not dest.exists():
                errors.append(f"{doc.relative_to(root)}: unresolved local link {target}")
            elif fragment and dest.is_file() and dest.suffix == ".md":
                headings = re.findall(r"(?m)^#{1,6} (.+)$", dest.read_text(encoding="utf-8"))
                slugs = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                if fragment not in slugs:
                    errors.append(f"{doc.relative_to(root)}: unresolved heading {target}")
    return errors


if __name__ == "__main__":
    issues = lint(ROOT)
    if issues:
        print("\n".join(issues), file=sys.stderr)
        sys.exit(1)
    print("Agentic SDLC structure and local links OK")
