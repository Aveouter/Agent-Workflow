# Experiment Spec

## Experiment ID

EG-PLR-PredCls-VG-001

## Linked Hypothesis

`research/hypothesis.md`, hypothesis ID `EG-PLR-PredCls-VG-001`.

## Scope

This experiment tests Evidence-Guided Partial Label Recovery (EG-PLR) for
closed-set Scene Graph Generation in PredCls on Visual Genome. PredCls is the
only claim-supporting task for this experiment. SGCls and SGDet are later stress
tests only and must not replace missing PredCls evidence.

The experiment tests two mechanisms together and separately:

1. Missing VG relation-label recovery as partial/multi-label learning over
   unobserved candidate predicates.
2. Candidate-conditioned propose-then-verify reasoning, adapted to closed-set
   VG: high-recall candidates are proposed first, then relation-conditioned
   visual evidence verifies whether each candidate should become soft
   supervision for the current subject-object relation instance.

Semantic/text embedding retrieval is allowed only as a candidate proposal
source or as a text-only control. It is not the main method and cannot by
itself support a claim that a missing relation is visually present.

This spec intentionally avoids probability and calibration claims. The main
method uses a recorded evidence score:

```text
e_vr(s, o, p_obs, q, I) = relation-conditioned visual evidence score for q
soft latent-positive target = e_vr
negative reliability weight = 1 - e_vr
```

Calibration metrics such as ECE or Brier score are future-gated diagnostics
only. They require a separate Research Lead decision and split-safe calibration
protocol before they can be interpreted.

Before the full PredCls matrix can support a visual-evidence claim, the
pre-training `Predicate-Aware Relation Evidence Verifier Diagnostic Gate`
below must pass. If that gate fails, downstream full-matrix training may test
only the partial-label recovery pipeline, not the claim that visual relation
evidence is filtering missing predicates.

The experiment must preserve Visual Genome labels, ground truth, train/val/test
split, failure filtering, evaluator semantics, and metric definitions. Hidden
positive proxies and hidden manifests are diagnostics only; they must not be
added to VG ground truth, alter official recall/mR matching, or replace
official PredCls mR/R evidence.

## Method Stages

All claim-supporting EG-PLR artifacts must preserve relation-instance identity:
`image_id`, `relation_index`, subject/object IDs, `subject_label`,
`object_label`, `observed_predicate`, `candidate_predicate`, and an identity
hash over the instance and candidate predicate. Any identity-losing artifact is
not claim-supporting evidence.

### Stage 1: Candidate Proposer

Purpose: propose plausible unobserved predicates at high recall for each
observed train relation instance.

Allowed proposal signals:

- frozen semantic/text or triplet-prompt retrieval;
- train-split object-pair and predicate-frequency statistics;
- observed predicate context;
- model logits from train-only or checkpoint-backed train inference, if their
  provenance and split safety are recorded.

Proposal constraints:

- Candidate proposal is not final evidence.
- Candidate generation for training may use train split only.
- Validation may select proposal count, thresholds, and loss weights only after
  train artifacts are frozen.
- Test annotations, test co-occurrence, and test hidden-positive proxies are
  forbidden before final locked evaluation.
- The same candidate identity set must be used by EG-PLR and all matched
  controls that consume candidates.

### Stage 2: Visual Relation Verifier

Purpose: estimate whether candidate predicate `q` is visually supported in the
current relation instance, not merely plausible for the object pair.

The revised visual-evidence center is a learned or foundation-assisted
predicate-aware relation evidence verifier followed by evidence-gated
partial-label recovery. Current frozen CLIP patch-pooling and grounded VLM
prompt probes are weak/probe-only baselines unless the diagnostic gate and a
future Research Lead decision promote a stronger verifier path.

Required visual evidence scope:

- subject tokens or subject-region evidence;
- object tokens or object-region evidence;
- union tokens or union-region evidence;
- context tokens or relation-context evidence;
- geometry features for the marked subject-object pair;
- relation-conditioned candidate predicate query or compatibility score;
- recorded policy for feature source, pooling, normalization, and scoring.

The verifier may use frozen visual-language features, frozen model relation
features, or an explicitly approved train-only trainable verifier. If a
trainable verifier, projection, adapter, or evidence head is added, the
equal-capacity observed-only control is mandatory. The verifier must not use
validation/test labels to fit evidence scores and must not use a handcrafted
rule table as the claim-supporting method.

Depth, mask, pose, segmentation, or other extra scene cues are optional
future-gated verifier inputs only unless a reviewer precheck and Research Lead
decision explicitly approve them for this experiment. Geometry alone is not a
sufficient visual verifier.

The visual verifier must be justified by this experiment's own evidence and
controls, not by analogy to an external verifier paper. This experiment does
not claim open-vocabulary SGG or official parity with any external
implementation.

#### Stage 2A: PARE-V Mechanism

The first claim-supporting verifier candidate is `PARE-V`, a predicate-query
relation evidence verifier.

Inputs for each relation instance `i` and candidate predicate `q`:

- subject visual token or pooled subject-region feature;
- object visual token or pooled object-region feature;
- union-region feature and, when available, local union/context tokens;
- role-aware geometry features for the subject-object pair;
- candidate predicate query embedding `e_q`, initialized from train-safe
  predicate names/descriptions or learned from observed predicate supervision.

The score must be computed by a candidate-conditioned visual interaction, such
as:

```text
q_query = MLP(e_q, subject_role, object_role, geometry)
z_iq = CrossAttention(q_query, subject/object/union/context tokens)
score_iq = sigmoid(MLP(z_iq, geometry))
```

Equivalent small attention or token-interaction variants are allowed if the
candidate predicate changes the visual evidence extraction path and if the
diagnostics can show visual sensitivity. A static union feature followed by a
predicate-independent classifier is a baseline, not the preferred method.

Verifier training is positive-unlabeled plus counterfactual:

