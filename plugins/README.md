# plugins

The marketplace has one plugin, [agentic-project-workflow](agentic-project-workflow/.claude-plugin/plugin.json), with 6 agents, 3 skills and 1 hook. To install it, follow the [setup guide](../docs/01-setup-guide.md).

Claude Code calls each agent and skill with the plugin name as prefix, for example `agentic-project-workflow:task-executor`.

## Agents

| Agent | Model | Job |
|---|---|---|
| [backlog-writer](agentic-project-workflow/agents/backlog-writer.md) | haiku | Write plans, tasks, review results and decisions into the backlog |
| [draft-checker](agentic-project-workflow/agents/draft-checker.md) | haiku | Check the format of draft tasks |
| [draft-critic](agentic-project-workflow/agents/draft-critic.md) | sonnet | Find content errors in draft tasks |
| [task-executor](agentic-project-workflow/agents/task-executor.md) | sonnet by default | Execute one backlog task |
| [task-reviewer](agentic-project-workflow/agents/task-reviewer.md) | sonnet | Grade each acceptance criterion against the diff |
| [conflict-resolver](agentic-project-workflow/agents/conflict-resolver.md) | opus | Resolve disagreements between agents |

## Skills

| Skill | Use |
|---|---|
| [plan-to-backlog](agentic-project-workflow/skills/plan-to-backlog/SKILL.md) | Move an approved `plan.md` and `todo.md` into the backlog |
| [review-workflow](agentic-project-workflow/skills/review-workflow/SKILL.md) | Rules of the plan, execute and review workflow |
| [write-docs](agentic-project-workflow/skills/write-docs/SKILL.md) | Write or restructure documentation |

## Hook

| Hook | Event | Effect |
|---|---|---|
| [suggest_plan_to_backlog](agentic-project-workflow/hooks/suggest_plan_to_backlog.py) | After the `Write` tool ([hooks.json](agentic-project-workflow/hooks/hooks.json)) | When the written file is a `todo.md` next to a `plan.md`, remind Claude to call `plan-to-backlog` |
