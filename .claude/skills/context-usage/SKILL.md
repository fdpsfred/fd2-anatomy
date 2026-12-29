---
name: context-usage
description: Show the current Claude Code session's context window usage by reading the session's JSONL transcript. Use when the user asks about context usage, tokens remaining, or how full the context window is.
allowed-tools: Bash(python *)
---

## Session context window usage

!`MAX=1000000 python "${CLAUDE_SKILL_DIR}/check_usage.py" "${CLAUDE_SESSION_ID}"`

Above is the current session's context window usage parsed from the transcript file. Report it to the user as:

- Total context tokens (the sum that fills the window)
- Percentage of the max context used
- Breakdown: input / cache read / cache creation

The percentage is relative to the `MAX` value set in the command above. If the session's model has a different context window, recompute it from the total.

The script reads the last main-session reply in the transcript, so inside a subagent it reports the main session, not the subagent.