- factual positive: observed `(i, p_obs)` relation annotations from train;
- unlabeled: unobserved `(i, q)` candidates for the same relation instance are
  not used as hard negatives for verifier training;
- relation-breaking lower example: keep the queried observed predicate fixed
  but replace, mask, mismatch, or role-corrupt subject/object/union/context
  evidence under an object-preservation policy;
- relation-preserving example: apply perturbations that preserve the marked
  pair and relation evidence and require score stability.

Allowed losses:

```text
L_fact = BCE(score(i, p_obs), 1)
L_break = max(0, margin - score(i, p_obs) + score(break(i), p_obs))
L_preserve = |score(preserve(i), p_obs) - stopgrad(score(i, p_obs))|
L_total = L_fact + lambda_break L_break + lambda_preserve L_preserve
```

Optional regularizers may be added only after review:

- visual-ablation consistency gap that forces visual tokens to matter;
- category-balanced or object-pair-frequency-balanced sampling;
- score residual logging against train object-pair prior and text-only scores.

Forbidden verifier training shortcuts:

- treating all unobserved predicates on a relation instance as negatives;
- using object-pair prior, global predicate frequency, or text similarity as the
  verifier target;
- using VLM/BLIP/Qwen prompt answers as train targets;
- using validation/test relation labels to train or mine verifier examples.

The diagnostic gate must report PARE-V and the following controls under the
same candidate identity set: prior-only, text-only, visual-ablation,
candidate-negative, and static-union or frozen-CLIP weak verifier where
available.

### Stage 3: Partial-Label Recovery Supervision

Purpose: convert verified candidates into soft multi-label supervision without
changing VG labels or evaluator ground truth.

For each unobserved train candidate:

- `soft_target = e_vr`;
- `negative_weight = 1 - e_vr`;
- unsupported, conflicting, or evidence-absent candidates should remain near
  normal negatives or receive low soft-positive support;
- observed VG labels remain unchanged;
- hidden/proxy positives are never appended to official annotations.

The claim is that this partial-label supervision reduces false-negative
pressure for visually supported missing predicates, especially body and tail
predicates.

## Baseline Status And Provenance

The primary comparison target is an observed-only project-internal EGTR PredCls
baseline on Visual Genome, not an official EGTR PredCls reproduction.

Required baseline labels:

- `project_internal_predcls_baseline`: the intended claim-supporting baseline
  label when full-split PredCls runs use the same OpenSGG model family,
  checkpoint initialization, config, preprocessing, training budget, seed set,
  evaluator, and selection rule as EG-PLR, with all provenance recorded.
- `checkpoint_backed_project_baseline`: allowed only if the PredCls baseline is
  initialized or evaluated from a checkpoint with recorded path, checksum,
  source/provenance, compatible load log, and full-split PredCls metrics under
  this protocol. This remains a project baseline, not an official reproduction.
- `implementation_audit`: required for code-path inspection, pilot training,
  single-seed debugging, shortened runs, or runs without full benchmark-scale
  PredCls evidence.
- `checkpoint_unavailable`: required when no trusted checkpoint satisfying the
  initialization policy is available.
- `pipeline_smoke_only`: required for tiny-slice, one-batch, import, forward,
  or loop checks.
- `deferred_reproduction`: required for any external-paper reproduction claim
  until official method, checkpoint, config, preprocessing, inference flow,
  evaluator, metric semantics, task mode, and benchmark-scale result are all
  aligned.

The current EGTR reproduction documentation supports an official-parity
checkpoint-backed full Visual Genome SGDet evaluation only. That SGDet evidence
does not establish official EGTR PredCls reproduction and must not be cited as
PredCls official parity. EGTR-native SGDet query-pair evaluation and
Motifs-style PredCls probing are different task/protocol surfaces.

Forbidden baseline evidence:

- random initialization as a baseline result;
- no-checkpoint evaluation as a baseline result;
- tiny-slice smoke runs such as `EGTR_ObservedOnlySmoke.py`;
- all-zero metrics;
- partial checkpoint remapping or unknown checkpoint origin;
- SGDet official-parity evidence reused as PredCls official reproduction.

The observed-only baseline must use standard observed VG predicate supervision,
no EG-PLR candidate artifact, no evidence-score soft targets, and the same
approved data, model, initialization, training, and evaluation protocol as the
EG-PLR conditions.

## Dataset And Split Policy

- Dataset: Visual Genome VG150 in `data/VisualGenome/`.
- Required files: `train.json`, `val.json`, `test.json`, `rel.json`, images
  under `data/VisualGenome/images/`, and `predicate_frequencies.json`.
- Task mode: PredCls with ground-truth boxes and ground-truth object labels;
  only predicate prediction is evaluated.
- Preprocessing: OpenSGG VisualGenome loader and EGTR preprocessing with
  `min_size = 800`, `max_size = 1333`, `entity_nums = 151`, `rel_nums = 51`,
  `egtr_num_labels = 150`, and `egtr_num_rel_labels = 50`.
- Label semantics: VG predicate IDs remain 1..50 with background excluded from
  foreground predicate scores.

Pre-registered split use:

| Operation | Allowed split(s) | Forbidden split(s) | Notes |
|---|---|---|---|
| Candidate proposal artifact for training | train only | val, test | Text retrieval, object-pair priors, logit proposals, and candidate budgets must not inspect val/test labels. |
| Visual evidence scoring for train supervision | train only | val, test | Relation evidence must be computed on train relation instances and train-safe feature artifacts only. |
| Predicate-aware verifier diagnostic artifact generation | train only | val, test | Factual, relation-breaking, relation-preserving, wrong-box, random-box, swapped-role, and negative-predicate diagnostic rows must be generated without val/test labels. |
| Partial-label target construction | train only | val, test | Produces `e_vr`, `soft_target`, and `negative_weight` for train candidates. |
| Threshold, candidate count, loss-weight, and verifier-gate threshold selection | val only | test | Selected once from validation evidence after train artifacts are frozen. Test feedback must not tune verifier thresholds. |
| Checkpoint selection and early stop | val only | test | Selection metric is fixed below and applies identically to all claim-supporting conditions. |
| Hidden-positive proxy diagnostics | train for training diagnostics; val for model-selection diagnostics | test during training/tuning | Test diagnostics may be computed only after final lock and remain diagnostic-only. |
| Final official VG evaluation | test only | train/val for final metrics | Test is used once per locked seed/condition after all selection decisions are frozen. |

