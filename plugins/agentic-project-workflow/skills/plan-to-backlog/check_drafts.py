"""Check the format of Backlog.md drafts, so that draft-critic only reads well-formed ones.

    python check_drafts.py DRAFT-1 DRAFT-2 --plan <plan.md> [--root <project folder>]

It is a script and not an agent because every rule is mechanical and costs no tokens
this way. Exit 0 means every draft passes. Only the Python standard library is used.
"""
import argparse
import re
import sys
from pathlib import Path

LABEL_KINDS = ("risk", "model", "type")


def front_list(front: str, key: str) -> list[str]:
    """Return a YAML list of the frontmatter, written as a block or inline."""
    match = re.search(rf"^{key}:[ \t]*(.*)((?:\n[ \t]+.*)*)", front, re.M)
    if not match:
        return []
    inline, block = match.group(1).strip(), match.group(2)
    if inline.startswith("["):
        items = inline.strip("[]").split(",")
    else:
        items = re.findall(r"^[ \t]+- (.*)$", block, re.M)
    return [item.strip().strip("'\"") for item in items if item.strip()]


def section(text: str, name: str) -> str:
    """Return the text between the BEGIN and END markers that Backlog.md writes."""
    match = re.search(rf"<!-- {name}:BEGIN -->(.*?)<!-- {name}:END -->", text, re.S)
    return match.group(1).strip() if match else ""


def check(text: str, plan: str) -> list[tuple[int, str]]:
    """Return the broken rules of one draft as (rule number, what is missing)."""
    text = text.replace("\r\n", "\n")
    errors: list[tuple[int, str]] = []
    front = text.split("\n---", 1)[0]

    description = section(text, "SECTION:DESCRIPTION")
    parts = re.split(r"^#*[ \t]*Out of scope\b", description, maxsplit=1, flags=re.M | re.I)
    if len(parts) < 2:
        errors.append((1, 'no "Out of scope" section'))
    elif not re.sub(r"^Plan task:.*$", "", parts[0], flags=re.M).strip():
        errors.append((1, "no goal before the Out of scope section"))

    criteria = [line for line in section(text, "AC").splitlines() if line.startswith("- [")]
    if not criteria:
        errors.append((2, "no acceptance criteria"))
    for line in criteria:
        if not re.search(r"\S — `[^`]+`", line):
            errors.append((2, f'AC is not "rule — `command`": {line[6:]}'))

    if not 1 <= len(front_list(front, "documentation")) <= 3:
        errors.append((3, "documentation must list 1 to 3 files"))
    if not front_list(front, "modified_files"):
        errors.append((3, "modifiedFiles is empty"))

    labels = front_list(front, "labels")
    for kind in LABEL_KINDS:
        count = sum(label.startswith(f"{kind}:") for label in labels)
        if count != 1:
            errors.append((4, f"needs exactly one {kind}: label, has {count}"))

    # A number, not a title: the plan and the backlog can be in different languages.
    source = re.search(r"^Plan task:[ \t]*(\d+)[ \t]*$", description, re.M)
    if not source:
        errors.append((5, 'no "Plan task: <number>" line'))
    elif not re.search(rf"\bTask {source.group(1)}:", plan):
        errors.append((5, f"plan.md has no Task {source.group(1)}"))
    return errors


def main(argv: list[str]) -> int:
    """Print one PASS line, or the FAIL lines, for every draft ID."""
    parser = argparse.ArgumentParser(description="Check the format of backlog drafts.")
    parser.add_argument("ids", nargs="+", help="draft IDs, for example DRAFT-1")
    parser.add_argument("--root", type=Path, default=Path("."), help="project folder")
    parser.add_argument("--plan", required=True, type=Path, help="the plan.md of the drafts")
    args = parser.parse_args(argv)
    plan = args.plan.read_text(encoding="utf-8-sig")
    failed = False
    for draft_id in args.ids:
        # Files are named "draft-1 - Title.md"; the space keeps draft-1 apart from draft-10.
        paths = sorted((args.root / "backlog" / "drafts").glob(f"{draft_id.lower()} *.md"))
        if paths:
            errors = check(paths[0].read_text(encoding="utf-8-sig"), plan)
        else:
            errors = [(0, "draft file not found")]
        failed = failed or bool(errors)
        for number, message in errors:
            print(f"{draft_id}: FAIL {number} — {message}")
        if not errors:
            print(f"{draft_id}: PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    # The Windows console is not UTF-8 by default.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
