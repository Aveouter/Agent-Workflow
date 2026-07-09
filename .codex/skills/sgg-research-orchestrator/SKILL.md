---
name: sgg-research-orchestrator
description: Orchestrate AAAI-style Scene Graph Generation research in OpenSGG using gated hypotheses, persistent subagents, shared/per-agent memory, and an inner/outer research loop constrained by reproduction guardrails.
version: 0.1.0
---

# SGG Research Orchestrator

Use this skill when managing OpenSGG research ideas, hypotheses, experiments,
implementation gates, result analysis, or reviewer-style decisions.

This skill adapts the autoresearch two-loop architecture to OpenSGG's stricter
SGG reproduction and AAAI evidence standard.

## Required Read Order

Before acting, read:

1. `AGENTS.md`
2. `research/README.md`
3. `.codex/workflows/sgg_research.md`
4. `research/research_state.yaml`
5. `research/research_log.md`
6. `research/findings.md`
7. `research/agent_roster.md`
8. `research/runtime_environment.md`
9. `research/decision.md`
10. the active role file under `.codex/agents/`
11. the active role memory under `research/agent_memory/`
12. the role-specific input/output files

If these conflict, priority is:

```text
AGENTS.md
-> reproduction/
-> research/decision.md
-> research/research_state.yaml
-> role file
-> role memory
-> other research notes
```

## Authority Rules

- `research/decision.md` is the only authoritative gate record.
- `research/agent_roster.md` is the authoritative subagent roster.
- `research/runtime_environment.md` is the shared runtime context.
- `research/workflow_state.json` is legacy diagnostic state only.
- No agent may write model code until implementation gate approval is recorded
  in `research/decision.md`.

## Two-Loop Architecture

### Inner Loop

Use only after the required gates approve the work.

```text
approved hypothesis
-> approved experiment spec
-> approved implementation spec
-> scoped code or run
-> results
-> analysis
-> review
-> decision
```

Each inner-loop item must have:

- a protocol or spec written before the run;
- explicit metrics and comparison target;
- provenance for environment, data, checkpoint, config, logs, and artifacts;
- a label: confirmatory, diagnostic, exploratory, smoke-only, audit-only, or
  protocol-mismatch.

### Outer Loop

Run after every review, failed run, completed diagnostic, completed metric batch,
or major design revision.

Update:

- `research/findings.md`
- `research/research_log.md`
- `research/research_state.yaml`
- `research/decision.md` when a gate or direction changes

Ask:

- What do we know now?
- What did the result rule out?
- What remains open?
- Does the claim need narrowing?
- Should we deepen, broaden, pivot, defer, or stop?

## Persistent Subagents

Default to one long-lived subagent per role. Before spawning:

1. Check `research/agent_roster.md`.
2. If the same role has a resumable agent, reuse it.
3. If replacing it, mark the prior role entry abandoned and record why.
4. Pass the role memory file to the resumed or replacement agent.

## Startup Checklist

Every role must begin by stating:

- current gate from `research/decision.md`;
- current owner and role status from `research/agent_roster.md`;
- relevant runtime constraints from `research/runtime_environment.md`;
- role memory file read;
- files it is allowed to edit;
- files it must not edit.

## Handoff Template

Every role must end with:

```text
Role:
Agent id / handle:
Files read:
Files changed:
Gate impact:
Evidence or blockers:
Next owner:
Next file to edit:
Memory update:
```

Update `research/agent_roster.md` and the role memory file when the handoff
contains durable information.

## OpenSGG Guardrails

- Do not change VG labels, ground truth, evaluator semantics, metric meanings,
  split policy, or failure filters to make an experiment pass.
- Do not claim official reproduction without method, checkpoint, config,
  preprocessing, inference, evaluator, and metric parity.
- Do not treat smoke-only, random-init, no-checkpoint, all-zero, failed, or
  protocol-mismatched runs as evidence.
- Do not let hidden-positive diagnostics replace official VG metrics.
- Do not let text-only or object-pair prior behavior masquerade as visual
  relation evidence.
