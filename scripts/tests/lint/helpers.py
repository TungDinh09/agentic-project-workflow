"""Shared test harness (idea taken from ESLint's RuleTester).

Each test file inherits `RuleTestCase`, sets `rule`, then only declares the input files
and the expected result:

    class SectionSignTest(RuleTestCase):
        rule = SectionSignRule()

        def test_valid(self):
            self.assertValid({"a.md": "section 3.2"})
"""
import tempfile
import unittest
from pathlib import Path

from scripts.lint.core.base import Rule
from scripts.lint.services.runner import run


class RuleTestCase(unittest.TestCase):
    rule: Rule

    def lint(self, files: dict[str, str | bytes]) -> list[str]:
        """Create a temporary folder holding `files`, run only `self.rule`, return the error lines."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                data = content.encode("utf-8") if isinstance(content, str) else content
                path.write_bytes(data)
            result = run([], root, rules=(self.rule,))
        return [violation.format() for violation in result.violations]

    def assertValid(self, files: dict[str, str | bytes]) -> None:
        self.assertEqual(self.lint(files), [])

    def assertViolations(self, files: dict[str, str | bytes], expected: list[str]) -> None:
        self.assertEqual(self.lint(files), expected)
