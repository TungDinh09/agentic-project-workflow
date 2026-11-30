---
name: init-project
description: "Set up the project management part of the agentic-project-workflow in the current project: CLAUDE.md, Backlog.md config, .gitignore, lint and tests, plus a check of the required tools. Use when the user asks to set up, initialize or bootstrap this workflow in a project."
---

# Init project

Set up the current project and report what was done. Follow the steps in order.

## Rules

- Reply in the user's language. After step 2, reply in the chosen chat language.
- Ask the user before you install anything, one question per missing item. Install only what the user approves.
- Never commit and never push.
- Do not overwrite, move or delete a file of the project. The only edits to existing files are the `.gitignore` lines the script adds and the `CLAUDE.md` sections the user approves.

## 1. Existing files

The target is the root of the project. Inside a git repository, that is the output of `git rev-parse --show-toplevel`. If it differs from the current folder, ask which of the two to set up.

List what the target already has: `CLAUDE.md`, `.gitignore`, `backlog/`, `scripts/`. If it has a Backlog.md project elsewhere (`.backlog/` or `backlog.config.yml`), tell the user and ask whether to continue.

## 2. Questions

Ask for these values and do not guess them. Offer the folder name as the default project name. Write each language as its name, for example `English` or `Vietnamese`.

- Project name.
- Chat language: replies to the user.
- File language: docs, comments, plans and drafts.
- Backlog language: tasks, milestones, documents and notes.

## 3. Script

The script is `${CLAUDE_PLUGIN_ROOT}/skills/init-project/init_project.py`. If that path does not resolve to a file, use `init_project.py` in the base directory of this skill.

The script needs `python` 3.10 or later. If `python --version` fails or is older, handle `python` as in step 4 first.

1. Dry run. All the options shown are required. Quote each value for the shell.

   ```bash
   python "${CLAUDE_PLUGIN_ROOT}/skills/init-project/init_project.py" --target "<root>" --project-name "<name>" --chat-language "<chat>" --file-language "<file>" --backlog-language "<backlog>" --dry-run
   ```

2. The script stops with a traceback when a file stands where it needs a folder, or a folder where it needs a file. The dry run does not detect every such case, and the real run can then stop halfway. For each path under `created` and `updated`, check that no parent folder of it exists as a file. Check that `.gitignore` is not a folder. If a check fails, name the path, and stop until the user has resolved it.
3. Show the user the full output: `created`, `updated`, `skipped`. A skipped file stays as it is. If `scripts/` already existed, say that new files would be mixed with the user's files.
4. Wait for the user's approval. Then run the same command without `--dry-run`.

## 4. Tools

Check every item before you ask about any. Then, for each missing item, show the command, ask, and install it only after a yes.

| Item | Check | Install |
|---|---|---|
| git | `git --version` | [git downloads](https://git-scm.com/downloads) |
| python 3.10 or later, as the command `python` | `python --version` | [Python downloads](https://www.python.org/downloads/) |
| Backlog.md CLI | `backlog --version` | `npm i -g backlog.md` (needs [Node.js](https://nodejs.org/en/download)) |
| MCP (Model Context Protocol) server `backlog` | `claude mcp get backlog` | `claude mcp add backlog --scope user -- backlog mcp start` |
| Plugin `agent-skills` (required) | `claude plugin list` | `claude plugin marketplace add addyosmani/agent-skills`, then `claude plugin install agent-skills@addy-agent-skills` |

Keep the MCP server name `backlog`, because the workflow's agents call tools named `mcp__backlog__*`.

These plugins are optional. Say that the workflow runs without them, and ask about each one that is missing:

| Plugin | Install |
|---|---|
| `mattpocock-skills` | `claude plugin install mattpocock-skills@claude-plugins-official` |
| `pstack` | `claude plugin marketplace add cursor/plugins`, then `claude plugin install pstack@cursor-plugins` |
| `diataxis` | `claude plugin install diataxis@anthropic-plugin-directory` |

If the target is not a git repository, ask before you run `git init -b main` in it.

## 5. CLAUDE.md

Do this step only when the script listed `CLAUDE.md` under `skipped`.

1. Compare the project's `CLAUDE.md` with `${CLAUDE_PLUGIN_ROOT}/skills/init-project/templates/CLAUDE.md`. Compare by meaning, because the project can use other headings or another language.
2. List the sections and rules of the template that are missing, including the Backlog.md block between the `BACKLOG.MD MCP GUIDELINES` markers. Point out rules that contradict the template.
3. Ask which ones to add. Add only those, in the file language, with the answers of step 2 in place of the placeholders. Leave the existing text unchanged.

## 6. Checks

Run these in the target. Report each result. Do not fix the user's files to make a check pass.

| Check | Command |
|---|---|
| Lint | `python -m scripts.lint` |
| Test | `python -m unittest discover -s scripts/tests -t .` |
| Backlog | `backlog task list --plain` |

The lint checks all Markdown in the project, so an existing project can report violations in its own files. Some hook tests are skipped; that is expected.

## 7. Report

- Created, updated and skipped files, and any section added to `CLAUDE.md`.
- Missing items: tools and plugins not installed, checks that failed or could not run, and `<...>` placeholders left in `CLAUDE.md`.
- Next steps for the user: fill the placeholders, then review and commit the files. A git worktree needs at least one commit to start from. After installing a plugin or the MCP server, restart Claude Code.
