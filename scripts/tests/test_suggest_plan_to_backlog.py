"""Behaviour tests for the plugin hook that suggests the plan-to-backlog skill.

The hook is run as a subprocess, the way Claude Code runs it: JSON on stdin, JSON on stdout.
The tests skip when the hook file is absent, because the template copies `scripts/` into a new
project without copying `plugins/`.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = (
    Path(__file__).resolve().parents[2]
    / "plugins/agentic-project-workflow/hooks/suggest_plan_to_backlog.py"
)


@unittest.skipUnless(HOOK.is_file(), "plugin hook is not part of this project")
class SuggestPlanToBacklogTest(unittest.TestCase):
    """The reminder appears only for a `todo.md` that sits next to a `plan.md`."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def create(self, relative: str) -> Path:
        """Create a file under the temporary root and return its path."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x", encoding="utf-8")
        return path

    def run_hook(self, written: Path) -> str:
        """Run the hook for a written file and return its stdout."""
        payload = {"tool_input": {"file_path": str(written)}}
        result = subprocess.run(
            [sys.executable, str(HOOK)],
            input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            capture_output=True,
            check=True,
        )
        return result.stdout.decode("utf-8").strip()

    def assert_reminds(self, plan: Path, todo: Path) -> None:
        """Check the hook output names both files and the plugin skill."""
        stdout = self.run_hook(todo)
        self.assertTrue(stdout, "expected a reminder, got no output")
        output = json.loads(stdout)["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "PostToolUse")
        context = output["additionalContext"]
        self.assertIn(plan.as_posix(), context)
        self.assertIn(todo.as_posix(), context)
        self.assertIn("agentic-project-workflow:plan-to-backlog", context)

    def test_reminds_for_todo_next_to_plan(self) -> None:
        plan = self.create("plan.md")
        todo = self.create("todo.md")
        self.assert_reminds(plan, todo)

    def test_reminds_inside_tmp_plan_directory(self) -> None:
        plan = self.create("_tmp/my-plan/plan.md")
        todo = self.create("_tmp/my-plan/todo.md")
        self.assert_reminds(plan, todo)

    def test_reads_non_ascii_path_as_utf8(self) -> None:
        plan = self.create("_tmp/café/plan.md")
        todo = self.create("_tmp/café/todo.md")
        self.assert_reminds(plan, todo)

    def test_silent_for_other_file(self) -> None:
        self.create("todo.md")
        plan = self.create("plan.md")
        self.assertEqual(self.run_hook(plan), "")
        self.assertEqual(self.run_hook(self.create("notes.md")), "")

    def test_silent_for_todo_without_plan(self) -> None:
        self.assertEqual(self.run_hook(self.create("_tmp/my-plan/todo.md")), "")


if __name__ == "__main__":
    unittest.main()
