"""Tests of the draft format check that plan-to-backlog runs before draft-critic."""
import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parents[2]
          / "plugins/agentic-project-workflow/skills/plan-to-backlog/check_drafts.py")
spec = importlib.util.spec_from_file_location("check_drafts", SCRIPT)
check_drafts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_drafts)

# The layout Backlog.md 1.57 writes.
PLAN = "## Task List\n- [ ] Task 1: a\n- [ ] Task 2: b\n"

DRAFT = """---
id: DRAFT-1
title: 'Demo'
status: Draft
labels:
  - risk:low
  - model:haiku
  - type:docs
dependencies: []
documentation:
  - CLAUDE.md
modified_files:
  - a.md
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Goal: do X.
Plan task: 2

## Out of scope
- Y
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 rule one — `python -m scripts.lint`
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 lint exits 0
<!-- DOD:END -->
"""


class CheckDraftTest(unittest.TestCase):
    def test_good_draft(self):
        self.assertEqual(check_drafts.check(DRAFT, PLAN), [])

    def test_crlf_and_inline_list(self):
        text = DRAFT.replace("documentation:\n  - CLAUDE.md", "documentation: [CLAUDE.md]")
        self.assertEqual(check_drafts.check(text.replace("\n", "\r\n"), PLAN), [])

    def test_each_rule_is_reported(self):
        cases = {
            1: [("## Out of scope\n- Y\n", ""), ("Goal: do X.\n", "")],
            2: [(" — `python -m scripts.lint`", ""), ("- [ ] #1 rule one — `python -m scripts.lint`\n", "")],
            3: [("  - CLAUDE.md\n", ""), ("  - CLAUDE.md\n", "  - a\n  - b\n  - c\n  - d\n"),
                ("modified_files:\n  - a.md\n", "")],
            4: [("  - risk:low\n", ""), ("  - risk:low\n", "  - risk:low\n  - risk:high\n")],
            5: [("Plan task: 2\n", ""), ("Plan task: 2", "Plan task: 9")],
        }
        for rule, edits in cases.items():
            for old, new in edits:
                with self.subTest(rule=rule, old=old, new=new):
                    errors = check_drafts.check(DRAFT.replace(old, new), PLAN)
                    self.assertEqual([number for number, _ in errors], [rule])

    def run_main(self, files, ids):
        with tempfile.TemporaryDirectory() as folder:
            drafts = Path(folder) / "backlog" / "drafts"
            drafts.mkdir(parents=True)
            for name, text in files.items():
                (drafts / name).write_text(text, encoding="utf-8")
            plan = Path(folder) / "plan.md"
            plan.write_text(PLAN, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code = check_drafts.main(["--root", folder, "--plan", str(plan), *ids])
        return code, out.getvalue().splitlines()

    def test_pass_by_id(self):
        self.assertEqual(self.run_main({"draft-1 - Demo.md": DRAFT}, ["DRAFT-1"]), (0, ["DRAFT-1: PASS"]))

    def test_missing_draft_fails(self):
        code, lines = self.run_main({"draft-10 - Demo.md": DRAFT}, ["DRAFT-1"])
        self.assertEqual((code, lines), (1, ["DRAFT-1: FAIL 0 — draft file not found"]))


if __name__ == "__main__":
    unittest.main()
