"""PostToolUse hook: right after `todo.md` is written, remind the agent to offer the backlog.

This file exists so that suggesting the `plan-to-backlog` skill does not depend on the agent
remembering to do it.
"""
import json
import sys
from pathlib import Path

MESSAGE = (
    "A plan was just written: {plan} and {todo}. "
    "When the planning step is finished, invoke the agentic-project-workflow:plan-to-backlog skill, "
    "which asks the user whether to put this plan into the backlog and execute it."
)


def reminder_for(payload: dict) -> str | None:
    """Return the reminder when the written file is a `todo.md` next to a `plan.md`.

    Examples:
        >>> reminder_for({"tool_input": {"file_path": "docs/readme.md"}}) is None
        True
    """
    path = Path(payload.get("tool_input", {}).get("file_path", ""))
    if path.name != "todo.md":
        return None
    plan = path.with_name("plan.md")
    if not plan.is_file():
        return None
    return MESSAGE.format(plan=plan.as_posix(), todo=path.as_posix())


def main() -> None:
    """Read the hook JSON from stdin and print the reminder, if any."""
    # Read bytes because the Windows console is not UTF-8 by default.
    message = reminder_for(json.loads(sys.stdin.buffer.read()))
    if message:
        output = {"hookEventName": "PostToolUse", "additionalContext": message}
        print(json.dumps({"hookSpecificOutput": output}))


if __name__ == "__main__":
    main()