Hidden proxy, hidden manifest, threshold, loss-weight, candidate count, and
model-selection decisions must be finalized before any final test evaluation.
Test annotations, test-derived co-occurrence, test hidden positives, and test
metric feedback must not enter training, candidate proposal, visual verification,
threshold selection, checkpoint selection, or reranking.

The verifier diagnostic gate uses train-generated diagnostic artifacts and
val-only threshold selection. Test labels and test-derived relation evidence
must not be read until the verifier gate, downstream condition matrix,
checkpoint-selection rule, and all claim boundaries are frozen.

## Checkpoint Initialization And Training Protocol

Approved initialization policy:

- Default claim-supporting initialization: the same non-random checkpoint or
  pretrained backbone state for observed-only, EG-PLR, and every control.
- The preferred source is the EGTR checkpoint recorded in
  `reproduction/baselines/egtr/checkpoint_manifest.md` only as a shared
  initialization candidate, not as PredCls official reproduction evidence.
- If the VG-trained SGDet EGTR checkpoint is used for PredCls fine-tuning or
  probing, the run record must label it `project_internal_predcls_baseline` or
  `checkpoint_backed_project_baseline`, state that the checkpoint was trained
  on Visual Genome SGDet, and include the fairness rationale: all conditions
  start from identical checkpoint state, use identical split policy, and
  compare only the incremental effect of EG-PLR under the same initialization.
- Using a VG-trained SGDet checkpoint carries protocol-leakage risk because its
  pretraining may have used VG annotations and SGDet objectives. This does not
  invalidate the within-protocol observed-only versus EG-PLR comparison, but it
  forbids official PredCls reproduction claims and must be listed as a
  limitation.
- If no trusted shared checkpoint is available, benchmark runs stop at
  `checkpoint_unavailable` or `implementation_audit`; random initialization may
  be used only for plumbing and must be labeled `pipeline_smoke_only`.

Required checkpoint record per run:

- path, resolved path, SHA256 or stable checksum, source URL or local
  provenance note;
- task and dataset the checkpoint was trained for;
- load log, missing keys, unexpected keys, shape mismatches, remapped keys;
- confirmation that baseline, EG-PLR, and controls load the same
  initialization;
- whether non-zero frequency-bias tensors such as `rel_dist` and
  `triplet_dist` load.

Claim-supporting benchmark training protocol:

- Seeds: exactly `13`, `42`, and `2026` for observed-only, full EG-PLR,
  prior-only, text-only, visual-ablation, candidate-negative, and any required
  equal-capacity control.
- The full EG-PLR matrix is downstream of the pre-training verifier diagnostic
  gate for visual-evidence claims. If the verifier gate fails, completed
  matrix runs may support only partial-label pipeline or implementation-audit
  conclusions, not visual relation evidence claims.
- Epoch budget: 30 epochs maximum for every condition.
- Early stop: patience 5 epochs after epoch 10 using validation PredCls
  mR@100; ties are broken by higher validation body+tail mR@100, then lower
  validation loss. Early-stop settings are identical across conditions.
- Checkpoint selection: select one checkpoint per seed/condition by the fixed
  validation rule above, then run final test evaluation once.
- Optimizer/schedule/batch size: identical across observed-only, EG-PLR, and
  controls; implementation spec may fill concrete values only if it keeps them
  shared and records them.
- Failure policy: a seed that crashes, produces NaN/Inf loss, cannot load the
  checkpoint, or produces all-zero official metrics must be reported with its
  failure label and excluded from aggregate claim statistics only with an
  explicit failure table. It may not be silently rerun with a different seed or
  hidden from the report.

Pilot/audit protocol:

- Single-seed, shortened-epoch, tiny-slice, or random-init runs are permitted
  only as `implementation_audit` or `pipeline_smoke_only`.
- Pilot/audit outputs can verify plumbing, artifact schemas, and failure modes;
  they cannot support, weaken, or reject the hypothesis.

## Evaluator

- Evaluator: OpenSGG standard scene graph evaluator in `lib/evaluation/sg_eval.py`
  through the project metric path used by `train.py` / `src.core.metrics`.
- Matching semantics: exact triplet label match plus IoU filtering as
  implemented by `SceneGraphEvaluator`; do not add hidden positives to
  evaluator ground truth.
- Required mode: `predcls`.
- Required K values: R@50, R@100, mR@50, mR@100. R@20 and mR@20 may be
  reported only as secondary continuity metrics.

## Evaluation Metrics

- Primary metrics: PredCls mR@50 and PredCls mR@100, overall and by
  head/body/tail predicate bands.
- Secondary metrics: PredCls R@50 and R@100 overall; per-band R@50/R@100;
  head predicate degradation relative to observed-only.
- Candidate proposal diagnostics: candidate coverage, candidate recall where a
  split-safe proxy exists, candidate count per relation, and per-band proposal
  availability. These diagnose proposal sufficiency, not final visual evidence.
- Latent ranking diagnostics: hidden-positive proxy top-k hit rate, rank
  percentile, and mean reciprocal rank for candidate predicates on the same
  object pair. These diagnostics do not modify VG labels or evaluator matches.
- Predicate-aware verifier diagnostics: factual score versus relation-breaking
  counterfactual score; relation-preserving stability; wrong-box, random-box,
  swapped-role, and negative-predicate sensitivity; residual over prior-only
  and text-only controls; visual-ablation and candidate-negative controls; and
  hidden-positive ranking with head/body/tail breakdown.
