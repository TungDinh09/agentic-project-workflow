# scripts

Internal tooling of this repository, used in the acceptance criteria and Definition of Done of backlog tasks. Run every command from the repository root; only the Python standard library is needed.

| Folder | Purpose | How to run |
|---|---|---|
| [lint/](lint/README.md) | Check Markdown rules and the `docs/` structure | `python -m scripts.lint [path...]` |
| `tests/` | Tests for the lint and the plugin hook | `python -m unittest discover -s scripts/tests -t .` |
| `tests/lint/` | Tests for the lint only | `python -m unittest discover -s scripts/tests/lint -t .` |

The hook test, `tests/test_suggest_plan_to_backlog.py`, is skipped when the plugin hook file is absent.
