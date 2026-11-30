"""Command line entry point: read arguments, call the runner, print, return the exit code.

    python -m scripts.lint                     # scan the whole repository
    python -m scripts.lint CLAUDE.md docs/     # only these paths

Exit 0 means no violations, 1 means there are some. No check logic lives here.
"""
import sys

from scripts.lint.core.config import ROOT
from scripts.lint.services.reporter import report
from scripts.lint.services.runner import run


def main(argv: list[str]) -> int:
    # The Windows console is not UTF-8 by default, so non-ASCII paths would fail.
    sys.stdout.reconfigure(encoding="utf-8")
    result = run(argv, ROOT)
    report(result)
    return 1 if result.violations else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