- Future-gated grounded VLM relation-representation diagnostics only if
  separately approved: model-load feasibility, pair-marked prompt stability,
  VLM/verifier agreement, occlusion or patch-deletion score-drop localization,
  prompt sensitivity, and residual dependence after prior-only/text-only
  controls.
  These diagnostics are not primary effect-size metrics for the current
  hypothesis.
- Predicate bias diagnostics: top-k prediction mass and top-k frequency share
  assigned to head, body, and tail predicates.
- Object-pair prior domination diagnostics: correlation or rank agreement
  between EG-PLR evidence scores and train object-pair priors, plus deltas
  after prior-only and visual-ablation controls.
- Hidden/proxy diagnostics: diagnostic-only hidden-positive and hidden-manifest
  ranking, with split and band counts recorded.
- Future-gated calibration diagnostics only if separately approved:
  reliability-bin accuracy, expected calibration error, or Brier score for
  evidence scores under a split-safe calibration protocol.
- Minimum effect size: at least +1.0 absolute PredCls mR@100, no worse than
  -0.5 absolute R@100, plus either +2.0 absolute tail mR@100 or +1.5 absolute
  body+tail averaged mR@100.
- Pre-training verifier-gate thresholds: at least +0.10 absolute mean factual
  minus relation-breaking score gap; relation-preserving perturbations within
  0.05 absolute mean score of factual or at least 80% top-k preservation;
  wrong-box, random-box, swapped-role, and negative-predicate probes reduce the
  score by at least 0.08 absolute on average; and the verifier retains
  positive residual signal beyond prior-only and text-only controls.

## Experimental Conditions

All claim-supporting conditions must share split, candidate identity set where
applicable, checkpoint initialization, seed set, training budget, evaluator,
preprocessing, checkpoint-selection rule, optimizer/schedule/batch size, and
official metric implementation.

1. Observed-only baseline:
   Standard single-positive predicate supervision for VG annotations. Existing
   loss behavior treats unobserved predicates as non-positive labels. No
   candidate artifact, verifier artifact, evidence score, or soft target is
   loaded.

2. Full EG-PLR:
   Uses the three-stage method: high-recall candidate proposal, relation-
   conditioned visual verification over subject/object/union evidence, and
   partial-label recovery supervision with `soft_target = e_vr` and
   `negative_weight = 1 - e_vr`. Semantic/text retrieval may contribute only to
   candidate proposal; final soft targets must depend on relation-conditioned
   visual evidence.

3. Candidate-negative exposure control:
   Uses the same candidate identity set and candidate count as full EG-PLR but
   assigns every unobserved candidate a hard-negative or low-soft-target value
   using the same loss surface. This isolates candidate exposure from
   recovered positive support. Trainable capacity and training budget must
   match full EG-PLR.

4. Prior-only proposer/verifier control:
   Uses train-split object-pair predicate counts, train predicate frequency,
   observed predicate context, and candidate frequency statistics. Image
   pixels, region features, ROI/query features, captions, validation/test
   co-occurrence, and visual evidence scores are unavailable. The candidate set
   must match full EG-PLR after proposal selection. This tests whether object-
   pair priors alone explain the result.

5. Text-only verifier control:
   Uses predicate names, frozen text/triplet prompt embeddings, semantic
   retrieval scores, or NLI/text similarity features. Subject/object class
   names may be used only as text tokens. Visual/query/image features,
   object-pair priors, and fused evidence scores are unavailable as verifier
   evidence. The candidate identity set must match full EG-PLR. This tests
   whether semantic similarity alone explains the result.

6. Visual-ablation verifier control:
   Uses the full EG-PLR candidate identity set and nonvisual inputs, but visual
   relation evidence is disabled by a pre-registered deterministic mask,
   region/union feature shuffle, or feature replacement that preserves tensor
   shape and capacity. The mask/shuffle seed is derived from the run seed and
   recorded. No extra trainable parameters may be added.

7. No-counterfactual/no-consistency verifier control:
   Required if full EG-PLR includes relation-breaking, relation-preserving,
   consistency, or counterfactual verification terms. This control keeps the
   same candidate proposer and basic visual feature scoring but removes those
   perturbation/consistency terms. It isolates whether the verification logic
   contributes beyond ordinary visual compatibility.

8. Equal-capacity observed-only control:
   Required if full EG-PLR adds any trainable verifier, projection, adapter, or
   evidence head not present in the baseline. It adds a parameter-matched module
   with the same allowed inputs available to observed-only training, but its
   output is not allowed to use candidate evidence scores, soft targets, or
   negative-weight changes. Parameter count must be within +/-5% of the
   EG-PLR-added trainable parameters.

## Ablation Plan

- Partial-label recovery: full EG-PLR versus observed-only and
  candidate-negative exposure control.
- Visual evidence verification: full EG-PLR versus prior-only, text-only,
  visual-ablation, and no-counterfactual/no-consistency controls where
  applicable.
- Candidate proposer source: semantic/text retrieval, object-pair prior/logit
  proposer, and combined high-recall proposer, each evaluated for coverage.
  Proposal-source comparisons are diagnostics unless they feed the locked
  full-condition candidate set.
- Candidate set size: max candidates per relation in `{1, 3, 5}` using only
  train-generated candidates; select the value once on validation, then lock it
  for test.
- Evidence score use: continuous `e_vr` soft target versus hard pseudo-label
  thresholding versus uniform candidate downweighting. Thresholds are selected
  on validation and locked before test.
- Negative reliability: `negative_weight = 1 - e_vr` versus uniform
  downweighting versus default observed-only negative treatment.
- Training budget control: same epochs, optimizer, batch size, schedule,
  early-stop policy, and checkpoint-selection rule across baseline, EG-PLR, and
  controls.
