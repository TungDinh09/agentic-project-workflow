# scripts/lint

Checks the repository rules. Run from the repository root:

```
python -m scripts.lint                   # whole repository
python -m scripts.lint CLAUDE.md docs/   # only these paths
python -m unittest discover -s scripts/tests -t .   # tests
```

Exit 0 means pass, 1 means there are violations. Uses only the Python standard library.

## Flow

`__main__` → `services/runner` (collect files, load, let each rule check, sort) → `services/reporter`.

## Folders

| Folder | Contents |
|---|---|
| `core/` | configuration, the `Rule` class, the `Violation` type, `SourceFile` |
| `rules/common/` | rules for every Markdown file |
| `rules/docs/` | rules that apply only in `docs/` |
| `services/` | collect files, read Markdown, run rules, print results |
| `../tests/lint/` | tests, in a tree mirroring `rules/` |

## Enabled rules

| ID | File | Requires |
|---|---|---|
| `utf8` | `rules/common/encoding.py` | Markdown is UTF-8 |
| `section-sign` | `rules/common/section_sign.py` | no character 0xA7 |
| `link` | `rules/common/links.py` | relative links exist |
| `prefix` | `rules/docs/order_prefix.py` | `NN-` prefix in `docs/` |
| `docs-image` | `rules/docs/image_location.py` | no images in `docs/` |

Passing examples, violations and limits of each rule are at the top of the rule file.

## Adding a rule (3 steps)

1. Create a file in `rules/common/` or `rules/docs/`, named after the rule. Write a class that inherits `Rule` with `id`, `summary`, `applies_to`, `check`.
2. Add one line to `ALL_RULES` in `rules/__init__.py`.
3. Create `test_<name>.py` in the matching folder under `scripts/tests/lint/rules/`, inheriting `RuleTestCase` (see `scripts/tests/lint/helpers.py`).
