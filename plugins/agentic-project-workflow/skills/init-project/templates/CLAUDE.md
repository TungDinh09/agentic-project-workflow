# CLAUDE.md

## Overview

`<project name>` builds `<what>` for `<whom>`. Main tasks: `<tasks>`. Details: `<path to the problem definition>`.

## Structure

| Path | Contents |
|---|---|
| `docs/` | Project documentation |
| `assets/docs/` | Images used by the docs |
| `backlog/` | Backlog.md tasks |
| `scripts/` | Lint and tests |
| `_tmp/` | Local plans, not in git |
| `<source folders>` | `<code, experiments, data>` |

Check the actual structure before adding code. Read a folder's `README.md` before reading its detail files.

## Commands

| Job | Command |
|---|---|
| Lint | `python -m scripts.lint [path...]` |
| Test | `python -m unittest discover -s scripts/tests -t .` |

## Writing style

Applies to docs, comments, backlog entries and chat.

| What | Language |
|---|---|
| Chat language: replies to the user | `<chat language>` |
| File language: docs, comments, docstrings, `plan.md`, `todo.md`, drafts in `_tmp/` | `<file language>` |
| Backlog language: tasks, drafts, milestones, documents, decisions, notes | `<backlog language>` |

- Keep programming terms and the terms of the subject in English (`lint`, `overview`, `guardrails`).
- Write each language with all its diacritics and special characters.
- Keep the main points, one point per line.
- Headings are 1 to 3 words and state the content of the section: `Overview`, `Abstract`, `Glossary`, `Methodology`, `Discussion`, `Commands`, or a topic name.
- A file holds only what is true now. Status, removed items, update dates and "old to new" notes go in the commit message.
- Every file in `docs/` is equally important.
- In docs, prefer mermaid diagrams and short tables to long paragraphs.
- Math: LaTeX, `$...$` inside a sentence, `$$` on its own line for an equation.
- Refer to sections in words: "section 3.2".
- Markdown is UTF-8; read and write it with UTF-8 encoding.

## Naming

- A name tells a stranger which problem the file solves: `01-problem-definition.md`.
- Use real English words, kebab-case, lowercase.
- Images of a doc go in `assets/docs/<folder in docs>/<md name>/NN-<image name>`; when you rename the md file, rename its image folder too.

## Code comments

Write for a reader who has not coded in a long time.

| Place | Convention |
|---|---|
| Top of file | Docstring: what the file does and why it exists |
| Class, public function | Docstring whose first line is a one-sentence summary (PEP 257) |
| `Examples:` | When the result is hard to guess; runnable `>>>` form, covered by a test |
| Function body | Explain only *why* |
| Name, type hint | English names, with type hints |

## Task type

Every task in `plan.md` and `todo.md` states a `Type`, which becomes a `type:` label in the backlog. Split a task that has two types.

| Type | Product | Skills used to execute it |
|---|---|---|
| `docs` | Documentation | `agentic-project-workflow:write-docs` |
| `code` | Code with tests | `agent-skills:incremental-implementation`, `agent-skills:test-driven-development` |
| `test` | Tests for existing code | `agent-skills:test-driven-development` |

- Put `plan.md` and `todo.md` in `_tmp/<plan-name>/`, one folder per plan; do not use `tasks/`.
- `_tmp/` stays out of git. Content that must be kept and reviewed goes into `backlog/`.
- After a planning skill has written `plan.md` and `todo.md`, call the `agentic-project-workflow:plan-to-backlog` skill to ask the user whether to put them into the backlog and execute.

## Git

- Make every file change in the repository inside a git worktree (`.claude/worktrees/<name>`). Do not edit the main checkout, and do not use `git switch -c` instead.
- The user verifies in the worktree and then merges into `main`; an agent merges only when asked.
- Commit and push only when asked.
- The commit message is the log: record the change, the reason and what was removed.

<!-- BACKLOG.MD MCP GUIDELINES START -->
<!-- backlog.md-instructions-version: 1.57.4 -->

<CRITICAL_INSTRUCTION>

## BACKLOG WORKFLOW INSTRUCTIONS

This project uses Backlog.md MCP for all task and project management activities.

**CRITICAL GUIDANCE**

- If your client supports MCP resources, read `backlog://workflow/overview` to understand when and how to use Backlog for this project.
- If your client only supports tools or the above request fails, call `backlog.get_backlog_instructions()` to load the tool-oriented overview. Use the `instruction` selector when you need `task-creation`, `task-execution`, or `task-finalization`.

- **First time working here?** Read the overview resource IMMEDIATELY to learn the workflow
- **Already familiar?** You should have the overview cached ("## Backlog.md Overview (MCP)")
- **When to read it**: BEFORE creating tasks, or when you're unsure whether to track work

These guides cover:
- Decision framework for when to create tasks
- Search-first workflow to avoid duplicates
- Links to detailed guides for task creation, execution, and finalization
- MCP tools reference

You MUST read the overview resource to understand the complete workflow. The information is NOT summarized here.

</CRITICAL_INSTRUCTION>

<!-- BACKLOG.MD MCP GUIDELINES END -->
