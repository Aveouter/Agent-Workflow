# Agent Roster

This file tracks persistent Codex subagent conversations for the SGG research
workflow. Research Lead must check this roster before opening a new subagent.

## Policy

- Prefer one long-lived subagent conversation per role.
- Reuse an active same-role subagent with `send_input` when possible.
- Do not spawn a fresh same-role subagent unless the prior one is closed,
  unrecoverable, abandoned, context-polluted, explicitly replaced by Research
  Lead, or the new task is independent and has a disjoint write scope.
- When replacing a subagent, mark the old entry `abandoned` and write handoff
  notes explaining what the replacement must read.
- Subagents must reconstruct context from files before acting. Required read
  order:
  1. `research/README.md`
  2. `AGENTS.md`
  3. `.codex/workflows/sgg_research.md`
  4. `research/runtime_environment.md`
  5. `research/research_state.yaml`
  6. `research/research_log.md`
  7. `research/findings.md`
  8. the role file under `.codex/agents/`
  9. the role memory file under `research/agent_memory/`
  10. `research/decision.md`
  11. `research/review.md`
  12. the role-specific input and output files

## Active Roster

| Role | Agent ID / Handle | Status | Current Task | Last Input Files | Last Output Files | Handoff Notes |
| --- | --- | --- | --- | --- | --- | --- |
| research_lead | main Codex conversation | active | Supervise EG-PLR v2 method revision after visual evidence novelty review | `AGENTS.md`, `research/README.md`, `research/runtime_environment.md`, `research/idea.md`, `research/hypothesis.md`, `research/experiment_spec.md`, `research/review.md`, `research/decision.md`, `research/implementation_spec.md`, Coding Agent EG-PLR v2 files/tests | `research/implementation_spec.md`, `research/review.md`, `research/decision.md`, `research/agent_roster.md`, `research/results.md`, `outputs/q_vprs/eg_plr/*` | V2 gates are approved and full-train infrastructure artifacts exist, but `research/review.md` records that the current frozen-CLIP visual evidence line is insufficient for a strong visual-verification claim. Current full matrix is not approved as claim-supporting AAAI evidence unless the visual claim is narrowed or stronger relation-breaking/preserving, prior residual, text residual, and visual-ablation evidence is added. The previously discussed external verifier-paper framing is retired by user instruction and must not be used as an active source, baseline, or analogy. New design principle: pursue effective learned/foundation-model relation-conditioned evidence verification and reject rule-engineering as the claim-supporting method; evidence-type rules are diagnostic-only. Core method constraint remains missing-label partial/multi-label recovery plus relation-conditioned evidence gating; semantic/text embeddings are proposal/control only. |
| hypothesis_agent | 019f4649-656a-7931-8605-190678c7b684 | closed_completed | Revised method-v2 hypothesis around evidence-guided partial-label recovery | `AGENTS.md`, `.codex/agents/hypothesis_agent.md`, `research/runtime_environment.md`, `research/agent_roster.md`, `research/decision.md`, `research/review.md`, `research/idea.md` | `research/hypothesis.md` | Produced `EG-PLR-PredCls-VG-001`; demoted semantic/text embedding retrieval to candidate proposal or text-only control and gated probability/calibration language behind a future decision. Resume this ID if hypothesis revisions are needed. |
| experiment_planner | 019f464c-3d8d-7522-b628-e1d3a4c174d2 | closed_completed | Revised method-v2 experiment spec for EG-PLR | `AGENTS.md`, `.codex/agents/experiment_planner.md`, `research/runtime_environment.md`, `research/agent_roster.md`, `research/decision.md`, `research/review.md`, `research/idea.md`, `research/hypothesis.md` | `research/experiment_spec.md` | Produced three-stage EG-PLR experiment design: candidate proposer, relation-conditioned visual verifier, partial-label recovery supervision, with controls for candidate exposure, priors, text, visual ablation, consistency/counterfactual terms, and equal capacity. Resume this ID for experiment-spec revisions. |
| reviewer_agent | 019f4308-9c7b-78b1-b262-a9ffd6206c3f | closed_completed | EG-PLR v2 implementation-gate precheck complete | `AGENTS.md`, `.codex/agents/reviewer_agent.md`, `research/runtime_environment.md`, `research/decision.md`, `research/idea.md`, `research/hypothesis.md`, `research/experiment_spec.md`, `research/implementation_spec.md`, `research/results.md`, `research/analysis.md` | `research/review.md` | Recommended `accept-to-continue-implementation-gate-v2` with zero blocking issues. P2 risks: keep all claim artifacts under `outputs/q_vprs/eg_plr/`, enforce prior-domination diagnostics, limit causal visual-grounding claims if only weak perturbation proxy passes, and treat shared-file safety tests as gate-critical. |
| coding_agent | 019f430e-4293-7f31-9b96-702d6412e67a | closed_completed_second_slice_verified | EG-PLR v2 first and second implementation slices completed and Research Lead verified | `AGENTS.md`, `.codex/agents/coding_agent.md`, `research/runtime_environment.md`, `research/implementation_spec.md`, `research/experiment_spec.md`, `research/review.md`, `research/decision.md` | `tools/analysis/build_eg_plr_candidate_proposals.py`, `tools/analysis/build_eg_plr_visual_evidence.py`, `tools/analysis/export_eg_plr_partial_labels.py`, `tools/analysis/check_eg_plr_protocol.py`, `tools/analysis/collect_eg_plr_artifact_manifest.py`, `tools/analysis/prepare_eg_plr_run_plan.py`, `tools/analysis/build_eg_plr_predicate_band_table.py`, `tools/analysis/build_eg_plr_candidate_coverage.py`, `tools/analysis/build_eg_plr_hidden_proxy_manifest.py`, `tools/analysis/evaluate_eg_plr_hidden_proxy_ranking.py`, `tools/analysis/compute_eg_plr_predicate_band_metrics.py`, `configs/VisualGenome/EGTR_PredCls_ObservedOnly.py`, `configs/VisualGenome/EGTR_PredCls_EGPLR*.py`, `data/dataloaders/partial_label_recovery.py`, `data/dataloaders/coco.py`, `tests/analysis/test_eg_plr_*`, `tests/dataloaders/test_partial_label_recovery_augmentor.py` | First two slices verified by Research Lead tests and agent closed. A later Research Lead audit generated full-train candidate, visual evidence, full/control partial-label, and hidden proxy artifacts; artifact collection and protocol check now pass. Do not train/evaluate until checkpoint/load diagnostics and explicit run approval are complete. |
| experiment_runner | 019f4379-e592-74d0-aa44-9bb458724688 | completed | EG-PLR small-VLM fallback diagnostic completed with BLIP-VQA predictions | `AGENTS.md`, `.codex/agents/experiment_runner.md`, `research/decision.md`, `research/results.md`, `research/idea.md`, `tools/analysis/probe_vlm_relation_teacher_feasibility.py` | `research/results.md`, `research/agent_roster.md`, `outputs/q_vprs/eg_plr/vlm_relation_representation_fallback_prompt_sanity_20260709/`, `outputs/q_vprs/eg_plr/vlm_relation_representation_fallback_diagnostic_20260709/` | Fallback prompt sanity passed with 2 probes. Research Lead nudge allowed BLIP first if simpler/faster, so SmolVLM was not attempted. BLIP-VQA used physical GPU `0` via `CUDA_VISIBLE_DEVICES=2`; `manifest.status=model_completed`, predictions `2`, heatmaps `0`, exit code `0`. Raw responses were `yes` for candidates `on` and `near` on the same `boy`-`arm` relation probe. This only shows small VQA inference feasibility, not relation representation quality, not training/teacher-distillation evidence, not benchmark evidence, and not claim-supporting. |
| result_analyst | main Codex conversation | blocked_pending_completed_metrics_and_revised_ecppl_artifacts | Wait for completed observed-only audit and revised EC-PPL artifacts before interpretation | `research/hypothesis.md`, `research/experiment_spec.md`, `research/results.md`, `research/decision.md`, `research/review.md` | `research/analysis.md` | Earlier failed launches and the interrupted observed-only audit still do not test the hypothesis. Observed-only recovery is running, but EC-PPL/control execution is now methodology-blocked by `outputs/q_vprs/ecppl/methodology_consistency_audit.json`. No EC-PPL effectiveness interpretation is allowed until artifacts are revised and completed metric-bearing runs exist. |

