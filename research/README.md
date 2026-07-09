# Codex Research Workspace

This directory is the active Codex-managed research workspace.

## Current Stage

The hypothesis gate and experiment gate are approved. `research/decision.md`
also approves a narrow implementation gate for the predicate-aware verifier
diagnostic slice only. This does not approve full training, model-code verifier
changes, dataloader/config changes, VLM-derived targets, or claim-supporting
EG-PLR execution.

`research/decision.md` is the authoritative workflow state. Do not use
`research/workflow_state.json` or script output to override it.

## Read Order

1. `docs/CODEX_PROJECT_STATUS.md`
2. `AGENTS.md`
3. `.codex/workflows/sgg_research.md`
4. `research/agent_roster.md`
5. `research/runtime_environment.md`
6. `research/research_state.yaml`
7. `research/research_log.md`
8. `research/findings.md`
9. the active role memory under `research/agent_memory/`
10. `research/idea.md`
11. `research/hypothesis.md`
12. `research/experiment_spec.md`
13. `research/review.md`
14. `research/decision.md`

## File Roles

| File | Role |
|---|---|
| `idea.md` | Research motivation and proposed innovation. |
| `hypothesis.md` | Falsifiable hypothesis, metrics, effect size, and rejection rules. |
| `experiment_spec.md` | Approved experiment design and diagnostic gates. |
| `implementation_spec.md` | Code-change contract; narrow verifier diagnostic slice is approved. |
| `results.md` | Run and diagnostic records; not all entries are claim evidence. |
| `analysis.md` | Result interpretation template. |
| `review.md` | Reviewer precheck and blocking issues. |
| `decision.md` | Research Lead gate decision and next owner. |
| `agent_roster.md` | Persistent subagent roster and handoff notes. |
| `runtime_environment.md` | Shared conda, Python, CUDA, GPU, CPU, and memory context. |
| `research_state.yaml` | Central research state and active loop status. |
| `research_log.md` | Chronological research decision timeline. |
| `findings.md` | Long-horizon synthesis memory and paper backbone. |
| `agent_memory/` | Per-role persistent memory. |
| `experiments/` | Per-experiment protocols, manifests, and analysis notes. |
| `literature/` | Paper notes and survey synthesis. |
| `to_human/` | Progress reports for human review. |
| `workflow_state.json` | Legacy diagnostic state; not authoritative for gates. |

## Hard Rules

- Do not implement research code outside the scope approved in
  `research/decision.md`.
- Do not spawn a fresh same-role Codex subagent when an active same-role
  subagent can be resumed. Check `research/agent_roster.md` first.
- Do not plan, run, analyze, or review experiments without reading
  `research/runtime_environment.md`.
- Do not resume or replace a subagent without reading its memory file under
  `research/agent_memory/`.
- Do not change dataset labels, ground truth, evaluator semantics, or metric
  definitions.
- Do not treat smoke-only, random-init, no-checkpoint, protocol-mismatched, or
  all-zero results as reproduction evidence.
- If a document here conflicts with `AGENTS.md` or `reproduction/`, the stricter
  rule wins.
