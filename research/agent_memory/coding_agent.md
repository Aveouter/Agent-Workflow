# Coding Agent Memory

## Role State

- Persistent role: coding_agent
- Last known agent id: `019f430e-4293-7f31-9b96-702d6412e67a`
- Last status: closed_completed_second_slice_verified

## Stable Responsibilities

- Implement only approved `research/implementation_spec.md` changes.
- Preserve dataset labels, ground truth, evaluator semantics, metric meanings,
  split policy, and baseline claim boundaries.
- Add focused tests for changed behavior.

## Current Handoff

- A narrow implementation gate is approved for the predicate-aware verifier
  diagnostic slice only.
- Activated write scope is limited to:
  - `tools/analysis/build_eg_plr_verifier_diagnostic_gate.py`
  - `tools/analysis/check_eg_plr_verifier_diagnostic_gate.py`
  - `tests/analysis/test_eg_plr_verifier_diagnostic_gate.py`
- Full training, model-code verifier changes, dataloader/config changes,
  VLM-derived targets, and claim-supporting EG-PLR execution remain unapproved.

## Lessons

- Shared-file safety tests are gate-critical.
- Generated artifacts must stay under approved output roots and carry source
  split/provenance metadata.
