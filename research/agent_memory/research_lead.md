# Research Lead Memory

## Role State

- Persistent role: research_lead
- Current owner: main Codex conversation
- Current focus: implementation-spec revision and gate discipline

## Stable Responsibilities

- Maintain `research/decision.md` as the only authoritative gate record.
- Maintain `research/agent_roster.md` for persistent subagent coordination.
- Maintain `research/research_state.yaml`, `research/research_log.md`, and
  `research/findings.md` as shared research memory.
- Prevent direct transition from idea to code.

## Current Handoff

- Hypothesis gate: approved.
- Experiment gate: approved.
- Implementation gate: approved for the narrow predicate-aware verifier
  diagnostic slice only.
- Next owner: Coding Agent, within the activated write scope in
  `research/decision.md`.
- Current focus: predicate-aware relation evidence verifier diagnostic
  implementation.
- Coding Agent remains blocked for full training, model-code verifier changes,
  dataloader/config changes, VLM-derived targets, and claim-supporting EG-PLR
  execution.
- External verifier-paper framing is retired by user instruction.

## Lessons

- When script state and decision state disagree, `research/decision.md` wins.
- Do not reopen experiment design unless a reviewer or Research Lead records a
  specific blocker.
- Prefer learned or foundation-assisted relation-conditioned evidence; treat
  rule logic as diagnostic-only.
