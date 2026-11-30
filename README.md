# agentic-project-workflow

A project management and agent workflow for Claude Code, built around [Backlog.md](https://github.com/MrLesk/Backlog.md). The user approves twice, the plan and the result, and agents check the work in between.

This repository holds a plugin marketplace and the template files that you copy into your project.

## Structure

| Path | Contents |
|---|---|
| [.claude-plugin/](.claude-plugin/marketplace.json) | Marketplace manifest |
| [plugins/](plugins/README.md) | The plugin: agents, skills and hook |
| [docs/](docs/01-setup-guide.md) | Documentation |
| [CLAUDE.md](CLAUDE.md) | Template: project instructions |
| [backlog/](backlog/config.yml) | Template: Backlog.md configuration |
| [scripts/](scripts/README.md) | Template: lint and tests |

## Setup

Follow [Set up the workflow in a project](docs/01-setup-guide.md).

## Next

- [Plugin contents](plugins/README.md): what each agent, skill and hook does.
- [Review workflow](plugins/agentic-project-workflow/skills/review-workflow/SKILL.md): the flow from plan to merge.

## License

[MIT](LICENSE)
