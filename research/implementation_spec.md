# Implementation Spec

## Linked Experiment

`research/experiment_spec.md`, experiment ID `EG-PLR-PredCls-VG-001`.

## Status

- Strategic note: this spec records a narrow engineering guardrail, not the
  first-principle paper objective. The active research strategy is governed by
  `research/decision.md` section `First-Principle AAAI Research Objective Reset`:
  design a strong predicate-aware relation evidence representation/verifier
  before using any diagnostic or full-training result as claim-supporting
  evidence.
- Spec status: revised draft for predicate-aware relation evidence verifier
  diagnostic implementation planning.
- Hypothesis gate: predicate-aware verifier hypothesis approved in
  `research/decision.md`.
- Experiment gate: predicate-aware verifier diagnostic experiment gate approved
  in `research/decision.md`.
- Implementation gate for the new verifier diagnostic: approved only for the
  narrow diagnostic slice listed in `research/decision.md`.
- Coding Agent status: approved only for the activated write scope below.
- Activated write scope:
  - `tools/analysis/build_eg_plr_verifier_diagnostic_gate.py`
  - `tools/analysis/check_eg_plr_verifier_diagnostic_gate.py`
  - `tests/analysis/test_eg_plr_verifier_diagnostic_gate.py`
- Training and evaluation: still blocked; this approval does not authorize full
  EG-PLR matrix execution, benchmark training, VLM-derived targets, model-code
  verifier changes, dataloader/config changes, or claim-supporting runs.

This file keeps the earlier EG-PLR v2 implementation contract as historical
context, but the current active revision is the predicate-aware verifier
diagnostic gate. Previous EC-PPL artifacts, old EG-PLR artifacts, configs, and
protocol checks are not claim-supporting evidence for the revised visual
evidence claim unless v2 scripts explicitly regenerate and validate them under
this updated contract.

## Stage A Method Candidate

The current first-principle method candidate is `PARE-V`, a predicate-query
relation evidence verifier defined in `research/idea.md` and
`research/experiment_spec.md`. Implementation is not approved by this section.
Before Coding Agent writes model or training code for it, Research Lead must
approve a separate implementation gate that covers:

- feature source: EGTR decoder relation tokens, PE-Net/FPN ROI-union features,
  or another explicit train-safe visual token source;
- verifier module architecture: candidate-conditioned cross-attention or an
  equivalent role-aware token-interaction module;
- verifier training objective: positive observed predicate examples,
  relation-breaking margin loss, and relation-preserving stability loss;
- explicit rule that unobserved candidate predicates for the same relation
  instance are unlabeled, not hard negatives for verifier training;
- full diagnostic and control artifacts required by the experiment spec.

## Implementation Objective

Implement the infrastructure needed to execute
`EG-PLR-PredCls-VG-001` without changing Visual Genome labels, ground truth,
train/val/test split semantics, evaluator behavior, metric definitions, or
failure filtering.

The implementation must support the three approved EG-PLR stages:

1. candidate proposer: high-recall unobserved predicate candidates for each
   train relation instance;
2. visual relation verifier: relation-conditioned evidence score `e_vr` for
   each candidate using subject/object/union or relation-context visual
   evidence;
3. partial-label recovery supervision: `soft_target = e_vr` and
   `negative_weight = 1 - e_vr` injected only in train supervision.

Semantic/text embedding retrieval may be implemented only as candidate
proposal or text-only control. It must not be used as final evidence in the
full EG-PLR condition.

No probability, learned posterior, calibrated posterior, or `P(q is reliable)`
claim is authorized by this implementation spec. Calibration metrics remain
future-gated diagnostics.

The next implementation slice, if later approved, is not full training. It is
the pre-training verifier diagnostic gate from `research/experiment_spec.md`:

```text
predicate-aware relation evidence verifier diagnostic
  -> factual / relation-breaking / relation-preserving / wrong-box controls
  -> pass/fail verifier report
```