- Model capacity control: no additional trainable capacity in the main EG-PLR
  comparison unless the equal-capacity observed-only control is included.

## Predicate-Aware Relation Evidence Verifier Diagnostic Gate

This is a pre-training diagnostic gate for the visual-evidence claim. It tests
whether the verifier is sensitive to visual facts for candidate predicate `q`,
not merely to object categories, object-pair priors, text similarity, or
candidate exposure. The gate must pass before the downstream full EG-PLR matrix
can be interpreted as supporting a visual relation evidence claim.

Gate dataset and split policy:

- Generate verifier diagnostic artifacts from train split only.
- Select diagnostic thresholds, candidate count, score-drop aggregation, and
  any pass/fail cutoffs on validation only after train artifacts are frozen.
- Do not read test labels, test hidden positives, test co-occurrence, or
  test-derived counterfactuals until all verifier-gate, model-selection, and
  downstream matrix decisions are frozen.
- Diagnostic rows must preserve candidate identity:
  `image_id + relation_index + subject_id + object_id + p_obs + q`.

Verifier input contract:

- Required inputs: subject tokens, object tokens, union tokens, context tokens,
  geometry for the marked subject-object pair, and a candidate-predicate query
  for `q`.
- Allowed current weak baseline: frozen CLIP subject/object/union patch-pooling
  against candidate text, labeled `weak_visual_proxy_baseline`.
- Optional future-gated inputs: depth, instance masks, segmentation masks,
  pose, or other extra scene cues. These cannot be used unless already
  approved by reviewer precheck and Research Lead decision.
- Forbidden shortcut verifiers: object-pair prior alone, text/predicate
  similarity alone, geometry-only thresholds, global image pooling shared by
  all relations, or handcrafted predicate rule tables.

Required diagnostic rows and metrics:

- Factual candidate: score the real `(subject, object, union/context, q)` for
  the relation instance.
- Relation-breaking counterfactual: keep object labels and candidate predicate
  fixed, but remove, mask, swap, or mismatch necessary subject/object/union or
  relation-context evidence. The factual score must exceed the relation-
  breaking score by at least +0.10 absolute mean verifier score.
- Relation-preserving perturbation: apply same-instance crop jitter, mild
  feature noise, duplicate feature reads, or irrelevant background/context
  perturbations that should preserve the relation. Mean score must remain
  within 0.05 of the factual score, or at least 80% of factual top-k candidate
  rankings must be preserved.
- Wrong-box, random-box, swapped-role, and negative-predicate probes: replacing
  boxes, using random boxes, swapping subject/object roles, or using negative
  or contradictory candidate predicates must reduce verifier score by at least
  0.08 absolute on average.
- Residual over priors/text: report correlation, rank agreement, or regression
  residual against prior-only and text-only scores. Passing requires residual
  visual signal after accounting for object-pair priors and text similarity.
- Visual-ablation control: mask, shuffle, or replace visual tokens while
  preserving candidate identity. Full verifier scores must exceed the
  visual-ablation control under the pre-registered diagnostic margin.
- Candidate-negative control: expose the same candidate identities but assign
  no positive recovery support; this isolates candidate exposure from visual
  evidence.
- Hidden-positive ranking: report top-k hit rate, rank percentile, or MRR
  against split-safe hidden-positive proxies, with head/body/tail and
  object-pair-frequency breakdowns.

Gate baselines and controls:

- Required downstream controls remain observed-only, prior-only, text-only,
  visual-ablation, and candidate-negative.
- CLIP patch-pooling is a weak visual-proxy baseline for this gate, not claim
  evidence that relation facts are verified.
- Grounded VLM prompt probing is diagnostic-only and cannot provide training
  targets or replace the verifier gate.

Acceptance rule:

- Pass: all numeric verifier thresholds above pass on the validation diagnostic
  protocol, and failure cases are reported by head/body/tail band.
- Fail: any threshold failure blocks visual-evidence claim interpretation from
  the full EG-PLR matrix. Full training may still test the partial-label
  recovery pipeline, candidate exposure, or implementation readiness, but not
  the claim that visual evidence filters missing predicates.
- Inconclusive: insufficient body/tail diagnostic coverage, unstable
  perturbation construction, or leakage/provenance uncertainty yields
  `does_not_test_visual_evidence_claim`.

These diagnostics are not official VG metrics and cannot support the hypothesis
without the required PredCls mR/R and control evidence.

## Future-Gated Grounded VLM Relation Representation Diagnostic Protocol

This protocol is diagnostic-only and requires a future reviewer precheck plus a
Research Lead decision before any implementation, artifact generation, training
target, or claim-supporting use. It is intended to evaluate whether a grounded
VLM contains an effective relation representation or visual relation-evidence
signal for a marked subject-object pair.

Diagnostic setup:

- Input: image with subject and object boxes explicitly marked, the candidate
  predicate `q`, subject/object category names, and a fixed pair-marked prompt
  template.
- VLM query: ask whether `q` is visually supported for the marked
  subject-object pair in the image.
- Comparison target: the current lightweight verifier score for the same
  relation-instance candidate identity.
- Heatmap: compute occlusion or patch-deletion score-drop over image regions.
  A region is evidence only when masking or deleting it lowers the VLM or
  verifier support score for `q`.
- Raw attention maps: allowed only as auxiliary visualization beside the
  score-drop heatmap. Raw attention must not be treated as evidence that the
  model used the correct relation cue.

Feasibility acceptance checks:

- Model-load feasibility: the selected VLM, tokenizer/processor,
  weights, revision or checksum, device, dtype, and runtime must load and run
  on a pre-registered small diagnostic subset without changing OpenSGG data,
  labels, evaluator, or metrics.
- Pair-marked prompt stability: VLM scores or labels must be stable across
  pre-registered prompt paraphrases and box-marking styles. Large variance
  marks the VLM relation-representation diagnostic as unstable.
