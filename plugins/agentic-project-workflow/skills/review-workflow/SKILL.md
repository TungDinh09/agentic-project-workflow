---
name: review-workflow
description: "Rules of the two-approval plan, execute and review workflow on Backlog.md: flow, agent roles and models, milestone and task fields, backlog collections, review by risk, verification. Use when moving a plan into the backlog, drafting, checking, executing or reviewing backlog tasks, or when you need to know what the user must read."
---

# Review workflow

## Overview

The user approves twice: the intent (`plan.md`, `todo.md`) and the result (the milestone's tasks). Machines do the checking between the two approvals: `agentic-project-workflow:draft-checker`, `agentic-project-workflow:draft-critic`, lint, and `agentic-project-workflow:task-reviewer`.

## Glossary

- **AC**: acceptance criteria. Each AC comes with a command that checks it.
- **`agentic-project-workflow:draft-checker`**: the agent that checks the format of a draft.
- **`agentic-project-workflow:draft-critic`**: the agent that looks for content errors in a draft before execution.
- **`agentic-project-workflow:task-reviewer`**: an agent that runs in a fresh context and receives only the task, the AC and the diff.
- **worktree**: a separate git checkout, apart from `main`.

## Constraints

- Use only Claude Code. The workflow chooses the model.
- Agents do not merge into `main`. `auto_commit: false`.
- Put a plan into the backlog only when the user says "put it into the backlog".
- A checkbox only means "done".
- Work from the overview down to execution.
- Verify with `python -m scripts.lint` and the result of `agentic-project-workflow:task-reviewer`.

## Flow

```mermaid
flowchart TD
    O1["Opus: plan.md + todo.md in _tmp/plan-name"] --> U1(["User approval 1: read, edit, say put it into the backlog"]):::human
    U1 --> K["Haiku: plan.md into a document, create the milestone"]
    K --> O2["Opus: create drafts from todo.md, delete todo.md"]
    O2 --> L["Haiku: agentic-project-workflow:draft-checker"]:::auto
    L -- FAIL --> O2
    L -- PASS --> C["Sonnet: agentic-project-workflow:draft-critic, reads decisions"]
    C -- FIX --> O2
    C -- CONFLICT --> OX["Opus: agentic-project-workflow:conflict-resolver"]
    OX --> O2
    C -- PASS --> P["Haiku: promote drafts to tasks, attach the milestone"]
    P --> E["Executor chosen by model and type labels, stops at checkpoints"]
    E --> S["Lint"]:::auto
    S -- FAIL --> E
    S -- PASS --> V["Sonnet: agentic-project-workflow:task-reviewer"]
    V -- departure --> OX
    V -- PASS --> R["Haiku: record results in the task"]
    R --> U2(["User approval 2: read the tasks, merge"]):::human
    U2 --> D["Haiku: close tasks, record decisions, archive"]
    classDef human fill:#ffd,stroke:#a80
    classDef auto fill:#dfd,stroke:#080
```

## Roles

The main session runs `opusplan`: Opus in plan mode, Sonnet while coordinating.

| Subagent | Model | Job |
|---|---|---|
| `agentic-project-workflow:draft-checker` | haiku | Check draft format |
| `agentic-project-workflow:draft-critic` | sonnet | Check scope, AC, overlap |
| `agentic-project-workflow:task-executor` | sonnet or haiku | Do one task |
| `agentic-project-workflow:task-reviewer` | sonnet | Grade the AC on the diff |
| `agentic-project-workflow:backlog-writer` | haiku | Write the backlog, results, decisions |
| `agentic-project-workflow:conflict-resolver` | opus | Arbitrate conflicts |

- Call `agentic-project-workflow:task-executor` with the model from the task's `model:` label.
- After Haiku fails twice, switch to Sonnet.
- After Sonnet fails twice, call `agentic-project-workflow:conflict-resolver`.
- `agentic-project-workflow:conflict-resolver` returns a decision or an A/B question. `agentic-project-workflow:backlog-writer` records it in the task notes.
- `agentic-project-workflow:task-reviewer` receives only the task IDs and the worktree path.

## Milestone

1 plan = 1 milestone = 1 worktree. The number of tasks is not limited.

| From the `planning-and-task-breakdown` skill | Into the backlog |
|---|---|
| `plan.md` | a document with the full text |
| The plan's goal | a milestone with a short description and a link to the document |
| Each task in `todo.md` | one task attached to the milestone |
| Acceptance criteria, Verification | `acceptanceCriteria` |
| Files likely touched | `modifiedFiles` |
| Dependencies | `dependencies` |
| Type | the `type:` label |

- The main session creates the worktree `.claude/worktrees/<name>`.
- Delete `todo.md` after creating the tasks, so that each task has a single source.
- Stop at each checkpoint in `plan.md`. The user reads the diff before work continues.
- Merge once, when the milestone is finished.
- A milestone name describes the work, for example `move-q-and-a-to-docs`.

## Task

| Field | Rule |
|---|---|
| Goal | One sentence, in the description |
| Out of scope | In the description |
| `documentation` | 1 to 3 input files |
| `modifiedFiles` | Files that may be edited |
| `acceptanceCriteria` | Each line in the form "rule — command" |
| `dependencies` | Tasks that must finish first |
| `labels` | `risk:low\|med\|high`, `model:haiku\|sonnet`, `type:docs\|code\|test` |

- Definition of Done: lint exits 0, every touched file is in `modifiedFiles`, and `agentic-project-workflow:task-reviewer` reports every AC as passing.
- Closing a task: `agentic-project-workflow:backlog-writer` checks off the AC and Definition of Done according to the result of `agentic-project-workflow:task-reviewer`. It sets `Done` after the user has merged.
- `agentic-project-workflow:draft-checker` checks that all fields are present, each AC has a command, all labels are present, and the draft traces back to a task in `plan.md`.
- The skills for each `type:` are listed in the `Task type` section of `CLAUDE.md`.

## Backlog

| Collection | Content | Written by |
|---|---|---|
| drafts | Tasks waiting for `agentic-project-workflow:draft-checker` and `agentic-project-workflow:draft-critic` | Opus creates, Haiku fixes format |
| tasks | Passed drafts, with review results | Haiku |
| milestones | One milestone per plan | Haiku |
| docs | `plan.md` | Haiku |
| decisions | Statements the user has settled | Haiku |
| archive | Finished milestones and drafts | Haiku |

## Review

The user reads the result on the task itself: the checked AC and the notes from `agentic-project-workflow:task-reviewer`.

| Risk | The user reads |
|---|---|
| low | The tasks' AC |
| med | AC and notes |
| high | AC, notes and the whole diff |

Read the whole diff when any of these holds:

- `risk:high`: the change touches `CLAUDE.md`, touches decisions, or deletes a file.
- `agentic-project-workflow:task-reviewer` reports a failed AC, an out-of-scope change, or a departure from a decision.
- An arbitration was needed in the milestone.
- The diff touches a file outside `modifiedFiles`.

When the user has settled an open question in the notes, it is recorded as a decision.

## Verification

- `task_list(milestone=<name>)` returns every task of `plan.md`, each with `risk:`, `model:`, `type:` and `modifiedFiles`.
- Each task has the results of `agentic-project-workflow:draft-checker`, `agentic-project-workflow:draft-critic` and `agentic-project-workflow:task-reviewer` in its notes.
- `git status --porcelain --untracked-files=all` and `git diff --name-only main` stay within the union of the milestone's `modifiedFiles`.
