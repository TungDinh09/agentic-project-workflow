# Set up the workflow in a project

At the end, your project has Backlog.md, the `agentic-project-workflow` plugin and the template files, and the checks in [Verification](#verification) pass.

This guide sets up Claude Code in a terminal. The commands were checked with Claude Code 2.1.332 and Backlog.md 1.57.4. Run shell commands in bash; on Windows, use Git Bash.

## Prerequisites

| Tool | Requirement | Used for |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/setup) | Installed and signed in | Running the workflow |
| [Node.js](https://nodejs.org/en/download) | Provides `npm` | Installing Backlog.md |
| [Python](https://www.python.org/downloads/) | 3.10 or later, as the command `python` on `PATH` | Plugin hook, lint, tests |
| [git](https://git-scm.com/downloads) | Any recent version | Branches and worktrees |

Run `python --version`. The hook and the lint call `python`, so a machine that only has `python3` needs a `python` command too.

## Backlog.md

1. Install [Backlog.md](https://github.com/MrLesk/Backlog.md):

   ```bash
   npm i -g backlog.md
   ```

2. Register its MCP (Model Context Protocol) server in Claude Code. Keep the name `backlog`, because the plugin's agents call tools named `mcp__backlog__*`.

   ```bash
   claude mcp add backlog --scope user -- backlog mcp start
   ```

You initialize the project later, in [Template](#template).

## Plugin

The plugin holds 6 agents, 3 skills and 1 hook. Where you use it decides which parts load, as listed in [plugin feature support](https://claude.com/docs/plugins/platform-support):

| Part | claude.ai chat | Cowork | Claude Code |
|---|---|---|---|
| Skills | Loads | Loads | Loads |
| Agents | Ignored | Loads | Loads |
| Hook | Ignored | Loads | Loads |

The workflow needs the agents, so it does not work in claude.ai chat.

Add the plugin in one of two ways. Use only one, so that you do not get two copies.

### Command line

```bash
claude plugin marketplace add TungDinh09/agentic-project-workflow
claude plugin install agentic-project-workflow@agentic-project-workflow
```

If the repository is private, git on your machine must already have access to it. See [Install plugins](https://code.claude.com/docs/en/plugins/install).

### claude.ai account

Claude Code 2.1.273 or later downloads the plugins of the claude.ai account you are signed in to.

1. In claude.ai, open **Customize > Plugins**.
2. Select **Add > Add marketplace** and enter `TungDinh09/agentic-project-workflow`. For a private repository, connect GitHub when the dialog asks.
3. Add the `agentic-project-workflow` plugin from that marketplace.
4. Start Claude Code with the same account, or run `/reload-plugins` in an open session.

The details are in [Plugins](https://claude.com/docs/plugins/overview).

## Third-party plugins

These plugins are installed from their own sources. This repository does not contain them.

### Required

The task executor and the template `CLAUDE.md` call skills of [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills). Its `planning-and-task-breakdown` skill is the planning step of the workflow.

```bash
claude plugin marketplace add addyosmani/agent-skills
claude plugin install agent-skills@addy-agent-skills
```

If the clone fails with `Permission denied (publickey)`, add the marketplace by its HTTPS address, as the repository's README describes.

### Optional

The workflow runs without these. Install the ones you want.

| Repository | Plugin |
|---|---|
| [mattpocock/skills](https://github.com/mattpocock/skills) | `mattpocock-skills` |
| [cursor/plugins](https://github.com/cursor/plugins) | `pstack` |
| [hrsandrabi/diataxis](https://github.com/hrsandrabi/diataxis) | `diataxis` |

`mattpocock-skills` comes from Anthropic's official marketplace:

```bash
claude plugin install mattpocock-skills@claude-plugins-official
```

If Claude Code does not know that marketplace, run `claude plugin marketplace add anthropics/claude-plugins-official` first.

`pstack` comes from the Cursor marketplace:

```bash
claude plugin marketplace add cursor/plugins
claude plugin install pstack@cursor-plugins
```

`diataxis` comes from Anthropic's plugin directory, which is built into Claude Code:

```bash
claude plugin install diataxis@anthropic-plugin-directory
```

The manifest of this plugin names `andrabis/diataxis-documentation` as its repository. That address does not open; the directory downloads from `hrsandrabi/diataxis`.

## Template

Run these steps in the root of your project.

1. For a new project, create the repository with `main` as its branch. The task reviewer compares work with `main`.

   ```bash
   git init -b main
   ```

2. Clone this repository next to your project. Copy the repository URL from GitHub.

   ```bash
   git clone <repository-url> ../agentic-project-workflow
   ```

3. Copy the template. **Warning:** these commands overwrite `CLAUDE.md`, `backlog/config.yml` and files of the same name in `scripts/`. If your project has any of them, merge by hand instead.

   ```bash
   KIT=../agentic-project-workflow
   cp "$KIT/CLAUDE.md" .
   mkdir -p backlog scripts
   cp "$KIT/backlog/config.yml" backlog/
   cp -r "$KIT/scripts/." scripts/
   ```

4. Add the local folders to your project's `.gitignore`:

   ```bash
   printf '\n_tmp/\n.claude/plans/\n.claude/worktrees/\n__pycache__/\n' >> .gitignore
   ```

5. Initialize Backlog.md with your project name. This replaces `project_name` in `backlog/config.yml` and keeps the template's labels and Definition of Done. `--integration-mode none` leaves `CLAUDE.md` unchanged, which already has the Backlog.md instructions.

   ```bash
   backlog init "My Project" --defaults --integration-mode none
   ```

   If it warns that no git remote is configured, either add a remote later or run `backlog config set remoteOperations false`.

6. Replace these placeholders in `CLAUDE.md`:

   | Section | Placeholders |
   |---|---|
   | `Overview` | `<project name>`, `<what>`, `<whom>`, `<tasks>`, `<path to the problem definition>` |
   | `Structure` | `<source folders>`, `<code, experiments, data>` |
   | `Writing style` | `<chat language>`, `<file language>`, `<backlog language>` |

7. Commit the setup. A git worktree needs at least one commit to start from.

   ```bash
   git add CLAUDE.md .gitignore backlog scripts
   git commit -m "chore: add agentic-project-workflow template"
   ```

## Model

Start Claude Code in your project with `claude`, then run:

```
/model opusplan
```

`opusplan` uses Opus in plan mode and Sonnet outside it. See [model configuration](https://code.claude.com/docs/en/model-config).

## Verification

Run these in the root of your project.

| Command | Expected result |
|---|---|
| `claude plugin list` | `agentic-project-workflow` and `agent-skills` are listed as enabled or loaded |
| `claude plugin details agentic-project-workflow` | `Skills (3)`, `Agents (6)`, `Hooks (1)` |
| `claude mcp get backlog` | Status is `Connected` |
| `backlog config list` | Your project name; labels include `type:docs` |
| `python -m scripts.lint` | `0 violation(s)` |
| `python -m unittest discover -s scripts/tests -t .` | `OK`; the hook tests are skipped |

The lint checks all Markdown in the project, so an existing project can report violations in its own files. The rules are in `scripts/lint/README.md`.

Then check the workflow in a Claude Code session:

1. Ask: "Write `_tmp/smoke/plan.md`, then `_tmp/smoke/todo.md` with one task."
2. Claude asks whether to put the plan into the backlog. Choose **Not yet**.
3. Delete `_tmp/smoke/`.
