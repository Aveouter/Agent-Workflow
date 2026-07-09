# SGG Research Workflow

Use this workflow for AAAI-style Scene Graph Generation research in OpenSGG.

## Authority

`research/decision.md` is the only authoritative gate record.
`research/agent_roster.md` is the authoritative persistent-subagent roster.

`tools/research/sgg_workflow.py` and `research/workflow_state.json` are legacy
diagnostic helpers only. Do not use them to override a Research Lead decision.

## Execution Loop

1. Read `research/decision.md` to identify the current gate and next owner.
2. Read `research/runtime_environment.md` so all environment-sensitive planning
   uses the shared conda, Python, CUDA, GPU, CPU, and memory context.
3. Read `research/research_state.yaml`, `research/research_log.md`, and
   `research/findings.md` to reconstruct project memory.
4. Read `research/agent_roster.md` to identify active role conversations.
5. Read the relevant file under `research/agent_memory/`.
6. Check `research/agent_roster.md` for an active subagent with the next role.
7. If the role already has an active subagent, continue that conversation
   instead of spawning a new one.
8. If no active same-role subagent exists, spawn one and record it in
   `research/agent_roster.md`.
9. Execute the role task from `.codex/agents/<role>.md`.
10. Start with the startup checklist from
    `.codex/skills/sgg-research-orchestrator/SKILL.md`.
11. Update the target research file.
12. End with the handoff template from the project skill.
13. Update `research/agent_roster.md`, the role memory file, and when durable
    learning occurred, `research/findings.md` and `research/research_log.md`.
14. If the next step is a gate, Research Lead updates `research/decision.md`.
15. Repeat until final decision.

## Persistent Subagents

Default behavior is one long-lived subagent conversation per role:

- `hypothesis_agent`
- `experiment_planner`
- `reviewer_agent`
- `coding_agent`
- `experiment_runner`
- `result_analyst`

Do not spawn a fresh same-role subagent when an active one can be resumed. Use
the existing role conversation so it retains local task history.

Spawn a replacement only when the existing subagent is closed, unrecoverable,
context-polluted, explicitly abandoned by Research Lead, or when the new task is
an independent parallel task with a disjoint write scope.

The persistent roster is:

```text
research/agent_roster.md
```

Every subagent handoff should update the roster before returning control to
Research Lead.

## Research Memory

The workflow uses the following persistent memory layers:

- `research/research_state.yaml`: central current state.
- `research/research_log.md`: chronological decision log.
- `research/findings.md`: outer-loop synthesis and paper-backbone memory.
- `research/agent_memory/`: per-role memory.

Agents must update these files when they learn something durable, not only when
they produce code or metrics.

## Hard Rules

- Do not run Coding Agent unless implementation gate is approved.
- Do not plan, run, analyze, or review experiments without reading
  `research/runtime_environment.md`.
- Do not treat smoke-only, no-checkpoint, random-init, protocol-mismatched, or
  all-zero results as reproduction evidence.
- Do not change labels, ground truth, evaluator semantics, or metric meanings to
  make an experiment pass.
- If the experiment cannot test the hypothesis, revise `research/hypothesis.md`
  or `research/experiment_spec.md`.
