# Agent-Workflow

Codex-oriented multi-agent research workflow for AAAI-style Scene Graph
Generation research.

This repository contains the project-level agent system extracted from
OpenSGG. It is designed to turn SGG ideas into gated, falsifiable, reproducible
experiments before implementation.

## What Is Included

- `AGENTS.md`: repository-wide guardrails and SGG research workflow rules.
- `.codex/agents/`: role definitions for Research Lead, Hypothesis Agent,
  Experiment Planner, Coding Agent, Experiment Runner, Result Analyst, and
  Reviewer Agent.
- `.codex/workflows/`: persistent subagent workflow instructions.
- `.codex/skills/sgg-research-orchestrator/`: project skill adapted from an
  autoresearch two-loop architecture.
- `research/`: active research state, decision records, agent memory,
  templates, runtime environment, findings, and handoff logs.
- `tools/research/` and `tests/research/`: legacy diagnostic helper and tests.

## Core Rule

`research/decision.md` is the only authoritative gate record.

Ideas must pass:

```text
idea
-> hypothesis
-> experiment spec
-> reviewer precheck
-> implementation spec
-> implementation gate
-> code/run
-> results
-> analysis
-> review
-> decision
```

No agent may write model code unless the current decision explicitly approves
the scope.

## Current Scope

The current decision approves only a narrow predicate-aware verifier diagnostic
slice. Full training, model-code verifier changes, dataloader/config changes,
VLM-derived targets, and claim-supporting EG-PLR execution remain unapproved.

## Usage

Start by reading:

1. `AGENTS.md`
2. `research/README.md`
3. `.codex/skills/sgg-research-orchestrator/SKILL.md`
4. `research/decision.md`
5. `research/agent_roster.md`
6. the active role memory under `research/agent_memory/`

Then continue the role indicated by `research/decision.md`.