Only after this gate passes may downstream full PredCls matrix results be
interpreted as evidence that visual relation facts filter missing predicates. If
the gate fails, later training can test partial-label pipeline behavior only.

## Required Conditions

The implementation must make these conditions executable under the same
checkpoint, dataset, preprocessing, training budget, seed set, evaluator, and
checkpoint-selection policy:

1. `observed_only`
2. `eg_plr`
3. `candidate_negative`
4. `prior_only`
5. `text_only`
6. `visual_ablation`
7. `no_counterfactual_or_consistency`, only if the full verifier implements
   perturbation/consistency terms as training-time evidence
8. `equal_capacity_observed_only`, only if EG-PLR adds any trainable verifier,
   adapter, projection, or evidence head

If the first approved implementation uses only frozen/offline evidence scores
and no new trainable verifier capacity, the equal-capacity condition must be
recorded as not required with a parameter-count rationale.

## Artifact Namespace

All v2 claim-supporting artifacts must live under:

```text
outputs/q_vprs/eg_plr/
```

Old paths under `outputs/q_vprs/ecppl/` are legacy/audit artifacts only for
EG-PLR v2. Claim-supporting v2 artifacts must not be written to the stale
EC-PPL namespace, even if they are regenerated by v2 scripts.

Required v2 artifacts:

```text
outputs/q_vprs/eg_plr/predicate_band_table.csv
outputs/q_vprs/eg_plr/candidate_proposals_train.jsonl
outputs/q_vprs/eg_plr/candidate_manifest.json
outputs/q_vprs/eg_plr/visual_evidence_train.jsonl
outputs/q_vprs/eg_plr/visual_evidence_manifest.json
outputs/q_vprs/eg_plr/partial_label_training_train.jsonl
outputs/q_vprs/eg_plr/partial_label_training_manifest.json
outputs/q_vprs/eg_plr/hidden_proxy_manifest.json
outputs/q_vprs/eg_plr/protocol_check.json
outputs/q_vprs/eg_plr/artifact_collection.json
outputs/q_vprs/eg_plr/run_plan.json
```

JSONL may be replaced by sharded JSONL if full train artifacts are too large;
the manifest must then list shard paths and checksums.

Additional verifier-diagnostic artifacts required by the revised gate:

```text
outputs/q_vprs/eg_plr/verifier_diagnostic_manifest.json
outputs/q_vprs/eg_plr/verifier_diagnostic_scores_train.jsonl
outputs/q_vprs/eg_plr/verifier_diagnostic_thresholds_val.json
outputs/q_vprs/eg_plr/verifier_diagnostic_report.json
outputs/q_vprs/eg_plr/verifier_diagnostic_failure_gallery.jsonl
```

These artifacts are diagnostic-gate artifacts, not official VG metrics and not
training targets by themselves.

## Shared Row Identity Contract

Every claim-supporting row for candidate proposals, visual evidence, partial
labels, and controls must include:

```text
image_id
relation_index
subject_id
object_id
subject_label
object_label
observed_predicate
candidate_predicate
rank_within_relation
source_split = "train"
candidate_identity_hash
```

`candidate_identity_hash` must be computed over at least:

```text
image_id + relation_index + subject_id + object_id
  + observed_predicate + candidate_predicate
```

All controls that consume candidates must use the exact same candidate identity
set as the full EG-PLR condition unless the control is explicitly a proposal
diagnostic and not used for training comparison.

Identity-losing artifacts are hard failures for claim-supporting use.
Category-key fallback is allowed only for diagnostic, claim-ineligible smoke
fixtures.

The verifier diagnostic gate additionally requires that factual,
relation-breaking, relation-preserving, wrong-box, random-box, swapped-role,
negative-predicate, prior-only, text-only, visual-ablation, and candidate-negative
rows preserve the same candidate identity whenever they refer to the same base
relation candidate.

## Stage Contracts

### Candidate Proposer

Allowed inputs:

- train relation annotations;
- train object-pair and predicate-frequency statistics;
- frozen semantic/text or triplet-prompt embeddings with provenance;
- train-only or checkpoint-backed train inference logits, if provenance and
  split safety are recorded.

