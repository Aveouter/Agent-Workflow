# Research Log

This is the chronological decision timeline for the OpenSGG AAAI SGG research
workflow. It records what changed, why, who owned it, and what the next gated
action is. It is not a results table; use `research/results.md` for run outputs.

## 2026-07-09

### Autoresearch-Inspired Workflow Hardening

- Added central research state in `research/research_state.yaml`.
- Added long-horizon synthesis memory in `research/findings.md`.
- Added per-agent memory directory under `research/agent_memory/`.
- Preserved OpenSGG reproduction and gate constraints: autonomous loops do not
  override `research/decision.md`.

Next action: complete implementation-spec revision and request implementation
gate review before any new Coding Agent work.

### State Sync After Decision Review

- Synced `research/research_state.yaml` and role memory with the current
  `research/decision.md`.
- Current implementation permission is narrow: Coding Agent may work only on
  the predicate-aware verifier diagnostic slice listed in `research/decision.md`.
- Full training, model-code verifier changes, dataloader/config changes,
  VLM-derived targets, and claim-supporting EG-PLR execution remain unapproved.