- VLM/verifier agreement: report rank correlation, top-k agreement, or
  binary agreement between VLM outputs and the lightweight verifier on the
  same candidate identities, with head/body/tail breakdowns.
- Occlusion score-drop localization: score drops should concentrate on the
  subject box, object box, union box, or relation-relevant context regions
  rather than unrelated background. Report the fraction of score-drop mass
  inside subject/object/union masks and a qualitative failure gallery.
- Prompt sensitivity: report sensitivity to predicate wording, negated prompts,
  swapped subject/object descriptions, and relation-breaking prompt variants.
  A VLM that follows wording more than marked visual evidence does not provide a
  viable relation representation signal for this use.
- Prior/text residual: after controlling for train object-pair priors and
  text-only predicate similarity, VLM outputs should retain residual
  agreement with visual verifier evidence or occlusion-localized score drops.
  If prior-only or text-only scores explain the VLM output, the diagnostic does
  not support the VLM relation-representation path.

Claim boundary:

- Grounded VLM outputs, prompt answers, raw attention maps, and
  occlusion/patch-deletion heatmaps cannot replace PredCls mR/R, the
  observed-only baseline, the full control matrix, prior-only/text-only
  controls, or visual-ablation controls.
- BLIP yes/no answers, Qwen download or load status, prompt parseability,
  raw attention, and heatmaps without score-drop controls are feasibility or
  visualization evidence only; they are not relation-evidence claim support.
- This protocol does not approve VLM distillation, VLM-derived `soft_target`,
  VLM-derived `negative_weight`, new model code, new
  training artifacts, or any implementation gate.
- If this VLM relation-representation path is later proposed as
  claim-supporting method evidence, the hypothesis or experiment spec must be
  revised as needed, Reviewer Agent must precheck it, and Research Lead must
  record an explicit approval in `research/decision.md`.

## Candidate And Artifact Policy

Required artifacts before implementation or execution resumes:

- `candidate_manifest.json`: candidate source, generating split, predicate IDs,
  candidate counts per relation, feature families enabled, relation-instance
  identity fields, candidate identity hash, and checksum.
- `visual_evidence_manifest.json`: verifier source, feature source, subject/
  object/union pooling policy, relation-conditioned query/scoring policy,
  split policy, perturbation diagnostic policy, and checksum.
- `verifier_diagnostic_manifest.json`: train-only diagnostic row source,
  factual/counterfactual generation policy, candidate identity checksum,
  subject/object/union/context/geometry input policy, approved feature families,
  forbidden feature families, and checksum.
- `verifier_diagnostic_scores_train.jsonl`: train-only factual,
  relation-breaking, relation-preserving, wrong-box, random-box, swapped-role,
  negative-predicate, prior-only, text-only, visual-ablation, candidate-negative,
  CLIP-proxy, and hidden-positive diagnostic scores.
- `verifier_diagnostic_thresholds_val.json`: val-only thresholds and pass/fail
  decisions for the +0.10 factual gap, 0.05 or 80% preserving stability, 0.08
  sensitivity drop, prior/text residual, visual-ablation, and hidden-positive
  ranking criteria.
- `partial_label_training_manifest.json`: `e_vr`, `soft_target`,
  `negative_weight`, source split, excluded splits, selected validation
  hyperparameters, and checksum.
- `hidden_proxy_manifest.json`: proxy construction rule, source split,
  predicate IDs, object-pair counts, per-band counts, and leakage audit.
- `predicate_band_table.csv`: fixed predicate ID, predicate name, train count,
  frequency rank, band, candidate coverage count, and coverage ratio.

Candidate proposal and visual evidence scoring must use train annotations and
train-safe feature artifacts only. Validation may choose thresholds, candidate
count, loss weights, and checkpoint selection. Test may be evaluated only after
all candidate, evidence, threshold, and checkpoint choices are frozen.

Hidden-positive proxy construction may hide one observed predicate for a
relation during diagnostic scoring or use pre-registered semantic predicate
pairs from an approved map, but the proxy source split must be recorded. Proxy
and manifest labels must never be appended to official VG ground truth.

Hidden proxy quality gates:

- report proxy counts by head/body/tail;
- report whether the proxy is head-biased;
- if body+tail proxy rows are fewer than 500 total or fewer than 10 predicates,
  ranking diagnostics are insufficient for long-tail interpretation;
- proxy diagnostics alone cannot support the main hypothesis without official
  VG PredCls mR/R gains.

## Long-Tail And Candidate Coverage Analysis

Frequency source: `data/VisualGenome/predicate_frequencies.json`.
Predicate vocabulary source: `data/VisualGenome/rel.json` and the
`predicate_names` array in `predicate_frequencies.json`.

Band definition:

- Sort the 50 foreground predicates by train frequency descending.
- Head: top 20% (10 predicates).
- Body: next 40% (20 predicates).
- Tail: final 40% (20 predicates).
- Materialize the resolved mapping in `predicate_band_table.csv` before
  implementation begins. The band table is immutable for this experiment.

Required reporting:

- per-band mR@50/mR@100;
- per-band R@50/R@100;
- per-band hidden-positive proxy hit rate;
- per-band prediction mass;
- per-band evidence-score distribution;
- per-predicate deltas and confidence intervals across seeds;
- candidate coverage count and coverage ratio by predicate and band.

Candidate coverage sufficiency:

- Body coverage is sufficient only if at least 80% of body predicates have at
  least one train-generated candidate and body candidate rows cover at least
  20% of body relation instances in the train split.
- Tail coverage is sufficient only if at least 60% of tail predicates have at
  least one train-generated candidate and tail candidate rows cover at least
  10% of tail relation instances in the train split.
- If body coverage is insufficient, the experiment cannot claim body
  robustness even if overall metrics improve.
- If tail coverage is insufficient, the experiment cannot claim tail
  robustness; allowed conclusions are limited to overall PredCls behavior,
  head/body behavior if sufficiently covered, and a coverage-limited audit.