Forbidden inputs:

- validation/test labels for train candidate proposal;
- test-derived object-pair counts or hidden positives;
- old `test5000`, `reltr_test`, validation, test, or provenance-unknown
  candidate artifacts.

Required metadata:

```text
schema = "eg_plr_candidate_proposals_v1"
experiment_id = "EG-PLR-PredCls-VG-001"
source_split = "train"
generation_scope = "full_vg_train"
candidate_identity_key_fields
candidate_identity_sha256
proposal_sources
proposal_source_composition
candidate_budget
claim_supporting_eligible = true
diagnostic_only = false
source_artifacts with checksums
claim_boundary
```

Candidate proposal score fields may include `semantic_proposal_score`,
`object_pair_proposal_score`, `frequency_proposal_score`, or
`model_logit_proposal_score`. These scores are proposal signals, not final
visual evidence.

### Visual Relation Verifier

The full EG-PLR condition must produce `e_vr` from relation-conditioned visual
evidence. A claim-supporting verifier must use at least one subject/object/union
or relation-context visual feature source, plus a candidate-conditioned query
or compatibility policy.

Allowed first implementation:

- frozen visual-language image/text features, frozen projected CLIP/VLM patch
  features, or frozen model relation features;
- train-only subject/object/union pooling from GT boxes in PredCls;
- candidate-conditioned scoring between relation visual evidence and candidate
  predicate/triplet query embeddings, as long as image and text feature spaces
  are compatible and provenance is recorded;
- deterministic relation-breaking and relation-preserving diagnostics.

Explicitly not enough for claim-supporting visual evidence:

- global image-level feature mean shared by all relations in an image;
- geometry-only score;
- text-only or semantic-only score;
- object-pair prior score;
- handcrafted relation-rule table;
- unverified reuse of stale EC-PPL relation evidence artifacts.

Required metadata:

```text
schema = "eg_plr_visual_evidence_v1"
experiment_id = "EG-PLR-PredCls-VG-001"
source_split = "train"
generation_scope = "full_vg_train"
candidate_identity_sha256
visual_feature_status = "relation_conditioned_visual_evidence_available"
visual_feature_source
visual_encoder_space
text_or_query_encoder_space
subject_pooling_policy
object_pooling_policy
union_pooling_policy
relation_conditioned_query_policy
evidence_score_formula
perturbation_diagnostic_policy
claim_supporting_eligible = true
diagnostic_only = false
source_artifacts with checksums
claim_boundary
```

Required row fields:

```text
e_vr
visual_evidence_score
prior_only_score
text_only_score
visual_ablation_score
relation_breaking_score, if computed
relation_preserving_score, if computed
visual_delta_from_prior
visual_delta_from_text
```

`e_vr` must be in `[0, 1]`. Reports must call it an evidence score, not a
calibrated probability.

### Predicate-Aware Verifier Diagnostic Gate

The revised visual-evidence claim requires an explicit pre-training verifier
diagnostic gate before any full-matrix result can be interpreted as visual
relation evidence.

Allowed inputs:

- train-split relation instances and candidate identities;
- subject, object, union, and relation-context visual tokens or frozen feature
  rows with recorded provenance;
- geometry features for the marked subject-object pair;
- candidate predicate query embeddings or candidate-conditioned verifier queries;
- prior-only and text-only scores as controls;
- train-generated hidden-positive proxy diagnostics when split-safe.

Future-gated inputs requiring a separate reviewer precheck and Research Lead
decision before implementation:

- depth maps;
- instance or segmentation masks;
- pose or body-part cues;
- new foundation-model scores beyond diagnostic-only VLM probes;
- any trainable verifier, adapter, projection, or evidence head.

Required diagnostic row families:

```text
factual
relation_breaking
relation_preserving
wrong_box
random_box
swapped_role
negative_predicate
prior_only
text_only
visual_ablation
candidate_negative
hidden_positive_proxy
```

Required score fields:

```text
base_candidate_identity_hash
diagnostic_family
diagnostic_variant
verifier_score
factual_score
relation_breaking_score
relation_preserving_score
wrong_box_score
random_box_score
swapped_role_score
negative_predicate_score
prior_only_score
text_only_score
visual_ablation_score
candidate_negative_score
object_preservation_status
perturbation_policy
```

Gate metrics and thresholds:

- factual minus relation-breaking mean score gap must be at least `+0.10`;
- relation-preserving perturbations must stay within `0.05` mean score of the
  factual score, or preserve at least `80%` of factual top-k candidate ranking;
- wrong-box, random-box, swapped-role, and negative-predicate probes must reduce
  the verifier score by at least `0.08` mean score;
- verifier scores must retain positive residual signal after prior-only and
  text-only controls;
- full verifier diagnostics must exceed visual-ablation and candidate-negative
  controls under the threshold selected in validation;
- hidden-positive proxy ranking must be reported overall and by head/body/tail
  predicate band.

The implementation must monitor object preservation for relation-breaking and
wrong-box perturbations. If a perturbation destroys object recognizability, the
row must be marked diagnostic-limited and cannot be silently counted as evidence
for visual fact sensitivity.

VLM prompt answers, BLIP yes/no outputs, Qwen download status, raw attention
maps, and heatmaps without score-drop controls are diagnostic-only. They must
not be used to fill `verifier_score`, `soft_target`, or `negative_weight`
without a later reviewed protocol.

### Partial-Label Recovery Export

The partial-label artifact consumed by training must include the shared
identity fields and:

```text
soft_target = e_vr
negative_weight = 1 - e_vr
target_kind = "eg_plr_evidence_guided_soft_target"
```

Control exports must use the same candidate identity set:

- `candidate_negative`: low or zero `soft_target`, normal/high negative weight;
- `prior_only`: target derived only from train prior fields;
- `text_only`: target derived only from text/semantic fields;
- `visual_ablation`: target with visual evidence masked/shuffled/replaced;
- `eg_plr`: target derived from relation-conditioned visual evidence.

If legacy config names such as `partial_posterior_candidates` are retained for
internal compatibility, claim-bearing metadata, manifests, and reports must
use EG-PLR terminology: `soft_target`, `negative_weight`, `e_vr`, and
`evidence_guided_partial_label`.

## Proposed Code Change Scope

The following table defines the maximum Coding Agent scope after this revised
spec is reviewed and a fresh implementation gate is approved. Coding Agent must
stop if the work requires files outside this list. Until that decision exists,
this table is planning scope only.

