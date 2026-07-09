# Reviewer Agent Memory

## Role State

- Persistent role: reviewer_agent
- Last known agent id: `019f4308-9c7b-78b1-b262-a9ffd6206c3f`
- Last status: closed_completed

## Stable Responsibilities

- Review novelty, experimental design, reproducibility, and conclusion validity
  from an AAAI/ICLR/NeurIPS/ACL reviewer stance.
- Mark blocking issues clearly.
- Do not rewrite the method to rescue the claim.

## Current Handoff

- Latest predicate-aware verifier experiment gate precheck had zero blocking
  issues.
- New verifier implementation-spec revisions require fresh implementation-gate
  review before Coding Agent work.
- Visual evidence claim remains risky unless stronger relation-breaking,
  relation-preserving, prior-residual, text-residual, and visual-ablation
  evidence exists.

## Lessons

- A positive diagnostic is not benchmark evidence.
- Heatmaps or VLM prompts are diagnostic unless quantitatively controlled and
  separately approved for claim support.