- If both body and tail coverage are insufficient, the run does not test the
  long-tail hypothesis and must be labeled `does_not_test_hypothesis` for the
  long-tail claim.

## Predicate Frequency Analysis

- Per-predicate table: train frequency, band, baseline R@50/R@100, baseline mR
  contribution, EG-PLR R@50/R@100, EG-PLR mR contribution, delta, candidate
  coverage count, candidate coverage ratio, and mean evidence score.
- Bias analysis: compare top-k prediction distribution against train predicate
  frequency distribution for observed-only, EG-PLR, prior-only, and text-only.
- Coverage analysis: report candidate availability and evidence-score
  distribution by predicate band; missing tail coverage is a blocking
  interpretation risk.
- Object-pair prior domination: report whether evidence scores or predictions
  are strongly explained by train object-pair priors. If prior-only matches
  full EG-PLR within the evidence threshold, the visual-verification claim is
  weakened or rejected.
- Expected frequency-dependent behavior: improvements should concentrate in
  body and tail predicates, while head predicates should stay within the
  hypothesis degradation bound.

## Expected Evidence

Evidence that supports the hypothesis:

- The pre-training predicate-aware verifier diagnostic gate passes: factual
  score exceeds relation-breaking score by at least +0.10 mean, relation-
  preserving perturbations remain within 0.05 mean score or preserve at least
  80% top-k rankings, wrong-box/random-box/swapped-role/negative-predicate
  probes drop by at least 0.08 mean, and residual signal remains beyond
  prior-only and text-only controls.
- Full EG-PLR improves PredCls mR@100 by at least +1.0 absolute point over the
  observed-only project-internal PredCls baseline or checkpoint-backed project
  baseline under the same protocol.
- Tail mR@100 improves by at least +2.0 absolute points or body+tail averaged
  mR@100 improves by at least +1.5 absolute points, and the relevant candidate
  coverage thresholds are met.
- Overall PredCls R@100 drops by no more than -0.5 absolute point.
- Hidden-positive proxy ranking improves by at least +5% relative, and the
  improvement appears in sufficiently covered body/tail predicates.
- Full EG-PLR exceeds prior-only, text-only, visual-ablation, candidate-
  negative, and no-counterfactual/no-consistency controls by at least +0.5
  absolute mR@100 or by the pre-registered ranking diagnostic margin.
- Full EG-PLR exceeds the weak CLIP patch-pooling proxy, prior-only, text-only,
  visual-ablation, and candidate-negative controls under the registered
  diagnostic and full-matrix criteria.
- Equal-capacity observed-only control does not match the EG-PLR improvement
  when EG-PLR adds trainable capacity.

Evidence that weakens the hypothesis:

- Overall mR improves but gains are concentrated in head predicates.
- Hidden-positive ranking improves but official VG mR/R does not.
- Full EG-PLR only matches prior-only, text-only, visual-ablation, candidate-
  negative, no-counterfactual/no-consistency, or equal-capacity controls.
- Evidence scores track object-pair priors so strongly that visual
  relation-conditioned information appears marginal.
- The verifier gate passes only for head predicates or only for a weak CLIP
  patch-pooling proxy, with body/tail or hidden-positive diagnostics weak.
- VLM prompt probes or score-drop heatmaps look plausible but fail prompt
  stability, prior/text residual, or wrong-box/swap controls.
- Candidate coverage is too sparse for one target band, limiting that band's
  interpretation.

Evidence that rejects the hypothesis:

- Overall PredCls mR@100 improves by less than +1.0 absolute point.
- Tail PredCls mR@100 improves by less than +2.0 absolute points and body+tail
  averaged PredCls mR@100 improves by less than +1.5 absolute points when
  candidate coverage is sufficient.
- Overall PredCls R@100 drops by more than -0.5 absolute point.
- Prior-only, text-only, visual-ablation, candidate-negative,
  no-counterfactual/no-consistency, or equal-capacity controls match or exceed
  the full EG-PLR condition within the evidence-control threshold.
- The pre-training verifier gate fails any required visual fact-sensitivity
  threshold: factual-vs-breaking gap below +0.10, preserving instability beyond
  0.05 mean or below 80% top-k preservation, wrong-box/random-box/swapped-role/
  negative-predicate drop below 0.08, no residual beyond prior-only/text-only,
  or visual-ablation/candidate-negative controls matching the full verifier.
- Hidden-positive proxy ranking fails to improve.
- Visual evidence is not relation-conditioned, is absent from training
  targets, or is replaced by semantic/text similarity as the final evidence
  source.
- Any gain depends on changed VG labels, changed evaluator semantics, filtered
  failures, random initialization, tiny-slice smoke checks, no-checkpoint runs,
  test-label leakage, or SGDet official-parity evidence treated as PredCls
  official reproduction.

Evidence that does not test the hypothesis:

- Runs without a compatible recorded checkpoint when claiming baseline
  evidence.
- Tiny-slice, single-image, shortened-epoch, or single-seed pilot runs used as
  performance evidence.
- SGCls/SGDet-only results without locked PredCls evidence.
- Changed dataset split, label set, evaluator, metric semantics, or failure
  filters.
- Hidden-positive proxies that leak test labels into training, candidate
  proposal, visual verification, threshold selection, or checkpoint selection.
- Comparisons where baseline and EG-PLR differ in model family, training
  budget, preprocessing, checkpoint initialization, seed set, evaluator, or
  checkpoint-selection rule.
- Text/semantic retrieval used as the final verifier rather than only proposal
  or text-only control.
- Full EG-PLR matrix results used for a visual-evidence claim before the
  predicate-aware verifier gate passes.
- Full training after a failed verifier gate, unless interpreted only as a
  partial-label recovery pipeline or implementation audit.
- Grounded VLM answers, prompt outputs, raw attention maps, or
  occlusion/patch-deletion heatmaps used as training targets or
  claim-supporting evidence without a future reviewer precheck and explicit
  Research Lead decision.