| Change | Allowed Files | Forbidden Side Effects | Required Verification |
|---|---|---|---|
| EG-PLR predicate bands and candidate coverage | `tools/analysis/build_eg_plr_predicate_band_table.py`, `tools/analysis/build_eg_plr_candidate_coverage.py`, `tests/analysis/test_eg_plr_artifacts.py` | Must not alter `data/VisualGenome/*`; bands immutable after materialization | Synthetic band test; real dry-run or full artifact emits 10/20/20 head/body/tail mapping and coverage stats |
| Train-only candidate proposer | `tools/analysis/build_eg_plr_candidate_proposals.py`, `tests/analysis/test_eg_plr_candidate_proposals.py` | No val/test labels; no old `test5000` artifacts; proposal scores not final evidence | Synthetic split tripwire; identity hash test; source-composition metadata; full-train dry-run schema |
| Candidate manifest and leakage audit | `tools/analysis/build_eg_plr_candidate_manifest.py`, `tools/analysis/audit_eg_plr_split_leakage.py`, `tests/analysis/test_eg_plr_artifacts.py` | Must not infer split safety from paths alone; must not append hidden proxies to GT | Reject missing identity, non-train rows, diagnostic-only claim artifacts, val/test/provenance-unknown sources |
| Train-only visual evidence builder | `tools/analysis/build_eg_plr_visual_evidence.py`, `tests/analysis/test_eg_plr_visual_evidence.py` | No global image-only evidence; no geometry-only claim; no text-only final evidence; no val/test labels | Synthetic relation pooling test; feature-space compatibility test; visual score changes for at least one row; relation-breaking/preserving diagnostic fixture |
| Visual evidence manifest | `tools/analysis/build_eg_plr_visual_evidence_manifest.py`, `tests/analysis/test_eg_plr_artifacts.py` | Must not mark missing or global-only evidence as claim-supporting | Manifest records pooling/query/scoring policy, checksums, visual status, perturbation policy, identity checksum |
| Partial-label training export | `tools/analysis/export_eg_plr_partial_labels.py`, `tests/analysis/test_eg_plr_partial_label_export.py` | Must not use semantic/text score as full EG-PLR target; must not change VG labels | Export verifies `soft_target=e_vr`, `negative_weight=1-e_vr`, shared candidate identity, condition-specific controls |
| Train-only partial-label loader | `data/dataloaders/partial_label_recovery.py`, `data/dataloaders/coco.py`, `tests/dataloaders/test_partial_label_recovery_augmentor.py` | Train split only; must not modify original `rel_annotations`, boxes, object labels, evaluator targets, or GT files | Unit tests for instance identity, multi-candidate rows, same-label relation instances, candidate budget, observed-positive preservation |
| EGTR relation soft-target loss plumbing | `src/methods/egtr_method.py`, `src/modules/egtr/egtr.py`, `tests/modules/test_egtr_partial_label_loss.py` | Must not change object loss, box loss, evaluator output, label indexing, SGDet adapter, or observed-only default | Unit tests for soft-target gradient direction, loss-weight masking, observed-positive override, observed-only equality |
| EG-PLR condition configs | `configs/VisualGenome/EGTR_PredCls_ObservedOnly.py`, `configs/VisualGenome/EGTR_PredCls_EGPLR.py`, `configs/VisualGenome/EGTR_PredCls_EGPLRCandidateNegative.py`, `configs/VisualGenome/EGTR_PredCls_EGPLRPriorOnly.py`, `configs/VisualGenome/EGTR_PredCls_EGPLRTextOnly.py`, `configs/VisualGenome/EGTR_PredCls_EGPLRVisualAblated.py`, optional `configs/VisualGenome/EGTR_PredCls_EGPLRNoConsistency.py`, optional `configs/VisualGenome/EGTR_PredCls_EqualCapacityObservedOnly.py`, `tests/analysis/test_eg_plr_protocol_checks.py` | No smoke configs as benchmark evidence; no changed evaluator or labels; all shared fields identical unless condition controls one variable | Config audit verifies seeds, 30 epochs, checkpoint-selection rule, target artifact paths, control mode, no official reproduction claim |
| Run plan, protocol guardrails, artifact collection | `tools/analysis/prepare_eg_plr_run_plan.py`, `tools/analysis/check_eg_plr_protocol.py`, `tools/analysis/collect_eg_plr_artifact_manifest.py`, `tests/analysis/test_eg_plr_protocol_checks.py` | Must not run training; must not rewrite results; must not promote SGDet evidence to PredCls reproduction | Protocol check fails missing controls, stale EC-PPL artifacts, missing identity, text-only final evidence, global-only visual evidence, random-init claim |
| Predicate-aware verifier diagnostic gate | `tools/analysis/build_eg_plr_verifier_diagnostic_gate.py`, `tools/analysis/check_eg_plr_verifier_diagnostic_gate.py`, `tests/analysis/test_eg_plr_verifier_diagnostic_gate.py` | Must not train; must not change VG labels, evaluator, GT, model code, or partial-label loader; must not use val/test labels for train diagnostic rows; must not treat VLM/BLIP/prompt outputs as evidence scores | Synthetic identity-preservation test; train/val split tripwire; factual-breaking +0.10 threshold check; preserving-stability check; wrong/random/swap/negative drop check; prior/text residual schema; object-preservation flag test |
| Visual verification diagnostics | `tools/analysis/evaluate_eg_plr_visual_verification.py`, `tests/analysis/test_eg_plr_visual_verification.py` | Diagnostics must not become official VG metrics; perturbations must not alter train/test labels; score-drop heatmaps are auxiliary unless quantitative thresholds pass | Reports factual/breaking/preserving score gaps, per-band breakdown, and limitation if only shuffle/noise proxy is used |
| Hidden proxy diagnostics | `tools/analysis/build_eg_plr_hidden_proxy_manifest.py`, `tools/analysis/evaluate_eg_plr_hidden_proxy_ranking.py`, `tests/analysis/test_eg_plr_hidden_proxy.py` | Hidden proxies must not be appended to official GT or used for final test tuning | Split-safe proxy manifest, diagnostic-only flags, per-band counts, ranking metrics |
| Predicate-band metric summarization | `tools/analysis/compute_eg_plr_predicate_band_metrics.py`, `tests/analysis/test_eg_plr_metrics.py` | Must not change `lib/evaluation/sg_eval.py` or metric semantics | Synthetic metric test; outputs per-predicate and per-band summaries from evaluator artifacts |

