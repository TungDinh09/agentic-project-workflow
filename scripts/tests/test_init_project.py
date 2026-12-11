"""Behaviour tests for the `init_project.py` script of the init-project skill.

The script is run as a subprocess, the way the skill runs it. The tests also keep the
templates equal to the files at the repository root, so the two copies cannot drift apart.
They skip when the plugin folder is absent.
"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins/agentic-project-workflow"
SKILL = PLUGIN / "skills/init-project"
SCRIPT = SKILL / "init_project.py"
TEMPLATES = SKILL / "templates"


def files_under(folder: Path) -> dict[str, bytes]:
    """Map each file below `folder` to its content, ignoring Python bytecode."""
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in folder.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }


def text_of(path: Path) -> str:
    """Read a file with newlines normalised, so a CRLF checkout compares equal."""
    return path.read_text(encoding="utf-8")


@unittest.skipUnless(PLUGIN.is_dir(), "plugin folder is not part of this project")
class InitProjectTest(unittest.TestCase):
    """The script fills a new project and never destroys what is already there."""

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.target = Path(directory.name) / "project"

    def run_script(self, *extra: str, name: str = "Demo") -> str:
        """Run the script on the temporary target and return its stdout."""
        result = subprocess.run(
            [
                sys.executable, "-B", str(SCRIPT),
                "--target", str(self.target),
                "--project-name", name,
                "--chat-language", "Tiếng Việt",
                "--file-language", "LangFile",
                "--backlog-language", "LangBacklog",
                *extra,
            ],
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def write(self, relative: str, content: bytes) -> None:
        """Create a file of the user inside the target."""
        path = self.target / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def test_creates_every_template_file(self) -> None:
        stdout = self.run_script()
        expected = set(files_under(TEMPLATES)) - {"gitignore"} | {".gitignore"}
        self.assertEqual(set(files_under(self.target)), expected)
        for relative in expected:
            self.assertIn(f"  {relative}\n", stdout)

    def test_fills_project_name_and_languages(self) -> None:
        self.run_script()
        config = text_of(self.target / "backlog/config.yml")
        self.assertIn('project_name: "Demo"\n', config)
        claude = text_of(self.target / "CLAUDE.md")
        for value in ("Demo", "Tiếng Việt", "LangFile", "LangBacklog"):
            self.assertIn(value, claude)
        self.assertIsNone(re.search(r"<((chat|file|backlog) language|project name)>", claude))

    def test_quotes_project_name_in_config(self) -> None:
        self.run_script(name='The "best" one')
        config = text_of(self.target / "backlog/config.yml")
        self.assertIn('project_name: "The \\"best\\" one"\n', config)

    def test_does_not_overwrite_existing_files(self) -> None:
        mine = {
            "CLAUDE.md": b"my rules <project name>",
            "backlog/config.yml": b"my config",
            "scripts/README.md": b"my scripts",
        }
        for relative, content in mine.items():
            self.write(relative, content)
        stdout = self.run_script()
        for relative, content in mine.items():
            self.assertEqual((self.target / relative).read_bytes(), content)
        skipped = stdout.split("skipped:\n", 1)[1]
        for relative in mine:
            self.assertIn(f"  {relative}\n", skipped)
        self.assertTrue((self.target / "scripts/lint/__main__.py").is_file())

    def test_appends_only_missing_gitignore_lines(self) -> None:
        self.write(".gitignore", b"node_modules/\r\n_tmp/")
        self.run_script()
        self.assertEqual(
            (self.target / ".gitignore").read_bytes(),
            b"node_modules/\r\n_tmp/\r\n"
            b".claude/plans/\r\n.claude/worktrees/\r\n__pycache__/\r\n",
        )

    def test_second_run_changes_nothing(self) -> None:
        self.write(".gitignore", b"node_modules/\n")
        self.run_script()
        before = files_under(self.target)
        stdout = self.run_script()
        self.assertEqual(files_under(self.target), before)
        self.assertIn("created:\n  (none)\n", stdout)
        self.assertIn("updated:\n  (none)\n", stdout)

    def test_dry_run_creates_nothing(self) -> None:
        stdout = self.run_script("--dry-run")
        self.assertFalse(self.target.exists())
        self.assertIn("  CLAUDE.md\n", stdout)

    def test_dry_run_leaves_gitignore_unchanged(self) -> None:
        self.write(".gitignore", b"node_modules/\n")
        self.run_script("--dry-run")
        self.assertEqual(files_under(self.target), {".gitignore": b"node_modules/\n"})


@unittest.skipUnless(PLUGIN.is_dir(), "plugin folder is not part of this project")
class TemplatesMatchRepositoryTest(unittest.TestCase):
    """Each template is the copy of a file at the repository root."""

    def test_same_set_of_files(self) -> None:
        scripts = {
            f"scripts/{relative}" for relative in files_under(ROOT / "scripts")
        } - {
            # These test the plugin itself, so a set up project does not get them.
            "scripts/tests/test_init_project.py",
            "scripts/tests/test_check_drafts.py",
        }
        expected = scripts | {"CLAUDE.md", "backlog/config.yml", "gitignore"}
        self.assertEqual(set(files_under(TEMPLATES)), expected)

    def test_same_content(self) -> None:
        for relative in files_under(TEMPLATES):
            source = ".gitignore" if relative == "gitignore" else relative
            expected = text_of(ROOT / source)
            if relative == "backlog/config.yml":
                expected = re.sub(
                    r"(?m)^project_name: .*$", 'project_name: "<project name>"', expected
                )
            with self.subTest(relative):
                self.assertEqual(text_of(TEMPLATES / relative), expected)


if __name__ == "__main__":
    unittest.main()