- BLIP yes/no outputs, Qwen download status, VLM prompt answer parseability,
  raw attention, or heatmaps without score-drop controls used as relation-
  evidence claim support.
- Body/tail claims when the relevant candidate coverage sufficiency threshold
  is not met.

## Reviewer Precheck Requirements

- Confirm the v2 hypothesis gate for `EG-PLR-PredCls-VG-001` is approved in
  `research/decision.md`.
- Confirm the prior stale probability/calibration framing is removed from the
  experiment claim and that calibration metrics are future-gated diagnostics
  only.
- Confirm each planned run has exactly one baseline/provenance label from this
  spec and that SGDet official-parity evidence is not used as PredCls official
  reproduction.
- Confirm checkpoint initialization source, fairness rationale, load
  diagnostics, and leakage limitation are recorded before implementation.
- Confirm candidate proposal, visual evidence scoring, partial-label target
  construction, threshold selection, hidden diagnostics, checkpoint selection,
  and final test evaluation obey the split policy.
- Confirm the predicate-aware verifier diagnostic gate is pre-training,
  train-only for artifact generation, val-only for threshold selection, and
  blocks visual-evidence claim interpretation if it fails.
- Confirm verifier candidate identity preserves
  `image_id + relation_index + subject_id + object_id + p_obs + q` across
  factual, counterfactual, ablation, prior/text, candidate-negative, and
  hidden-positive diagnostic rows.
- Confirm verifier inputs are limited to approved subject/object/union/context
  tokens plus geometry, with depth/mask/pose or other scene cues future-gated
  unless already approved.
- Confirm prior-only, text-only, visual-ablation, candidate-negative,
  no-counterfactual/no-consistency, and equal-capacity controls are implemented
  as controls, not alternative claims.
- Confirm hidden-positive proxy and hidden-manifest ranking are diagnostic only
  and do not alter VG label/evaluator semantics.
- Confirm object-pair prior domination checks and hidden/proxy diagnostics are
  diagnostic-only.
- Confirm any grounded VLM relation-representation or heatmap work is
  future-gated diagnostic only, cannot replace PredCls mR/R or the
  observed-only/control matrix, and has not been promoted to a training target
  or implementation gate.
- Confirm BLIP yes/no outputs, Qwen download status, raw attention maps, and
  heatmaps without score-drop controls are not claim evidence.
- Confirm `predicate_band_table.csv`, candidate coverage thresholds, and
  coverage-limited conclusion rules are pre-registered.
- Confirm random-init, no-checkpoint, tiny-slice, all-zero, and pilot outputs
  cannot be reported as baseline reproduction or support evidence.

## Reproducibility Requirements

- Shared runtime context: `research/runtime_environment.md`.
- Record commands, config files, CLI overrides, git commit, conda/pip
  environment, CUDA/PyTorch versions, GPU model, random seeds, and wall-clock
  budget.
- Record checkpoint path, checksum, source/provenance, load diagnostics, and
  missing/unexpected keys.
- Record dataset file checksums or stable metadata for `train.json`,
  `val.json`, `test.json`, `rel.json`, and `predicate_frequencies.json`.
- Save raw metric JSON, per-predicate CSV, `predicate_band_table.csv`,
  head/body/tail summary, candidate manifest, visual evidence manifest,
  verifier diagnostic manifest, train diagnostic score rows, val diagnostic
  thresholds, partial-label training manifest, hidden-positive ranking
  artifacts, coverage table, perturbation diagnostics, object-pair prior
  domination diagnostics, and train/eval logs.
- Save pre-training verifier-gate outputs: factual-vs-breaking gap table,
  relation-preserving stability table, wrong-box/random-box/swapped-role/
  negative-predicate sensitivity table, prior-only and text-only residual
  analysis, visual-ablation and candidate-negative comparisons, CLIP
  patch-pooling weak-proxy baseline report, hidden-positive ranking by
  head/body/tail, object-pair-frequency breakdown, pass/fail decision, and
  failure gallery.
- For any future-approved grounded VLM relation-representation diagnostic,
  record VLM model identity, weight source/checksum or revision, prompt
  templates, box-marking policy, sampled candidate identities, VLM outputs,
  prompt-sensitivity results, VLM/verifier agreement, occlusion or
  patch-deletion score-drop maps, raw-attention visualization status if used,
  prior/text residual diagnostics, and explicit `diagnostic_only=true` claim
  boundary metadata.
- Report failed, inconclusive, all-zero, tiny-slice, no-checkpoint,
  random-init, and protocol-mismatch runs explicitly; do not remove failed
  samples or hide protocol mismatches.

## Blocking Design Risks

- Official EGTR PredCls reproduction parity is not established; official
  reproduction claims remain deferred unless separately proven under EGTR
  PredCls task/protocol parity.
- Using a VG-trained SGDet checkpoint as shared PredCls initialization is fair
  only for within-protocol project comparison, not for official reproduction.
- Hidden-positive proxies may not correspond to truly visible missing
  relations, so they cannot replace official VG mR/R evidence.
- Tail or body candidate coverage may be too sparse to test the target
  long-tail claim; coverage-insufficient runs must limit their conclusions.
- The visual verifier may still encode language or object-pair priors rather
  than relation-conditioned visual evidence; prior-only, text-only, visual-
  ablation, perturbation, and object-pair domination diagnostics are mandatory.
- The verifier gate may fail even if the downstream full matrix improves. In
  that case, the result can support only partial-label recovery or pipeline
  behavior, not a visual-evidence claim.
- Perturbation diagnostics may be expensive or only approximate. If only the
  lower-cost shuffle/noise proxy is feasible, visual-grounding claims must be
  limited accordingly.
- If EG-PLR adds trainable capacity, the equal-capacity observed-only control is
  mandatory before any claim-supporting comparison.