Existing EC-PPL scripts may be read as implementation reference only. If Coding
Agent chooses to migrate logic from them, the migrated v2 behavior must live in
the allowed EG-PLR files above or the Research Lead must approve an explicit
additional file.

## Required Rejection Conditions

Any v2 protocol or builder must fail for claim-supporting artifacts if:

- rows lack `image_id`, `relation_index`, `candidate_predicate`, or
  `candidate_identity_hash`;
- candidate identity checksums differ across EG-PLR and controls;
- train candidate proposal, visual evidence, or partial-label target
  construction reads validation/test labels;
- artifact metadata has `diagnostic_only=true` but is used for claim training;
- source paths or manifests contain `test5000`, `reltr_test`, `val`, `test`, or
  unknown split unless explicitly marked diagnostic-only and excluded;
- full EG-PLR `soft_target` equals semantic/text-only score by construction;
- full EG-PLR visual evidence falls back to global image-level pooling,
  geometry-only scoring, object-pair prior, or text-only score;
- predicate-aware verifier diagnostic rows lose `subject_id`, `object_id`,
  `p_obs`, `q`, or base candidate identity across factual/counterfactual/control
  variants;
- verifier diagnostic train rows use validation/test labels, validation/test
  hidden positives, or test-derived co-occurrence;
- relation-breaking perturbations are counted without an
  `object_preservation_status` or equivalent limitation flag;
- factual minus relation-breaking gap, preserving stability, wrong/random/swap/
  negative drop, prior/text residual, visual-ablation, or candidate-negative
  checks are missing from the verifier diagnostic report;
- VLM prompt answers, BLIP yes/no outputs, Qwen download status, raw attention,
  or non-score-drop heatmaps are used as verifier scores, soft targets, negative
  weights, or claim evidence;
- implementation requires depth, mask, pose, new VLM scoring, a trainable
  verifier, adapter, projection, or evidence head without a separate reviewer
  precheck and Research Lead implementation decision;
- `e_vr`, `soft_target`, or `negative_weight` falls outside `[0, 1]`;
- observed-only or equal-capacity configs consume EG-PLR soft targets;
- any run/config/manifest claims official EGTR PredCls reproduction from the
  SGDet checkpoint;
- benchmark evidence uses random init, tiny-slice, shortened-epoch,
  no-checkpoint, all-zero, or failed runs.

## Verification Commands

After implementation, Coding Agent must run the direct tests with the `hsg`
environment:

```bash
conda run -n hsg python3 -m py_compile \
  tools/analysis/build_eg_plr_verifier_diagnostic_gate.py \
  tools/analysis/check_eg_plr_verifier_diagnostic_gate.py \
  tools/analysis/build_eg_plr_candidate_proposals.py \
  tools/analysis/build_eg_plr_visual_evidence.py \
  tools/analysis/export_eg_plr_partial_labels.py \
  tools/analysis/check_eg_plr_protocol.py \
  data/dataloaders/partial_label_recovery.py \
  src/methods/egtr_method.py \
  src/modules/egtr/egtr.py

conda run -n hsg python3 tests/analysis/test_eg_plr_verifier_diagnostic_gate.py
conda run -n hsg python3 tests/analysis/test_eg_plr_candidate_proposals.py
conda run -n hsg python3 tests/analysis/test_eg_plr_visual_evidence.py
conda run -n hsg python3 tests/analysis/test_eg_plr_partial_label_export.py
conda run -n hsg python3 tests/analysis/test_eg_plr_protocol_checks.py
conda run -n hsg python3 tests/dataloaders/test_partial_label_recovery_augmentor.py
conda run -n hsg python3 tests/modules/test_egtr_partial_label_loss.py
```

If `pytest` is available, Coding Agent may also run:

```bash
conda run -n hsg python3 -m pytest \
  tests/analysis/test_eg_plr_verifier_diagnostic_gate.py \
  tests/analysis/test_eg_plr_candidate_proposals.py \
  tests/analysis/test_eg_plr_visual_evidence.py \
  tests/analysis/test_eg_plr_partial_label_export.py \
  tests/analysis/test_eg_plr_protocol_checks.py \
  tests/dataloaders/test_partial_label_recovery_augmentor.py \
  tests/modules/test_egtr_partial_label_loss.py -q
```

If `pytest` is unavailable, report that limitation; direct test scripts remain
required.

## Execution Boundary

This implementation spec revision does not authorize Coding Agent work until
Reviewer Agent precheck and a Research Lead implementation-gate decision are
recorded. It also does not authorize benchmark training or evaluation.

The first new implementation slice, if later approved, should be the
predicate-aware verifier diagnostic gate only. It should not modify EGTR model
training code, partial-label dataloaders, or condition configs unless a later
implementation gate explicitly expands scope.

After any approved Coding Agent implementation, Research Lead must verify:

- verifier diagnostic scripts/tests pass;
- verifier diagnostic artifacts are generated under `outputs/q_vprs/eg_plr/`;
- `tools/analysis/check_eg_plr_verifier_diagnostic_gate.py` reports pass/fail
  without using test labels;
- v2 scripts/tests pass;
- v2 artifacts are regenerated under `outputs/q_vprs/eg_plr/`;
- `tools/analysis/check_eg_plr_protocol.py` passes;
- stale EC-PPL artifacts are not consumed;
- observed-only baseline readiness is recorded separately.

Only then may Experiment Runner request a staged verifier diagnostic run or
implementation-audit run. Full claim-supporting multi-seed training still
requires the verifier diagnostic gate to pass, the approved experiment protocol,
and recorded run-plan readiness.

## Reviewer Precheck Checklist

Reviewer Agent should check:

- the spec maps every code change to `EG-PLR-PredCls-VG-001`;
- the revised status does not accidentally approve Coding Agent for the new
  verifier before Research Lead decision;
- the first implementation slice is limited to verifier diagnostic artifacts and
  tests, not training or model-code changes;
- semantic/text embedding is restricted to proposal or text-only control;
- relation-conditioned visual evidence is required for full EG-PLR targets;
- predicate-aware verifier diagnostics implement factual/breaking, preserving,
  wrong-box/random-box/swapped-role/negative-predicate, prior/text residual,
  visual-ablation, candidate-negative, and hidden-positive ranking checks;
- relation-breaking perturbations record object-preservation limitations;
- VLM/BLIP/Qwen prompt outputs remain feasibility-only and cannot fill verifier
  scores or training targets;
- controls isolate candidate exposure, prior, text, visual ablation,
  consistency/counterfactual terms, and capacity;
- VG labels, GT, evaluator, metrics, split policy, and hidden proxy boundaries
  remain unchanged;
- old EC-PPL artifacts cannot be promoted as v2 evidence;
- rejection conditions catch object-pair prior domination, text-only final
  evidence, global-only visual evidence, and identity loss;
- verification commands are concrete enough for Coding Agent.