## Recent Handoff Notes

- 2026-07-09, research_lead: recorded the user's heatmap/visual-evidence idea as
  a diagnostic-only grounded VLM relation-representation probe. The path is
  compatible with EG-PLR only as a future-gated diagnostic; it is not approved
  as a training target, benchmark result, or claim-supporting visual verifier.
- 2026-07-09, hypothesis_agent
  `019f4649-656a-7931-8605-190678c7b684`: resumed and added grounded VLM
  relation-representation probing plus occlusion/patch-deletion heatmaps to
  `research/hypothesis.md` as future-gated diagnostics only; later resumed again
  to recenter the hypothesis on a predicate-aware relation evidence verifier
  before evidence-gated partial-label recovery.
- 2026-07-09, experiment_planner
  `019f464c-3d8d-7522-b628-e1d3a4c174d2`: resumed and added a future-gated
  diagnostic protocol to `research/experiment_spec.md`, including pair-marked
  prompts, prompt sensitivity, prior/text residual checks, VLM/verifier
  agreement, and occlusion score-drop localization.
- 2026-07-09, reviewer_agent
  `019f4308-9c7b-78b1-b262-a9ffd6206c3f`: resumed and appended
  `Grounded VLM Teacher Diagnostic Precheck` to `research/review.md`;
  recommendation is `accept-to-continue-diagnostic`, with claim-supporting use
  still blocked until real VLM inference, quantitative heatmaps, residual
  controls, and a separate approval gate exist.
