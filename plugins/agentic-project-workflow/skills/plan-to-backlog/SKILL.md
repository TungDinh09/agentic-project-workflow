---
name: plan-to-backlog
description: "Move an approved plan.md and todo.md into the backlog and optionally execute it. Use right after a planning skill has written plan.md and todo.md, to ask the user whether to proceed, and when the user says to put the plan into the backlog."
---

# Plan to backlog

Run this in the main session, because it starts subagents. The full flow and field rules live in the `agentic-project-workflow:review-workflow` skill. Load it with the `Skill` tool first.

## 1. Locate the plan

Find `plan.md` and `todo.md` in `_tmp/<plan-name>/`. Use the pair just written. If either is missing or you cannot tell which pair is meant, ask.

## 2. Ask

Ask the user once, with `AskUserQuestion`, and name the plan and its task count:

- **Backlog only**: create the milestone and tasks, then stop.
- **Backlog and execute**: continue to execution.
- **Not yet**: stop and change nothing. The user wants to read or edit the plan.

Only an explicit choice of one of the first two counts as "put it into the backlog". If the user already said it in their own words, skip the question for that part.

## 3. Fill the backlog

1. `agentic-project-workflow:backlog-writer`: receive the plan. Pass the plan path and say which choice the user made.
2. Create one draft (status `Draft`) per task in `todo.md`, with the fields in `agentic-project-workflow:review-workflow`:
   - `description`: a one-sentence goal and an "Out of scope" section taken from the plan. Keep the heading `Out of scope` in English. Before that heading, add the line `Plan task: <number>` with the task's number in `plan.md`.
   - `acceptanceCriteria`: each "rule — `command`". Do not run the commands here: `agentic-project-workflow:draft-critic` does.
   - `documentation` (1 to 3 files), `modifiedFiles`, `dependencies`.
   - Labels: `type:` from the task's `Type`. `risk:` from the review rules in `agentic-project-workflow:review-workflow`. `model:haiku` for mechanical edits, otherwise `model:sonnet`.
3. Run `python "${CLAUDE_PLUGIN_ROOT}/skills/plan-to-backlog/check_drafts.py" <draft IDs> --plan <path to plan.md>` from the folder that holds `backlog/`, and fix every `FAIL`. If that path does not resolve to a file, use `check_drafts.py` in the base directory of this skill. Then call `agentic-project-workflow:draft-critic`. Fix what it reports and run both again. After two failed rounds, or on `CONFLICT`, call `agentic-project-workflow:conflict-resolver`.
4. `agentic-project-workflow:backlog-writer`: promote each draft that has `PASS` from both. Pass it both results.
5. Delete `todo.md` once every one of its tasks exists in the backlog.

Report the milestone and task IDs. Stop here if the user chose backlog only.

## 4. Execute

1. Create the milestone's worktree under `.claude/worktrees/`.
2. For each task in dependency order: `agentic-project-workflow:task-executor` with the model from its `model:` label.
3. At each checkpoint in `plan.md`, and after the last task: call `agentic-project-workflow:task-reviewer` with task IDs and the worktree path only. At a checkpoint, grade the tasks done since the previous one and name the earlier ones as already graded. The call after the last task works the same way. Then have `agentic-project-workflow:backlog-writer` record the results. Stop and let the user read before continuing.

Never commit or merge unless the user asks.
