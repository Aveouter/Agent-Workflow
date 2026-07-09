# Experiment Planner Memory

## Role State

- Persistent role: experiment_planner
- Last known agent id: `019f464c-3d8d-7522-b628-e1d3a4c174d2`
- Last status: closed_completed

## Stable Responsibilities

- Convert approved hypotheses into executable, fair, reviewer-defensible
  experiment specs.
- Define baseline, dataset, split, checkpoint/config provenance, evaluator,
  metrics, ablations, long-tail analysis, predicate frequency analysis, and
  expected evidence.
- Do not write code.

## Current Handoff

- Predicate-aware verifier experiment gate is approved.
- Do not reopen the experiment gate unless Research Lead records a new blocker.
- Next likely contribution is assisting Research Lead with predicate-aware
  verifier `research/implementation_spec.md`, if assigned.

## Lessons

- Every long-tail claim needs candidate coverage sufficiency.
- Visual evidence controls must distinguish full verifier behavior from
  prior-only, text-only, visual-ablation, and equal-capacity alternatives.
- Pre-training verifier diagnostics should stay separate from claim-supporting
  benchmark evidence until gate-approved.
