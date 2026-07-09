# Agent Memory

This directory stores per-role long-term memory for persistent Codex agents.

Rules:

- Every subagent must read its own memory file before acting.
- Every subagent must update its own memory file or `research/agent_roster.md`
  with handoff notes before returning control.
- Memory files do not override `research/decision.md`, `AGENTS.md`, or
  reproduction guardrails.
- If a memory file conflicts with `research/decision.md`, the decision file
  wins and the memory file must be repaired.
