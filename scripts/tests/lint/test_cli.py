"""Run the real `python -m scripts.lint` command on a fake repository.

The package is copied into a temporary folder so that the repository root (ROOT) points
there, with no extra parameter that only serves tests.
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.lint.core.config import ROOT


class CliTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name).resolve()
        ignore = shutil.ignore_patterns("__pycache__")
        shutil.copytree(ROOT / "scripts" / "lint", self.repo / "scripts" / "lint", ignore=ignore)
        shutil.copy(ROOT / "scripts" / "__init__.py", self.repo / "scripts")
        (self.repo / "docs").mkdir()

    def lint(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-B", "-m", "scripts.lint", *args],
            cwd=self.repo, capture_output=True, encoding="utf-8",
        )

    def test_clean_repo_exits_zero(self):
        (self.repo / "docs" / "01-a.md").write_text("café", encoding="utf-8")
        result = self.lint("docs")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "--- 1 file(s), 0 violation(s)\n")

    def test_violations_exit_one_and_are_sorted(self):
        (self.repo / "docs" / "b.md").write_text("[x](no.md)", encoding="utf-8")
        (self.repo / "docs" / "a.md").write_text("café", encoding="utf-8")
        result = self.lint("docs")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "docs/a.md: [prefix] file is missing the NN- prefix",
                "docs/b.md: [prefix] file is missing the NN- prefix",
                "docs/b.md:1: [link] does not exist: no.md",
                "--- 2 file(s), 3 violation(s)",
            ],
        )