- 2026-07-09, experiment_runner
  `019f4379-e592-74d0-aa44-9bb458724688`: resumed for VLM
  relation-representation feasibility. Qwen2.5-VL timed out during download;
  BLIP-VQA fallback completed with 2 yes/no predictions and no heatmaps. This
  proves only small VQA inference feasibility, not relation representation
  quality or claim evidence. Agent was closed after writing `research/results.md`
  and `research/agent_roster.md`.
- 2026-07-09, hypothesis_agent
  `019f4649-656a-7931-8605-190678c7b684`: resumed for the predicate-aware
  verifier revision. Updated only `research/hypothesis.md`, recentering the
  hypothesis on learned or foundation-assisted predicate-aware relation evidence
  verification before evidence-gated partial-label recovery. Agent was closed.
- 2026-07-09, experiment_planner
  `019f464c-3d8d-7522-b628-e1d3a4c174d2`: resumed for the verifier diagnostic
  experiment gate. Updated only `research/experiment_spec.md`, adding the
  pre-training Predicate-Aware Relation Evidence Verifier Diagnostic Gate.
  Agent was closed.
- 2026-07-09, reviewer_agent
  `019f4308-9c7b-78b1-b262-a9ffd6206c3f`: resumed and appended
  `Predicate-Aware Relation Evidence Verifier Gate Precheck` to
  `research/review.md`; recommendation is
  `accept-to-continue-experiment-gate`, blocking issues `0`.
- 2026-07-09, research_lead: approved the predicate-aware verifier experiment
  gate in `research/decision.md`. Implementation spec revision is required
  before Coding Agent can implement a new verifier. Claim-supporting training
  remains not approved.
- 2026-07-09, reviewer_agent
  `019f4308-9c7b-78b1-b262-a9ffd6206c3f`: resumed and appended
  `Predicate-Aware Verifier Implementation Spec Precheck` to
  `research/review.md`; recommendation is
  `accept-to-continue-implementation-gate`, blocking issues `0`. The review is
  limited to the verifier diagnostic artifact/checker/test slice.
- 2026-07-09, research_lead: approved a narrow Coding Agent implementation gate
  in `research/decision.md` for only
  `tools/analysis/build_eg_plr_verifier_diagnostic_gate.py`,
  `tools/analysis/check_eg_plr_verifier_diagnostic_gate.py`, and
  `tests/analysis/test_eg_plr_verifier_diagnostic_gate.py`. Model code,
  dataloader/config changes, VLM-derived targets, full training, and
  claim-supporting execution remain not approved.
- 2026-07-09, research_lead: user corrected the project direction away from a
  narrow implementation-gate mindset and toward a first-principle AAAI paper
  objective. Updated `research/idea.md`, `research/decision.md`, and
  `research/results.md` to make the active strategy predicate-aware relation
  evidence representation/verifier plus evidence-gated partial-label recovery.
  The narrow checker remains an engineering guardrail only; the next decisive
  action is Stage A verifier method definition and review, not Coding Agent
  execution unless explicitly requested.

## Replacement Log

| Date | Role | Old Agent | New Agent | Reason | Research Lead Approval |
| --- | --- | --- | --- | --- | --- |
| TBD | TBD | TBD | TBD | TBD | TBD |
