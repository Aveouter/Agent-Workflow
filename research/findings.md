# Findings

This file is the long-horizon synthesis memory for the OpenSGG SGG research
workflow. It should be updated after every outer-loop reflection, completed
diagnostic, failed run, or reviewed experiment batch.

## Current Understanding

- The project is targeting AAAI-style Scene Graph Generation evidence, not a
  pipeline demonstration.
- The active line is EG-PLR: evidence-guided partial-label recovery for
  Visual Genome predicate incompleteness.
- The current design principle is predicate-aware relation evidence
  verification before evidence-gated partial-label recovery.
- The current claim boundary is project-internal PredCls evidence. Official
  external-method reproduction, SGCls/SGDet claims, and open-vocabulary claims
  are not approved.
- The previously discussed external verifier-paper framing is retired by user
  instruction and must not be reused as an active source, baseline, or analogy.
- `research/decision.md` is the only authoritative gate record.
- `research/runtime_environment.md` is the shared environment and hardware
  context for all agents.

## Patterns and Insights

- SGG long-tail claims require separating overall recall behavior from
  head/body/tail predicate behavior.
- Hidden-positive or proxy diagnostics are useful, but they cannot replace
  official VG PredCls mR/R evidence.
- Visual evidence claims are fragile unless controls separate relation evidence
  from object-pair priors, text similarity, capacity, and prompt artifacts.
- Effective learned or foundation-assisted relation-conditioned evidence is
  preferred over rule-engineered evidence-type logic. Rules may remain
  diagnostic only.

## Lessons and Constraints

- Do not let ideas enter code before hypothesis, experiment, reviewer precheck,
  and implementation gates are explicit.
- Do not use smoke-only, random-init, no-checkpoint, all-zero, or
  protocol-mismatched runs as claim evidence.
- Do not change VG labels, ground truth, evaluator semantics, metric meanings,
  split policy, or failure filters to make an experiment work.
- Do not treat `research/workflow_state.json` as authoritative; it is legacy
  diagnostic state only.

## Open Questions

- What implementation-spec changes are needed before the implementation gate
  can be reviewed again?
- Which predicate-aware verifier design can support the claim without
  collapsing into rule engineering, object-pair prior recovery, or text-only
  smoothing?
- What minimum diagnostic evidence is required before benchmark-scale training
  is worth the compute?

## Paper Backbone Draft

TBD. After enough gated evidence exists, this section should read like the
skeleton of an AAAI paper abstract and contribution list.
