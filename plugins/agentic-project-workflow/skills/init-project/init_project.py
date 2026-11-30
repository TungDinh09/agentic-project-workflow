"""Copy the project management files of `templates/` into a target folder.

It exists so that setting up a project never destroys the user's files: a file that is
already there is skipped, and `.gitignore` only receives the lines it is missing.
Only the Python standard library is used.
"""
import argparse
import json
import re
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent / "templates"
# Stored without the dot so that git does not apply it inside the plugin.
GITIGNORE_TEMPLATE = "gitignore"


def parse_args() -> argparse.Namespace:
    """Read the command line options."""
    parser = argparse.ArgumentParser(description="Set up project management files.")
    parser.add_argument("--target", required=True, type=Path, help="project folder")
    parser.add_argument("--project-name", required=True)
    parser.add_argument("--chat-language", required=True)
    parser.add_argument("--file-language", required=True)
    parser.add_argument("--backlog-language", required=True)
    parser.add_argument("--dry-run", action="store_true", help="only print the plan")
    return parser.parse_args()


def render(relative: str, args: argparse.Namespace) -> bytes:
    """Return the content of a template with its placeholders filled in."""
    content = (TEMPLATES / relative).read_bytes()
    if relative == "backlog/config.yml":
        # A JSON string is also a valid quoted YAML string, so quotes stay escaped.
        name = json.dumps(args.project_name, ensure_ascii=False)
        return content.replace(b'"<project name>"', name.encode("utf-8"))
    if relative == "CLAUDE.md":
        values = {
            "project name": args.project_name,
            "chat language": args.chat_language,
            "file language": args.file_language,
            "backlog language": args.backlog_language,
        }
        # One pass, so a value that looks like a placeholder is not replaced again.
        text = re.sub(
            f"`<({'|'.join(values)})>`",
            lambda match: values[match.group(1)],
            content.decode("utf-8"),
        )
        return text.encode("utf-8")
    return content


def missing_lines(existing: bytes, template: bytes) -> list[bytes]:
    """List the ignore patterns of `template` that `existing` does not have."""
    present = {line.strip() for line in existing.removeprefix(b"\xef\xbb\xbf").splitlines()}
    return [
        line for line in template.splitlines()
        if line.strip() and not line.startswith(b"#") and line.strip() not in present
    ]


def append_lines(path: Path, existing: bytes, lines: list[bytes]) -> None:
    """Add `lines` at the end of a file, keeping its newline style."""
    newline = b"\r\n" if b"\r\n" in existing else b"\n"
    separator = newline if existing and not existing.endswith(b"\n") else b""
    with path.open("ab") as file:
        file.write(separator + b"".join(line + newline for line in lines))


def init_project(args: argparse.Namespace) -> dict[str, list[str]]:
    """Set up the target folder and report which files were created, updated or skipped."""
    report: dict[str, list[str]] = {"created": [], "updated": [], "skipped": []}
    for source in sorted(TEMPLATES.rglob("*")):
        if not source.is_file() or "__pycache__" in source.parts:
            continue
        template = source.relative_to(TEMPLATES).as_posix()
        relative = ".gitignore" if template == GITIGNORE_TEMPLATE else template
        destination = args.target / relative
        content = render(template, args)
        if not destination.exists():
            report["created"].append(relative)
            if not args.dry_run:
                destination.parent.mkdir(parents=True, exist_ok=True)
                # "x" refuses to write over anything, a dangling link included.
                with destination.open("xb") as file:
                    file.write(content)
            continue
        if template == GITIGNORE_TEMPLATE:
            existing = destination.read_bytes()
            lines = missing_lines(existing, content)
            if lines:
                report["updated"].append(relative)
                if not args.dry_run:
                    append_lines(destination, existing, lines)
                continue
        report["skipped"].append(relative)
    return report


def main() -> int:
    """Run the script and print the report."""
    args = parse_args()
    if args.target.exists() and not args.target.is_dir():
        print("error: --target is not a folder", file=sys.stderr)
        return 1
    report = init_project(args)
    if args.dry_run:
        print("dry run: nothing was written")
    for title, paths in report.items():
        print(f"{title}:")
        for path in paths or ["(none)"]:
            print(f"  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
