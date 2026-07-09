# Reviewer Precheck Before Implementation Gate

## Review Phase

implementation-spec precheck

This review checks whether `research/implementation_spec.md` is safe to send to
the Research Lead for the implementation gate. It does not approve the
implementation gate, does not edit `research/decision.md`, and does not inspect
`research/workflow_state.json`.

## Review Scope

- Agent instructions:
  - `AGENTS.md`
  - `.codex/agents/reviewer_agent.md`
  - `.codex/agents/coding_agent.md`
- Research chain:
  - `research/idea.md`
  - `research/hypothesis.md`
  - `research/experiment_spec.md`
  - `research/implementation_spec.md`
  - `research/decision.md`
- Baseline/provenance documents consulted:
  - `reproduction/README.md`
  - `reproduction/baselines/egtr/status.md`
  - `reproduction/baselines/egtr/checkpoint_manifest.md`
  - `reproduction/baselines/egtr/eval_protocol.md`
  - `reproduction/baselines/egtr/parity_report.md`
  - `docs/reproduction/baseline_matrix.md`
  - `docs/reproduction/evidence_gates.md`

## Summary

`research/implementation_spec.md` is sufficiently constrained for Research Lead
implementation-gate consideration. It maps each approved code change to a
specific requirement from the approved `research/experiment_spec.md`, keeps the
claim bounded to project-internal EGTR PredCls rather than official EGTR
PredCls reproduction, preserves Visual Genome labels and evaluator semantics,
and gives the Coding Agent explicit stop-and-report conditions for protocol
mismatches, checkpoint loading failure, leakage, infeasible controls, and
insufficient allowed file scope.

The spec still does not authorize code edits by itself. `research/decision.md`
currently records only the approved experiment gate and states that the
implementation gate is not approved. Coding Agent remains blocked until the
Research Lead explicitly records implementation-gate approval in
`research/decision.md`.

## Implementation-Spec Checks

### Mapping To Approved Experiment Requirements

Pass. Each allowed implementation change in the table is tied to an approved
experiment requirement: predicate bands and coverage, split-safe candidates and
posterior manifests, continuous posterior targets, EGTR partial-label loss,
matched condition configs, run-plan/protocol guardrails, per-band metrics,
hidden-proxy diagnostics, and artifact collection. These requirements are all
present in `research/experiment_spec.md`.

No new innovation point appears in the implementation spec without an approved
hypothesis/experiment anchor. The EC-PPL mechanism remains the same continuous
posterior partial-label supervision described in the approved hypothesis and
experiment spec.

### Allowed File Specificity

Pass. The allowed files are concrete and scoped to dataloader augmentation,
EGTR method/loss plumbing, condition configs, analysis/protocol scripts, and
focused tests. The only model files allowed are `src/methods/egtr_method.py`
and `src/modules/egtr/egtr.py`, and the spec limits those edits to relation
partial-label loss plumbing while forbidding object loss, box loss, evaluator
output, label indexing, SGDet official-parity adapter, and observed-only
default behavior changes.

The generic `data/dataloaders/coco.py` hook is acceptable because the spec
requires it to be minimal, train-split gated, and non-mutating with respect to
original labels, relation annotations, boxes, object labels, and evaluator
inputs.

### Forbidden Dataset, Evaluator, Metric, And Baseline Side Effects

Pass. The implementation spec explicitly forbids changing:

- Visual Genome labels and ground-truth annotations;
- train/val/test split semantics;
- evaluator semantics and metric definitions;
- baseline filtering rules;
- `data/VisualGenome/train.json`, `val.json`, `test.json`, `rel.json`, and
  `predicate_frequencies.json`;
- `lib/evaluation/sg_eval.py` unless the Research Lead revises the spec;
- reproduction baseline evidence under `reproduction/baselines/*`;
- `research/hypothesis.md` and `research/experiment_spec.md`.

It also preserves the experiment-spec boundary that hidden proxies and hidden
manifests are diagnostic-only and must not be appended to official VG ground
truth.

### Stop-And-Report Conditions

Pass. The implementation spec requires Coding Agent to stop and report if:

- EGTR PredCls mode is absent or incompatible with the approved evaluator;
- shared checkpoint initialization cannot be loaded with diagnostics;
- train-only candidate generation would require val/test labels;
- prior-only, text-only, or visual-ablation controls cannot be implemented with
  matched candidate sets and capacity constraints;
- candidate coverage thresholds cannot be computed;
- EC-PPL would require evaluator, label, GT, or metric changes;
- the approved file list is insufficient.

These cover the requested EGTR PredCls absence, checkpoint load, leakage, and
controls-infeasible failure modes. They also protect against the main
reproduction risk shown by EGTR provenance: current verified evidence supports
official-parity SGDet evaluation, not official EGTR PredCls reproduction.

### Tests And Checks

Pass. The required tests cover the important implementation risks:

- target injection and split gating:
  `tests/dataloaders/test_partial_posterior_augmentor.py`;
- partial-label loss behavior:
  `tests/modules/test_egtr_partial_label_loss.py`;
- artifact schema, predicate bands, coverage, source splits, and leakage:
  `tests/analysis/test_ecppl_artifacts.py`;
- protocol guardrails, checkpoint/run-plan labels, random-init and single-seed
  claim boundaries:
  `tests/analysis/test_ecppl_protocol_checks.py`.

The smoke checks are correctly limited to dry-run or protocol validation, and
the spec states that one-batch or tiny-slice model runs must remain
`pipeline_smoke_only` or `implementation_audit`.

### Risk Of Innovation Entering Code Without Gate

Pass. The spec repeatedly states that it authorizes implementation planning
only until `research/decision.md` records Research Lead approval of the
implementation gate. It also tells Coding Agent not to add unapproved modules,
losses, data pipelines, metrics, or filters and not to change the hypothesis or
experiment design from code.

The remaining practical risk is that the posterior artifact/model details may
prove harder to realize than expected. The spec handles this as a stop-and-
report condition rather than allowing Coding Agent to invent a new method.

### Support For Experiment Runner Provenance

Pass. The output artifact list and run-plan/protocol scripts are sufficient for
Experiment Runner to populate `research/results.md` later with:

- raw train/eval logs;
- checkpoint path, checksum, and load report;
- official PredCls metric JSON;
- per-predicate and head/body/tail metrics;
- candidate coverage;
- hidden-proxy ranking diagnostics;
- posterior calibration;
- failure/deviation table;
- baseline labels and protocol-check outputs.

The spec does not allow missing runs, random-init runs, no-checkpoint runs,
single-seed pilots, or tiny-slice checks to be summarized as successful
claim-supporting evidence.

## Remaining Blocking Issues

None.

## Non-Blocking Risks To Carry Forward

- If the repository lacks a faithful EGTR PredCls path, implementation must
  stop at `protocol_mismatch`.
- If the shared EGTR checkpoint cannot be loaded cleanly for the PredCls setup,
  implementation must stop at `checkpoint_unavailable` or an equivalent
  non-evidence status.
- If body/tail candidate coverage cannot meet the approved sufficiency
  thresholds, later conclusions must be coverage-limited even if code runs.
- If EC-PPL adds trainable capacity, the equal-capacity observed-only control
  remains mandatory.
- Any result from smoke, tiny-slice, random-init, no-checkpoint, or shortened
  runs remains non-evidence and must not be used to support the hypothesis.

## Recommendation

accept-to-continue

No implementation-spec blocking issues remain. The implementation gate can be
considered by the Research Lead, and if the Research Lead approves it in
`research/decision.md`, Coding Agent may proceed within the exact file and
behavior boundaries in `research/implementation_spec.md`.

## Implementation Spec Generator Extension Precheck

### Review Phase

implementation-spec generator-extension precheck

This review checks the revised `research/implementation_spec.md` after the
Research Lead added a narrow train-only posterior candidate generator
extension. It does not approve the implementation gate by itself, does not edit
`research/decision.md`, does not write code, and does not inspect
`research/workflow_state.json`.

### Review Scope

- Agent instructions:
  - `AGENTS.md`
  - `.codex/agents/reviewer_agent.md`
- Research chain:
  - `research/idea.md`
  - `research/hypothesis.md`
  - `research/experiment_spec.md`
  - `research/implementation_spec.md`
  - `research/decision.md`
  - `research/review.md`

### Summary

The generator extension is sufficiently narrow to proceed to a Coding Agent
implementation slice after Research Lead records explicit post-review approval
in `research/decision.md`. The revised spec authorizes a new isolated file,
`tools/analysis/export_ecppl_train_posterior_candidates.py`, plus a focused
test file, instead of broadening access to legacy exploratory exporters or model
code. The extension directly addresses the previous stop reason,
`approved file list insufficient`, while preserving the approved experiment
claim boundary: train-only candidate/posterior artifacts for EC-PPL and matched
controls, not evaluator changes, label changes, or baseline reproduction
claims.

### Train-Only Split Safety

Pass. The approved generator interface requires `metadata.source_split=train`
and row-level `source_split=train`, and it forbids validation/test labels,
test-derived co-occurrence, test hidden positives, and validation calibration
inside the generator. Validation use is correctly deferred to the Experiment
Runner stage as a separate calibration/selection artifact.

The stop-and-report conditions are also strong enough: if a needed input
artifact lacks explicit train provenance, checksum, compatible schema, or
row-level split evidence, Coding Agent must stop instead of inferring safety.
This is the right boundary for leakage control because it makes provenance an
input contract, not a post-hoc claim.

### Ban On Reusing The Legacy Exporter

Pass. The prohibition on modifying or reusing
`tools/analysis/export_partial_posterior_candidates.py` is reasonable and
methodologically necessary. The old exporter is explicitly treated as
exploratory, and the approved experiment requires full-VG train-only artifacts
with claim-supporting provenance. Keeping the extension in a new
`export_ecppl_train_posterior_candidates.py` file avoids accidental promotion
of paths such as `partial_posterior_candidates_reltr_test5000` and keeps the
implementation diff auditable.

### Artifact Contract And Claim Support

Pass, with one non-blocking implementation risk. The required output contract
contains the fields needed by downstream loaders and manifest checks:

- source split at metadata and row level;
- generation scope and method;
- candidate and posterior source policies;
- source artifacts and claim boundary;
- subject/object/observed/candidate predicate identity;
- `positive_posterior` and `negative_weight`;
- rank within relation;
- provenance checksums;
- control outputs sharing the same candidate identity.

The spec also requires default output under `outputs/q_vprs/ecppl/` and forbids
default paths containing `test5000`, `reltr_test`, `val`, or `test`. This is
sufficient for later `candidate_manifest.json`,
`posterior_training_manifest.json`, and split-leakage audit scripts to decide
whether an artifact is eligible for claim-supporting training.

The remaining risk is practical rather than conceptual: the repository may not
currently contain train-only feature artifacts rich enough to compute the full
posterior. The spec handles this correctly by requiring a concrete
missing-artifact stop report instead of falling back to exploratory test-split
features. This is not blocking for the generator implementation slice.

### Baseline Fairness And Controls

Pass. The extension does not change the observed-only baseline, evaluator,
checkpoint policy, seed set, training budget, or metric definitions. It requires
the same candidate set across EC-PPL, prior-only, text-only, visual-ablation,
and candidate-negative controls, which is necessary to isolate the effect of
the continuous posterior rather than candidate exposure. The equal-capacity
condition remains governed by the broader implementation spec if EC-PPL adds
trainable capacity.

### Dataset, Evaluator, And Reproducibility

Pass. The generator may read `data/VisualGenome/train.json`, `rel.json`, and
`predicate_frequencies.json` as read-only sources, and it must not write under
`data/VisualGenome/`. The extension does not authorize changes to
`lib/evaluation/sg_eval.py`, VG labels, VG ground truth, evaluator semantics,
metric definitions, or baseline filtering. It also preserves the claim boundary
that the project-internal PredCls comparison is not an official EGTR PredCls
reproduction.

The proposed test file,
`tests/analysis/test_ecppl_train_posterior_export.py`, plus the existing
manifest and leakage tests, is the right verification surface for synthetic
split-leakage checks, schema validation, field range checks, default path
checks, and control-candidate identity checks.

### Remaining Blocking Issues

None for the generator extension.

### Required Follow-Up Before Coding

Research Lead must update `research/decision.md` to record explicit approval of
the generator extension after this precheck. Without that decision entry, the
new exporter remains pending despite this recommendation.

### Non-Blocking Risks To Carry Forward

- If train-only feature artifacts are missing, Coding Agent must produce a
  missing-artifact stop report rather than use legacy `test5000`, val, or test
  artifacts.
- If the generated candidate coverage is too weak for body/tail predicates,
  later conclusions must be coverage-limited.
- If posterior values cannot be produced without validation/test calibration,
  the generator must emit only safe train-derived artifacts or stop; validation
  calibration belongs to a later artifact.
- Claim-supporting training remains downstream of manifest, checksum,
  leakage-audit, protocol-check, and Research Lead approval steps.

### Recommendation

accept-to-continue-generator-extension

The revised implementation spec can proceed to a focused Coding Agent slice for
`tools/analysis/export_ecppl_train_posterior_candidates.py` and
`tests/analysis/test_ecppl_train_posterior_export.py`, once Research Lead
records the post-review approval in `research/decision.md`.

## Train Posterior Source Builder Precheck

### Review Phase

implementation-spec train-posterior-source-builder precheck

This review checks the revised `research/implementation_spec.md` after the
Research Lead added a narrow Train-Only Posterior Source Builder Interface. It
does not approve the implementation gate by itself, does not edit
`research/decision.md`, does not write model code, does not modify data or
evaluator files, and does not inspect `research/workflow_state.json`.

### Review Scope

- Agent instructions:
  - `AGENTS.md`
  - `.codex/agents/reviewer_agent.md`
- Research chain:
  - `research/idea.md`
  - `research/hypothesis.md`
  - `research/experiment_spec.md`
  - `research/implementation_spec.md`
  - `research/decision.md`
  - `research/review.md`

### Summary

The Train-Only Posterior Source Builder Interface is sufficiently narrow to
enter a focused Coding Agent stage after Research Lead records explicit
post-review approval in `research/decision.md`. The proposed file,
`tools/analysis/build_ecppl_train_posterior_source.py`, is scoped to producing
the upstream train-only source artifact consumed by the already approved EC-PPL
exporter. It does not authorize model implementation changes, evaluator
changes, VG label changes, hidden-positive benchmark edits, or final
claim-supporting training/evaluation.

The interface improves the evidence chain because it fills the current gap
between train annotations/provenance-safe optional artifacts and
`partial_posterior_candidates_train.json`. Its contract is also consistent with
the approved EC-PPL hypothesis: continuous posterior targets are training
sources, not benchmark labels or post-hoc evaluation claims.

### Train-Only Split Safety

Pass. The builder is allowed to read `data/VisualGenome/train.json`,
`data/VisualGenome/rel.json`, and `data/VisualGenome/predicate_frequencies.json`
as read-only sources, but the spec explicitly requires reading only
`rel["train"]`. Access to `rel["val"]` or `rel["test"]` is defined as a
testable violation. This is the right split boundary for candidate construction
and posterior-source generation.

The required real-mode metadata also includes `source_split=train`,
`generation_scope=full_vg_train`, provenance, checksum, and
`claim_supporting_eligible=true` / `diagnostic_only=false`. Row-level
`source_split=train` is required as well. Together, metadata-level and row-level
split evidence are sufficient for the exporter, manifest builders, and leakage
audit to reject mixed-split or provenance-ambiguous artifacts.

### Ban On All-Split Exploratory Helpers

Pass. The implementation spec explicitly marks
`tools/analysis/evaluate_vg_learned_feature_posterior.py` and
`tools/analysis/evaluate_vg_penet_conditioned_reliability.py` as read-only for
this slice and forbids importing or reusing exploratory helpers whose
implementation reads all VG splits, including `read_vg_relations()` from the
learned-feature posterior probe.

This prohibition is sufficient for the precheck because it blocks the most
likely leakage path: reusing convenient diagnostic code that silently inspects
val/test annotations. The required tests should include import/path tripwires
or fixture-level failures proving that the source builder does not call those
helpers.

### Rule-Engineering And Co-Occurrence Prior Risk

Pass with a non-blocking risk. The builder does allow train-derived
object-pair/predicate structure and train-derived predicate frequencies for
candidate identity and prior/text-safe source columns. This does not by itself
turn the method into a hand-written rule system, because the approved experiment
already requires prior-only, text-only, visual-ablation, candidate-negative,
and shared-candidate controls. The key claim is not that train priors never
exist; it is that full EC-PPL must beat prior/text/visual-ablated controls and
show body/tail benefit under the fixed evaluator.

The remaining risk is interpretive: if no train-safe visual or relation-feature
artifact exists, the builder may only emit a prior/text-safe source artifact or
stop under strict provenance. Such an artifact can support implementation
plumbing and controls, but it cannot support a visual-evidence EC-PPL claim.
The spec handles this by requiring `visual_feature_status=missing`, deterministic
visual-ablation columns, explicit method/source policies, and
stop-and-report behavior for missing strict-provenance features.

### Output Schema And Reproducibility

Pass. The required source artifact schema is sufficient for downstream
reproducibility:

- metadata records schema version, train split, full-train generation scope,
  method, candidate-source policy, posterior-source policy, source artifacts,
  checksum, claim eligibility, diagnostic status, and claim boundary;
- rows record subject/object labels, observed predicate, candidate predicate,
  rank within relation, posterior score, negative weight, prior/text/visual
  ablation columns, and row-level train split;
- posterior and negative-weight values must be clipped or validated into
  `[0, 1]`;
- dry-run outputs are synthetic and explicitly non-claim-supporting;
- strict feature provenance stops on missing or unsafe required artifacts.

This is enough for the exporter to preserve shared candidate identity across
`full`, `prior_only`, `text_only`, `visual_ablation`, and
`candidate_negative` modes, and enough for manifest/coverage tooling to audit
candidate counts, predicate bands, source checksums, and claim boundaries.

### Baseline Fairness, Dataset/Evaluator Correctness, And Claim Support

Pass. The source builder does not alter the observed-only baseline, seed set,
checkpoint policy, evaluator, VG annotations, metric definitions, or
train/val/test split semantics. It also does not allow hidden proxies to enter
official VG ground truth. Therefore it does not weaken baseline fairness or
dataset/evaluator correctness.

The experiment can still support the EC-PPL claim only if later stages produce
claim-supporting full-VG train source artifacts, pass manifest/leakage/protocol
checks, and show that full EC-PPL exceeds observed-only plus prior/text/visual
ablated controls under the pre-registered PredCls metrics. This precheck
approves the source-builder interface, not the final claim.

### Remaining Blocking Issues

None for the Train-Only Posterior Source Builder Interface.

### Required Follow-Up Before Coding

Research Lead must update `research/decision.md` to record explicit approval of
this source-builder extension after this precheck. Without that decision entry,
Coding Agent remains blocked for
`tools/analysis/build_ecppl_train_posterior_source.py` and
`tests/analysis/test_ecppl_train_posterior_source.py`.

### Non-Blocking Risks To Carry Forward

- If no train-safe visual/relation feature artifact exists, the builder must
  stop in strict mode or emit only a clearly labeled prior/text-safe source.
- If posterior columns are dominated by object-pair co-occurrence, later
  prior-only/text-only/visual-ablation controls must limit or reject the EC-PPL
  claim.
- If candidate coverage is weak for body/tail predicates, later conclusions
  must be coverage-limited according to `research/experiment_spec.md`.
- If implementation requires importing all-split exploratory helpers, the
  Coding Agent must stop and report instead of adapting them.

### Recommendation

accept-to-continue-train-posterior-source-extension

The revised implementation spec can proceed to a focused Coding Agent slice for
`tools/analysis/build_ecppl_train_posterior_source.py` and
`tests/analysis/test_ecppl_train_posterior_source.py`, once Research Lead
records post-review approval in `research/decision.md`.

## Train Relation-Evidence Source Builder Precheck

### Review Scope

This review checks only the newly added `Pending Train-Only Relation-Evidence
Extension` section in `research/implementation_spec.md`. It was reviewed in
light of `AGENTS.md`, `.codex/agents/reviewer_agent.md`,
`research/runtime_environment.md`, `research/decision.md`,
`research/review.md`, and the approved EC-PPL idea, hypothesis, and experiment
chain. This precheck does not approve implementation, does not edit
`research/decision.md`, does not edit `research/implementation_spec.md`, does
not write code, and does not inspect or rely on `research/workflow_state.json`.

### Strengths

- The extension is narrow: one new relation-evidence builder, one focused test
  file, and limited protocol/manifest/exporter metadata plumbing. It does not
  authorize model-code edits, training/evaluation runs, data changes, evaluator
  changes, metric changes, or baseline-filter changes.
- The proposed builder addresses the exact blocker recorded in
  `research/decision.md`: current train artifacts are split-safe but have
  `visual_feature_status=missing`, while old RelTR, primitive-discovery, CLIP
  probe, test5000, val, test, and provenance-unknown artifacts remain
  ineligible for claim evidence.
- Split safety is strong enough for a focused implementation slice. Candidate
  identity must come from the approved train-only source; frontend cache inputs
  must be admitted through train-only manifests and per-file `source.split`
  checks; mixed cache directories require an explicit train-only allowlist; and
  val/test/unknown/test5000/reltr_test paths are rejection conditions.
- Artifact provenance is appropriate for reproducibility: the proposed schema
  requires source split, generation scope, encoder spaces, source checksums,
  row count/checksum support, row-level `source_split=train`, candidate identity
  hash preservation, and explicit claim boundary metadata.
- Baseline fairness and experimental isolation are preserved. The extension
  keeps the candidate set fixed, writes prior/text/visual fields needed for
  matched controls, and leaves the observed-only baseline, checkpoint policy,
  seeds, evaluator, VG labels, and metric semantics unchanged.

### Blocking Issues

None for the narrow pre-implementation relation-evidence builder interface.
Research Lead still must record explicit post-review approval in
`research/decision.md` before Coding Agent edits these files.

### Non-Blocking Risks

- The visual score to `positive_posterior` transform must be deterministic,
  train-only, and fully recorded in metadata. If implementation requires
  inventing tuned blend weights, thresholds, or calibration outside the
  approved val-only calibration stage, Coding Agent should stop and request a
  spec revision.
- The required-row code block lists `visual_delta_from_prior` but not
  `visual_ablation_posterior`, while the method boundary says the builder must
  write both `prior_posterior` and `visual_ablation_posterior`. Implementation
  should preserve the visual-ablation field explicitly so downstream controls
  remain auditable.
- The frontend cache directory is known to contain both train and val cache
  material, so the manifest allowlist and sampled per-file split checks must be
  real enforcement, not path naming alone.
- Frozen CLIP triplet compatibility may still be dominated by language or
  object-pair priors. The visual-evidence claim remains unsupported unless
  later full EC-PPL beats prior-only, text-only, visual-ablated, and
  candidate-negative controls under the approved PredCls protocol.
- If the frozen cache lacks sufficient spatial metadata for subject/object/union
  pooling, the builder should stop. Geometry-only evidence is not sufficient to
  mark `visual_feature_status=train_relation_evidence_available`.

### Recommendation

accept-to-continue-train-relation-evidence-extension

The pending extension is suitable for Research Lead gate consideration as a
narrow train-only relation-evidence source builder. If later implemented
exactly within this contract, it can supply the missing visual-evidence source
needed to test the EC-PPL claim; the claim itself still depends on downstream
manifest/leakage/protocol checks and the approved full PredCls comparisons.

## Train CLIP Projection Cache Builder Precheck

### Review Scope

This review checks only the newly added `Pending Train-Only CLIP Projection
Cache Extension` section in `research/implementation_spec.md`. It was reviewed
against `AGENTS.md`, `.codex/agents/reviewer_agent.md`,
`research/runtime_environment.md`, `research/decision.md`,
`research/review.md`, and the approved EC-PPL idea, hypothesis, and experiment
chain. This precheck does not approve implementation, does not edit
`research/decision.md`, does not edit `research/implementation_spec.md`, does
not write code, does not change data/evaluator/metrics, and does not inspect
or rely on `research/workflow_state.json`.

### Strengths

- The extension is correctly framed as an artifact-space alignment step, not a
  new model, loss, adapter, calibration stage, or result claim. Applying the
  frozen `openai/clip-vit-base-patch16` `visual_projection` is methodologically
  preferable to a learned adapter here because it adds no trainable capacity,
  no VG label fitting, and no equal-capacity-control confound by itself.
- Using CLIP's native projected 512-dimensional joint space is also cleaner
  than inventing 768-dimensional text hidden embeddings, which would require a
  new text-feature extraction policy, layer choice, pooling rule, and separate
  provenance contract. The proposed path reuses the already approved triplet
  text projection artifact and fixes only the image-side space mismatch.
- Split safety is well scoped: only explicit train frontend-cache manifests may
  be consumed; every input cache file must prove `source.split=train`; mixed
  cache directories require train-only allowlists; and val/test/unknown,
  `test5000`, and `reltr_test` inputs are hard rejection cases.
- Artifact provenance is strong enough for a focused Coding Agent slice. The
  proposed manifest records source split, input/output feature spaces,
  projection policy, projection source, projection-weight checksum, input
  manifest checksums, per-record input checksums, output shape, and a separate
  output directory that must not overwrite the original frontend cache.
- Baseline fairness is preserved because the extension does not touch model
  code, dataloaders, losses, configs, VG annotations, evaluator semantics,
  metric definitions, checkpoint policy, seed policy, or the observed-only
  baseline. It can only unblock the already approved relation-evidence builder
  by supplying same-space train patch features.

### Blocking Issues

None for the narrow train-only CLIP projection cache builder interface.
Research Lead still must record explicit post-review approval in
`research/decision.md` before Coding Agent edits these files.

### Non-Blocking Risks

- The implementation must record the exact CLIP weight source, local path or
  model revision if available, `projection_weight_sha256`, token order, CLS
  keep/drop policy, input feature key, and whether any CLIP post-layernorm was
  already applied before projection. If the cached 768-dimensional tokens are
  not compatible with the frozen `visual_projection` input expected by CLIP,
  the builder should stop or mark outputs diagnostic-only.
- L2 normalization after projection is necessary for meaningful cosine
  comparison with CLIP text embeddings. The tests require normalization, so the
  implementation should treat it as mandatory and record the normalization
  policy in metadata.
- The runtime exception for loading CLIP weights outside `hsg` is acceptable
  only as an offline artifact-generation workaround. Any base-Python,
  safetensors, or torch-version deviation must be written into artifact
  metadata and must not support GPU, training, or reproduction claims.
- The projected cache may be large, so manifest sharding, stable checksums, and
  no-overwrite behavior are reproducibility requirements, not cosmetic
  bookkeeping.
- This cache does not itself prove visual evidence. The visual-evidence claim
  remains blocked until the relation-evidence builder consumes the projected
  train cache, emits claim-eligible relation evidence with nonzero visual
  contribution, passes leakage/protocol checks, and downstream full PredCls
  runs beat prior-only, text-only, visual-ablated, and candidate-negative
  controls under the approved EC-PPL protocol.

### Recommendation

accept-to-continue-train-clip-projection-cache-extension

The pending extension is suitable for Research Lead gate consideration as a
narrow train-only frozen CLIP projection cache builder. If implemented exactly
within this contract, it can unblock the current 768-to-512 feature-space
mismatch without adding learned capacity or overclaiming result evidence.

## Diagnostic Hidden-Proxy Manifest Extension Precheck

### Review Scope

This review checks only the newly added `Diagnostic Hidden-Proxy Manifest
Extension` section in `research/implementation_spec.md`. It was reviewed
against `AGENTS.md`, `.codex/agents/reviewer_agent.md`,
`research/runtime_environment.md`, `research/decision.md`,
`research/review.md`, `research/hypothesis.md`,
`research/experiment_spec.md`, and the approved EC-PPL chain. This precheck
does not approve implementation, does not edit `research/decision.md`, does
not write code, does not modify data/config/evaluator/metric files, and does
not inspect or rely on `research/workflow_state.json`.

### Strengths

- The extension preserves the diagnostic-only boundary. The artifact is
  explicitly `artifact_role=hidden_proxy_diagnostic`,
  `diagnostic_only=true`, and `claim_supporting_eligible=false`, and the claim
  boundary states that proxy diagnostics alone cannot support the main
  hypothesis without official PredCls mR/R gains.
- The split policy is aligned with `research/experiment_spec.md`: train rows
  are training diagnostics only, val rows are model-selection diagnostics only,
  and test rows, test labels, test-derived proxy labels, and final-test
  predictions are forbidden before final model lock.
- The proposed files are narrow: one builder, one focused test file, and
  optional manifest/leakage-status plumbing. The section does not authorize
  model, dataloader, loss, config, training, calibration, final evaluation, or
  result-claim changes.
- The method boundary avoids modifying Visual Genome labels, ground truth,
  evaluator inputs, evaluator semantics, metric definitions, checkpoint policy,
  seed policy, or baseline filtering. Hidden rows remain a manifest for ranking
  diagnostics, not extra VG positives.
- The proxy construction rule is pre-registered and auditable: only
  multi-predicate object pairs from permitted train/val annotations can produce
  hide-one-observed-predicate rows, with row-level `source_split`,
  predicate-band metadata, per-split counts, per-band counts, and source
  checksums.

### Blocking Issues

None for this narrow pre-implementation hidden-proxy manifest builder
interface. Research Lead still must record explicit post-review approval in
`research/decision.md` before Coding Agent edits the proposed files.

### Non-Blocking Risks

- The val-only long-tail caveat should be interpreted as the full experiment
  quality gate, not only a row-count gate: if val body+tail proxy rows are
  fewer than `500` or cover fewer than `10` body/tail predicates, val-only
  hidden-proxy diagnostics are insufficient for long-tail interpretation.
- Val hidden-proxy diagnostics must not silently replace the fixed checkpoint
  selection rule, official validation mR@100 tie-breakers, threshold selection
  policy, or final-test lock. Any use beyond diagnostic ranking would require a
  separate Research Lead decision.
- Train+val aggregation is useful for coverage reporting, but interpretation
  must keep train and val rows separate whenever discussing model-selection
  evidence; plentiful train proxies cannot rescue sparse val diagnostics.
- If no multi-predicate object-pair proxies are found for a requested split,
  stopping is correct. Synthetic placeholders or relaxed single-predicate
  proxies would weaken the diagnostic boundary and should remain disallowed.
- This artifact can support only hidden-positive ranking diagnostics and
  artifact completeness checks. It cannot support official benchmark claims,
  baseline reproduction claims, or conclusions about body/tail robustness
  without the approved PredCls training/evaluation evidence.

### Recommendation

accept-to-continue-hidden-proxy-manifest-extension

The pending extension is safe to send to Coding Agent after Research Lead gate
approval, provided implementation keeps the manifest diagnostic-only,
test-free before final lock, and strictly separate from VG ground truth,
evaluator semantics, and official benchmark claims.

## EC-PPL Methodology Consistency Audit

### Review Scope

This audit revisits the current EC-PPL artifact chain after inspecting the
training injection path and posterior-source implementation. It specifically
checks whether the implemented path can support the method claims in
`research/idea.md`, `research/hypothesis.md`, and `research/experiment_spec.md`.
It does not evaluate model performance and does not change VG labels, ground
truth, evaluator semantics, or metric definitions.

### Blocking Issues

- [P0] Relation-conditioned visual evidence is not preserved at training
  injection time. `train_relation_evidence_source.json` is built per
  `image_id + relation_index`, but
  `tools/analysis/export_ecppl_train_posterior_candidates.py` exports only
  `subject_label`, `object_label`, `observed_predicate`,
  `candidate_predicate`, and `rank_within_relation`. Then
  `data/dataloaders/partial_posterior.py` indexes candidates only by
  `(subject_label, object_label, observed_predicate)`. This can mix posterior
  rows across different image/relation instances with the same object-pair
  labels. Until fixed, EC-PPL cannot claim relation-conditioned visual
  evidence in the training loss.
- [P0] The current implementation does not match the phrase "learned
  continuous posterior". The initial source uses a fixed
  `0.85 * pair_prior + 0.15 * global_prior` score, and the relation-evidence
  source uses a fixed `(visual_ablation + visual_score) / 2` fusion. This is a
  deterministic evidence score, not a learned or calibrated reliability
  posterior.
- [P1] Candidate selection is currently dominated by object-pair train
  distribution with global-frequency fallback. This does not support a claim
  that candidates come from embedding-based latent predicate retrieval.
- [P1] The current text-only control is not a semantic-embedding control:
  `text_posterior` is inherited from global prior in the source builder. It
  cannot serve as a serious text embedding/prototype baseline.
- [P1] The term "calibrated" is not yet supported. Mapping CLIP cosine to
  `[0, 1]` and averaging with another score is an evidence score, but not a
  calibrated probability unless a val-only calibration procedure, ECE/Brier
  reporting, or an explicitly trained/proxy-supervised reliability model is
  added and audited.
- [P2] The PE-Net comparison claim needs tighter framing. If candidate
  proposal remains co-occurrence based, the difference from PE-Net should be
  framed as supervision semantics for unobserved predicates, not as a better
  predicate representation or embedding retrieval method.

### Required Revisions

- Preserve instance identity end-to-end: exported posterior candidates,
  manifests, dataloader augmentor, and tests must include and match
  `image_id + relation_index` for train rows. Category-level fallback matching
  must not be used for claim-supporting visual EC-PPL.
- Rename or reformulate the current deterministic posterior path unless a real
  calibration/learning stage is approved. Acceptable wording before such a
  stage is `deterministic train-only evidence score` or
  `deterministic evidence-calibrated target`, not `learned calibrated
  posterior`.
- Replace or supplement co-occurrence candidate generation with a frozen
  semantic/prototype retrieval path if the paper claims embedding retrieval.
  The minimum acceptable text-only control must use the same candidate identity
  set and a predicate/triplet semantic embedding score rather than global
  frequency.
- Add an explicit calibration/reliability validation plan before using
  probability language: val-only calibration, reliability bins, ECE, Brier, or
  a separate proxy-supervised reliability head with matched-capacity controls.
- Reframe the PE-Net contrast as representation learning versus partial-label
  supervision unless the revised method genuinely changes predicate
  representation or embedding retrieval.

### Gate Recommendation

block-ecppl-execution-pending-methodology-revision

The observed-only baseline audit may continue because it does not consume the
partial-posterior artifacts. EC-PPL, prior-only, text-only, visual-ablation, and
candidate-negative runs must not be launched from the current artifacts until
the P0 identity issue is fixed and the posterior/candidate/text-control claims
are revised or implemented under a new Research Lead gate.

## Methodology Revision Gate Precheck

### Review Scope

This pre-implementation review checks only the newly added
`Methodology Revision Gate After EC-PPL Audit` in
`research/implementation_spec.md` and the EC-PPL methodology block recorded in
`research/review.md`, `research/decision.md`, and
`outputs/q_vprs/ecppl/methodology_consistency_audit.json`. It does not review
performance, does not approve Coding Agent work, does not run training or
evaluation, and does not change data, labels, evaluator semantics, metric
definitions, configs, code, outputs, `research/decision.md`, results, or
analysis files.

### Strengths

- The P0 direction is methodologically correct: preserving `image_id` and
  `relation_index` through exported rows, shared-control hashes, dataloader
  injection, and ambiguity tests is the right fix for the instance-conditioned
  evidence loss identified by the methodology audit.
- Disabling category-only fallback for claim-supporting visual EC-PPL artifacts
  directly addresses the failure mode where different image/relation instances
  with identical `(subject_label, object_label, observed_predicate)` keys could
  receive mixed posterior targets.
- The gate correctly marks current EC-PPL posterior/control artifacts as
  `methodology_blocked_stale_pre_audit` until revisions are implemented,
  reviewed, regenerated, and rechecked.
- The claim boundary improvements are directionally sound: fixed fusion is not
  a learned/calibrated posterior, PE-Net should not be framed as beaten on
  representation learning unless representation changes are implemented, and
  causal visual-grounding language is disallowed unless relation evidence
  verification tests exist.

### Blocking Issues

- P0 is not quite safe enough as written because artifact rejection is optional.
  The contract says manifest/protocol checks may be changed "only if needed",
  but stale identity-losing artifacts must be rejected unconditionally. The
  next contract should require a schema/protocol check that fails any
  claim-supporting candidate/posterior artifact lacking `image_id`,
  `relation_index`, and an identity hash over
  `image_id + relation_index + observed_predicate + candidate_predicate`.
- P1 does not yet restore the user-facing method goal. Allowing candidate
  generation to be merely renamed as train object-pair prior candidate
  generation prevents overclaiming, but it does not make EC-PPL
  embedding/semantic-evidence aligned. If the method is to return to the
  original goal rather than become co-occurrence engineering with visual
  rescoring, the contract must require a frozen semantic/prototype retrieval
  path, or explicitly narrow the hypothesis/claim away from embedding
  retrieval before Coding Agent work.
- The text-only semantic control is under-specified for implementation. The
  gate says it must use an actual semantic embedding score, but does not define
  the allowed embedding artifact, prompt/prototype source, scoring formula,
  checksum/provenance fields, shared candidate identity requirements, or
  rejection condition for accidentally reusing global frequency priors.
- The calibration/reliability-posterior path remains a claim-level blocker.
  The gate correctly says fixed fusion is only a deterministic evidence score,
  but it does not choose between two implementation contracts: remove
  probability/calibrated/reliability language from claim-bearing artifacts and
  configs, or add a val-only calibration/reliability stage with reliability
  bins, ECE, Brier, and matched-capacity controls. Without one of these, the
  original `P(q is reliable)` framing remains unsupported.

### Non-Blocking Issues

- The P0 dataloader test with two same-label relations is necessary but should
  also cover multi-candidate rows for the same relation so rank/order changes
  cannot silently swap candidate targets.
- The prototype/verifier framing is mostly contained by the revised claim boundary,
  but any future paper text, PR text, or result report must keep the same
  boundary: current EC-PPL may be framed as unobserved-predicate supervision
  unless semantic retrieval or representation-learning changes are actually
  implemented.
- Observed-only baseline audit work can remain separate because it does not
  consume partial-posterior artifacts, but EC-PPL, prior-only, text-only,
  visual-ablation, and candidate-negative execution must remain blocked until
  revised artifacts are regenerated and rechecked.

### Recommendation

revise-methodology-contract-before-coding

The P0 instance-identity fix is close, but the contract should be revised
before Coding Agent work so identity-losing artifacts are always rejected and
P1 semantics are made concrete. As written, the gate is not sufficient to
restore the method to embedding/semantic-evidence aligned partial-label
supervision, and current EC-PPL execution should remain blocked.

## Second Methodology Revision Contract Precheck

### Review Scope

This second pre-implementation review checks only the revised
`Methodology Revision Gate After EC-PPL Audit` in
`research/implementation_spec.md` and the `Reviewer Precheck Decision:
Methodology Revision Contract` block in `research/decision.md`. It compares
the revised contract against the prior EC-PPL methodology block and
`outputs/q_vprs/ecppl/methodology_consistency_audit.json`. It does not approve
experiment execution, does not review performance, does not run training or
evaluation, and does not change data, labels, evaluator semantics, metric
definitions, configs, code, outputs, results, or decision files.

### Blocking Issues

None for a narrow Coding Agent gate. The revised contract resolves the prior
precheck blockers:

- Identity-losing artifacts are now required to fail, not warn. The contract
  requires claim-supporting candidate, posterior, manifest, and protocol
  artifacts to fail if rows lack `image_id`, `relation_index`, or the
  instance-level identity hash.
- Semantic candidate retrieval is no longer a rename of object-pair
  co-occurrence. The contract requires frozen triplet-prompt semantic retrieval
  using recorded CLIP text embedding provenance, deterministic scoring, frozen
  candidate budget, and protocol failure for object-pair/global-frequency-only
  candidate sources.
- The text-only control is now concrete enough for implementation: it must use
  `semantic_retrieval_score` over the exact same instance-level candidate set,
  record embedding/provenance/scoring metadata, and fail if it reuses global
  frequency, object-pair prior, visual score, or fused score except for
  documented numerical coincidences.
- Learned/calibrated posterior language is gated. The current path must be
  called a deterministic semantic-visual evidence target, while probability or
  calibrated-posterior language requires a separate split-safe calibration or
  reliability gate with ECE, Brier, reliability bins, and matched controls.

### Non-Blocking Risks

- The revised semantic retrieval contract is specific enough to enter coding,
  but implementation must still prove that the same candidate identity set is
  shared across EC-PPL, text-only, visual-ablation, prior-only, and
  candidate-negative artifacts after regeneration.
- The deterministic semantic-visual target remains non-probabilistic. Reports,
  configs, manifests, and PR text must continue to avoid `P(q is reliable)`,
  `learned posterior`, and `calibrated posterior` until a separate calibration
  gate is approved and implemented.
- The current `methodology_consistency_audit.json` remains a stale blocking
  audit for existing artifacts. Acceptance here applies only to the revised
  implementation contract; existing EC-PPL/control artifacts remain
  non-executable until regenerated and rechecked under the new contract.
- Prototype and verifier framing remains claim-sensitive. Future text should
  preserve the revised boundary: partial-label supervision and evidence
  verification, not representation-learning superiority or causal verification
  unless implemented.

### Allowed Coding Scope

If Research Lead approves the narrow gate, Coding Agent scope should be limited
to the revised contract files:

- P0 instance identity: `tools/analysis/export_ecppl_train_posterior_candidates.py`,
  `tests/analysis/test_ecppl_train_posterior_export.py`,
  `data/dataloaders/partial_posterior.py`,
  `tests/dataloaders/test_partial_posterior_augmentor.py`,
  `tools/analysis/build_ecppl_candidate_manifest.py`,
  `tools/analysis/build_ecppl_posterior_manifest.py`,
  `tools/analysis/check_ecppl_protocol.py`, and
  `tests/analysis/test_ecppl_protocol_checks.py`.
- P1 semantic/text-control contract:
  `tools/analysis/build_ecppl_train_posterior_source.py`,
  `tests/analysis/test_ecppl_train_posterior_source.py`,
  `tools/analysis/build_ecppl_train_relation_evidence_source.py`,
  `tests/analysis/test_ecppl_train_relation_evidence_source.py`,
  `tools/analysis/export_ecppl_train_posterior_candidates.py`,
  `tests/analysis/test_ecppl_train_posterior_export.py`, and the manifest or
  protocol checks needed to enforce the semantic-control contract.

This scope does not authorize training, evaluation, result claims, calibration
or learned-reliability heads, model/loss/config expansion beyond the named
files, data/evaluator/metric changes, or reuse of stale pre-audit EC-PPL
artifacts.

### Recommendation

accept-to-continue-p0-p1-methodology-fix

The revised methodology contract is now specific and restrictive enough for a
narrow Coding Agent gate. EC-PPL execution must remain blocked until the fixes
are implemented, artifacts are regenerated, and methodology/protocol checks
pass under the revised contract.

## EG-PLR V2 Experiment Gate Precheck

### Review Scope

This pre-implementation precheck reviews revised method-v2
`EG-PLR-PredCls-VG-001` as specified in `research/idea.md`,
`research/hypothesis.md`, and `research/experiment_spec.md`, with
`research/implementation_spec.md` read only for stale-contract awareness. It
does not approve implementation, does not edit `research/decision.md`, does
not run training/evaluation, and does not modify code, data, labels,
evaluator semantics, metrics, outputs, results, or analysis files.

### Strengths

- The revised experiment directly targets the two user core claims:
  missing VG relation-label recovery as partial/multi-label supervision, and
  candidate-conditioned visual evidence verification adapted to closed-set
  PredCls.
- Novelty is framed in the safer place: unlike PE-Net-style predicate
  representation changes, RA-SGG/pseudo-label retrieval, open-vocabulary
  relation generation, or semantic/prototype retrieval methods, EG-PLR is
  tested as instance-conditioned visual verification before unobserved
  predicates become soft training targets.
- Semantic/text embedding retrieval is correctly demoted to high-recall
  candidate proposal or a text-only control. The full condition must use
  relation-conditioned visual evidence for `soft_target = e_vr`, so semantic
  similarity alone cannot support the main evidence claim.
- The control matrix is strong enough for the stated claims: observed-only,
  candidate-negative, prior-only, text-only, visual-ablation,
  no-counterfactual/no-consistency when applicable, and equal-capacity
  observed-only if any trainable verifier/projection/adapter/evidence head is
  added.
- Split safety and artifact provenance are pre-registered: train-only
  candidate/evidence/partial-label construction, val-only threshold and
  checkpoint selection, final test after lock, identity-preserving candidate
  hashes, manifests, checksums, and hard rejection of test leakage.
- The official benchmark boundary is intact. Hidden proxies remain
  diagnostic-only, VG labels/ground truth/evaluator/metric semantics are
  unchanged, and hidden rows cannot replace official PredCls mR/R evidence.
- Baseline fairness and reproducibility are explicit: same model family,
  initialization, seeds, training budget, selection rule, evaluator, failure
  reporting, checkpoint provenance, and non-reproduction labels for SGDet
  checkpoint reuse or incomplete audits.
- Long-tail and predicate-frequency interpretation is sufficiently gated by
  fixed head/body/tail bands, candidate coverage sufficiency thresholds,
  per-band metrics, object-pair prior domination diagnostics, and
  coverage-limited conclusion rules.

### Blocking Issues

None for the experiment-gate precheck. I do not find a P0 or P1 design issue
that would prevent Research Lead from considering the revised experiment gate.

### Non-Blocking Risks

- [P2] The current `research/decision.md` records `hypothesis_gate_v2=approved`
  but still has `experiment_spec_v2=pending_experiment_planner_revision`.
  Acceptance here is reviewer precheck only; Research Lead must still record
  the experiment gate before any v2 implementation-spec work.
- [P2] `research/implementation_spec.md` remains an EC-PPL/stale contract in
  several places. Coding Agent must not inherit that scope for EG-PLR v2 until
  a new implementation spec maps the revised experiment to files, stop
  conditions, and verification checks.
- [P2] Candidate proposal may still be dominated by object-pair priors unless
  implementation records proposal-source composition and the prior-only /
  object-pair domination diagnostics remain mandatory.
- [P2] If only the lower-cost shuffle/noise perturbation proxy is feasible for
  visual verification diagnostics, any visual-grounding claim must be limited
  to visual-feature dependence rather than causal evidence verification.
- [P2] The VG-trained SGDet EGTR checkpoint can support only a within-protocol
  project baseline when shared across conditions; it must not be reframed as
  official EGTR PredCls reproduction.

### Recommendation

accept-to-continue-experiment-gate-v2

The revised experiment design is strict enough to test EG-PLR's partial-label
recovery and relation-conditioned visual verification claims without relying on
semantic retrieval as the main evidence source. Implementation remains blocked
until Research Lead records the v2 experiment gate and a fresh v2
implementation-spec gate.

## EG-PLR V2 Implementation Gate Precheck

### Review Scope

This implementation-gate precheck reviews the rewritten
`research/implementation_spec.md` for approved experiment
`EG-PLR-PredCls-VG-001`. It was checked against `AGENTS.md`,
`.codex/agents/reviewer_agent.md`, `research/README.md`,
`research/runtime_environment.md`, `research/agent_roster.md`,
`research/decision.md`, `research/idea.md`, `research/hypothesis.md`,
`research/experiment_spec.md`, and prior context in this review file. It does
not approve implementation by itself, does not edit `research/decision.md` or
`research/implementation_spec.md`, and does not change code, configs, data,
evaluator, metrics, outputs, results, or analysis files.

### Strengths

- The spec maps to the approved v2 experiment, not the stale EC-PPL framing:
  it names `EG-PLR-PredCls-VG-001`, implements candidate proposal, visual
  relation verification, and partial-label recovery, and carries the approved
  controls: observed-only, full EG-PLR, candidate-negative, prior-only,
  text-only, visual-ablation, optional no-consistency, and optional
  equal-capacity observed-only.
- Stale artifact promotion is largely blocked. Claim-supporting v2 artifacts
  are namespaced under `outputs/q_vprs/eg_plr/`, old EC-PPL artifacts/configs
  are legacy/audit-only, and protocol checks must fail stale EC-PPL artifacts,
  missing identity, text-only final evidence, global-only visual evidence, and
  random-init claim evidence.
- Allowed files are concrete enough for Coding Agent. Each slice has named
  scripts, tests, config files, or narrowly scoped model/dataloader files, with
  stop behavior if work requires files outside the approved list.
- Forbidden side effects are appropriate: no VG label, ground-truth,
  split-policy, evaluator, metric, baseline-filter, object-loss, box-loss,
  SGDet adapter, hidden-proxy-to-GT, or official-reproduction side effects are
  authorized.
- The shared row identity contract is strong: every candidate, evidence,
  partial-label, and control row must preserve `image_id`, `relation_index`,
  observed/candidate predicate identity, `source_split=train`, and a candidate
  identity hash; category-key fallback is diagnostic-only.
- The method semantics are correctly bounded. Semantic/text scores may appear
  as proposal signals or the text-only control, while full EG-PLR
  `soft_target` must derive from relation-conditioned visual evidence. The
  spec explicitly forbids probability, learned-posterior, calibrated-posterior,
  and `P(q is reliable)` claims.
- Rejection conditions cover the important implementation failure modes:
  identity loss, mismatched candidate identities across controls, leakage,
  diagnostic artifacts used for training, stale/test/provenance-unknown
  sources, text-only final evidence, global/geometry/prior-only visual
  evidence, out-of-range targets, observed-only target leakage, random or
  no-checkpoint evidence, all-zero/failed evidence, and official EGTR PredCls
  reproduction overclaim.

### Blocking Issues

None. I do not find a P0 or P1 issue that should block Research Lead from
considering the EG-PLR v2 implementation gate.

### Non-Blocking Risks

- [P2] The artifact namespace section should be interpreted strictly: all
  claim-supporting v2 artifacts should live under `outputs/q_vprs/eg_plr/`.
  The phrase allowing old `outputs/q_vprs/ecppl/` paths if regenerated with a
  v2 schema should not be used to keep claim-bearing artifacts in the stale
  namespace.
- [P2] Object-pair prior domination is blocked as a construction fallback, and
  `visual_delta_from_prior` is required, but empirical domination remains a
  result-analysis risk. Later reports must still enforce prior-only controls
  and object-pair correlation/rank-agreement diagnostics before making a
  visual-verification claim.
- [P2] The visual verifier can start from frozen VLM/model features. That is
  acceptable for this implementation gate, but causal visual-grounding language
  must remain limited unless relation-breaking and relation-preserving
  diagnostics show the verifier responds to relation evidence rather than only
  object labels or global image context.
- [P2] Shared files such as `data/dataloaders/coco.py`,
  `src/methods/egtr_method.py`, and `src/modules/egtr/egtr.py` are necessarily
  broad. The required observed-only equality and evaluator-output tests should
  be treated as gate-critical before any run-plan approval.

### Recommendation

accept-to-continue-implementation-gate-v2

The rewritten implementation spec is specific and restrictive enough for
Research Lead implementation-gate consideration. Coding Agent should remain
blocked until `research/decision.md` records that gate explicitly, and later
training/evaluation still requires post-implementation artifact regeneration,
protocol checks, and a separate Experiment Runner approval.

## EG-PLR Method Novelty Review: Visual Evidence Line

Review mode: `academic-paper-reviewer` methodology/novelty focus.

User-selected concern:

> 看 visual relation evidence 是否真的实现“提出候选关系后验证证据”的思想。

### Summary Judgment

EG-PLR's strongest current novelty is not the text/embedding candidate
proposal. The stronger paper claim is:

- recover missing VG relation labels as partial/multi-label supervision;
- require relation-instance visual evidence before promoting an unobserved
  candidate predicate into soft supervision.

This is a promising framing, but the current visual evidence implementation is
not strong enough to claim causal or robust evidence verification. The safe
claim is:

```text
EG-PLR tests propose-then-verify partial-label recovery in closed-set VG SGG.
```

The unsafe claim is:

```text
EG-PLR has already solved causal relation evidence verification.
```

### Reviewer Findings

- [Major] Current visual evidence is still a weak proxy. The implemented score
  is frozen CLIP patch-pooling against candidate triplet text:
  `e_vr=clip01((cosine(relation_patch_pool, candidate_triplet_text)+1)/2)`.
  This uses subject/object/union visual regions, but it does not yet prove that
  the score is supported by necessary relation evidence.
- [Major] The current evidence artifact does not yet demonstrate
  relation-breaking sensitivity. A robust verifier should drop when necessary
  relation evidence is removed, swapped, or mismatched.
- [Major] The current artifact does not yet demonstrate
  relation-preserving stability. A verifier should remain stable when
  irrelevant appearance/background/crop noise is perturbed but the relation
  evidence remains.
- [Major] RA-SGG-style partial annotation/retrieval remains the strongest
  novelty threat. If visual evidence does not clearly matter, EG-PLR risks
  looking like retrieval-based pseudo-labeling plus soft targets.
- [Major] PE-Net-style predicate embedding/prototype methods are less direct
  threats if the paper emphasizes supervision recovery rather than predicate
  representation. The current claim boundary should keep that distinction.
- [Minor] The current artifact readiness and protocol checks are useful
  engineering evidence but are not method evidence, grounding evidence, or SGG
  performance evidence.

### Required Evidence Before a Strong Visual Claim

To make the visual line credible, the next method revision or diagnostic suite
should include:

1. Relation-breaking evidence:
   replace subject/object/union evidence with mismatched regions while keeping
   object labels and candidate predicate fixed; `e_vr` should drop.
2. Relation-preserving evidence:
   apply same-instance crop jitter, mild feature noise, or duplicate feature
   reads; `e_vr` should remain stable.
3. Prior residual evidence:
   report correlation/rank agreement between `e_vr` and object-pair prior, and
   require full EG-PLR to beat prior-only.
4. Text residual evidence:
   require full EG-PLR to beat text-only and show that `e_vr` is not just
   triplet prompt similarity.
5. Visual-ablation evidence:
   mask or shuffle visual features while preserving candidate identities; full
   EG-PLR should exceed the visual-ablation control.

### Recommendation

Major revision of the visual evidence line before using EG-PLR as a
claim-supporting AAAI method. The current artifacts can support infrastructure
or staged implementation audits, but they should not be used to claim robust
or causal relation evidence verification.

## Grounded VLM Teacher Diagnostic Precheck

### Review Scope

This bounded precheck reviews only the newly added grounded VLM teacher and
occlusion/patch-deletion score-drop heatmap diagnostic path. It checks
compatibility with the EG-PLR hypothesis and experiment chain, not
claim-supporting implementation or training use. It does not approve grounded
VLM outputs, heatmaps, teacher distillation, teacher-derived `soft_target`, or
teacher-derived `negative_weight` as benchmark evidence or implementation-gate
evidence. The current results record only prompt/data-interface feasibility:
Qwen model download/inference did not complete, and no VLM prediction or real
heatmap is claim evidence.

### Novelty Assessment

- Relative to EG-PLR, the diagnostic is well aligned with the visual-evidence
  pillar: it asks whether a pair-marked foundation VLM can judge candidate
  predicate support for the specific subject-object instance, and whether
  score-drop maps localize evidence in subject/object/union or relation
  context. It does not replace the core missing-label partial/multi-label
  learning claim.
- Relative to PE-Net/prototype, RA-SGG/pseudo-label, and prior/text retrieval
  directions, the potential novelty is not another predicate embedding or
  retrieval score. The interesting part is whether visual support remains
  after controlling for object-pair priors and text-only predicate similarity.
- Relative to modern grounded VLM and relation-grounding work, the diagnostic
  is not novel merely because it uses a VLM or produces a heatmap. It becomes
  useful for this project only if it is tied to EG-PLR candidate identities,
  closed-set VG predicates, pair-marked relation instances, and quantitative
  score-drop controls.

### Experimental Design Sufficiency

The proposed protocol is compatible with the research chain as a diagnostic:
it requires model-load feasibility, fixed pair-marked prompts, teacher/verifier
agreement, occlusion score-drop localization, prompt sensitivity, and
prior/text residual checks. The diagnostic-only boundary is explicit enough:
teacher answers, raw attention, and heatmaps cannot replace PredCls mR/R,
observed-only baselines, prior-only/text-only controls, or visual-ablation
controls.

Missing controls before interpretation:

- no-image or image-blinded prompt control to measure language-only answers;
- unmarked-image, wrong-box, swapped subject/object, and randomized-box
  controls to test whether box grounding matters;
- negative and contradictory candidate predicates for the same pair;
- object-only occlusion versus relation-context occlusion to separate object
  recognition from relation evidence;
- background/random patch deletion baselines and mask-fill sensitivity checks;
- head/body/tail and object-pair-frequency stratification;
- fixed answer parsing or score extraction, with prompt paraphrase and
  box-style stability thresholds.

### Key Risks

- Co-occurrence and prior domination remain the largest threat. A VLM may
  answer from common object-predicate priors even with a marked image.
- Prompt/text shortcutting is a separate threat: predicate wording,
  subject/object names, negation, or answer-format bias may explain the
  teacher score without visual grounding.
- Heatmaps can be misleading if patch deletion creates artifacts, changes
  object identity, emphasizes colored box boundaries, or highlights generic
  object appearance rather than the relation cue.
- Raw attention should remain auxiliary only. Attention concentration without
  a support-score drop is not evidence that the model used the right region.

### Dataset, Evaluator, And Reproducibility

The diagnostic must not modify VG labels, ground truth, train/val/test splits,
evaluator semantics, metric definitions, hidden-proxy boundaries, or baseline
filtering. VG annotation incompleteness also means teacher positives cannot be
treated as corrected ground truth.

Reproducibility requires recording the VLM model name, revision/checksum,
processor/tokenizer, local cache status, prompt templates, box-marking style,
sampled candidate identities, split, device, dtype, occlusion grid/patch size,
mask-fill policy, score parser, and all failed downloads or incomplete
inference attempts. The current Qwen download/inference incompletion is a
hard boundary: it supports only prompt-pipeline feasibility.

### Heatmap Claim Conditions

Score-drop heatmaps can support only a visual-evidence diagnostic, and only if
quantitative conditions are met:

- support scores are stable across prompt paraphrases and marking styles;
- relation-breaking occlusion or mismatched visual evidence lowers support
  more than relation-preserving perturbations;
- score-drop mass is significantly higher inside subject/object/union or
  relation-context masks than in background/random patches;
- swapped roles, negated prompts, and negative candidate predicates reduce the
  teacher score as expected;
- teacher outputs retain residual signal after controlling for object-pair
  priors and text-only predicate similarity;
- teacher/verifier agreement is reported by head/body/tail band with failure
  galleries, not only cherry-picked images.

Even under those conditions, heatmaps do not prove SGG performance, do not
authorize teacher distillation, and do not replace the EG-PLR full control
matrix.

### Blocking Issues

None for continuing a diagnostic-only feasibility path. Claim-supporting use
remains blocked because there is no completed VLM inference, no real heatmap,
no quantitative score-drop localization, no prompt/text/prior residual result,
and no approved teacher-derived training target.

### Recommendation

accept-to-continue-diagnostic

The grounded VLM teacher and occlusion score-drop heatmap path is compatible
with the EG-PLR hypothesis as a future-gated diagnostic for visual verifier
strengthening. It must remain diagnostic-only until a later reviewed gate
defines implementation scope, quantitative controls, and any possible
claim-supporting use.

## Predicate-Aware Relation Evidence Verifier Gate Precheck

### Review Scope

This pre-implementation review checks the fresh predicate-aware verifier
revision in `research/hypothesis.md` and the
`Predicate-Aware Relation Evidence Verifier Diagnostic Gate` in
`research/experiment_spec.md`. It does not approve implementation, model-code
changes, teacher/VLM distillation, training, evaluation, or result claims. It
also does not treat current CLIP proxy artifacts, Qwen download attempts,
BLIP yes/no outputs, prompt parseability, raw attention, or heatmaps as
evidence of relation representation quality.

### Novelty Assessment

- The revised framing is meaningfully stronger than the earlier CLIP/text
  compatibility route. The core claim is now a predicate-aware visual verifier
  followed by evidence-gated partial-label recovery, not predicate prototypes,
  text retrieval, or prompt similarity.
- This better separates EG-PLR from PE-Net-style predicate representation
  learning: the method claim is about deciding whether an unobserved predicate
  is visually supported for a specific relation instance before changing
  supervision.
- It also better separates from RA-SGG-style retrieval or pseudo-labeling:
  candidate proposal is still high-recall, but the gate requires visual fact
  sensitivity and residual signal beyond priors/text before a visual-evidence
  claim can be made.
- Against OV-SGG and CLIP prompt-style methods, the boundary is mostly clean:
  closed-set VG PredCls remains the task, semantic/text signals are proposal or
  controls only, and frozen CLIP patch-pooling is explicitly a weak proxy
  baseline rather than proof of relation evidence.

### Experimental Design

The verifier gate is strong enough for an experiment-gate precheck. It tests
visual fact sensitivity with factual versus relation-breaking scores,
relation-preserving stability, wrong-box/random-box/swapped-role sensitivity,
negative or contradictory predicates, residual checks over prior-only and
text-only controls, visual-ablation, candidate-negative exposure control, and
hidden-positive ranking by head/body/tail band.

The numeric criteria are pre-registered and interpretable: at least +0.10
factual-minus-breaking mean score, preserving perturbations within 0.05 mean
or at least 80% top-k preservation, at least 0.08 mean drop for wrong/random
box, swapped-role, or negative-predicate probes, and positive residual signal
beyond prior/text controls. This is enough to stop a full PredCls matrix from
being overclaimed as visual-evidence support if the verifier is only a prior,
text, global-image, or weak CLIP proxy.

### Controls And Fairness

The control set is appropriate for the stated claim: observed-only,
candidate-negative, prior-only, text-only, visual-ablation, weak CLIP
patch-pooling proxy, no-counterfactual/no-consistency when applicable, and
equal-capacity observed-only if a trainable verifier/projection/adapter/evidence
head is added. The spec also correctly says these controls are controls, not
alternative claims.

Baseline fairness remains protected by the same checkpoint, split,
preprocessing, evaluator, seed set, training budget, and checkpoint-selection
rules across conditions. The VG-trained SGDet checkpoint remains a shared
project initialization candidate only, not official PredCls reproduction.

### Split And Evaluator Safety

The gate preserves VG labels, ground truth, evaluator semantics, metric
definitions, failure filtering, and hidden-proxy diagnostic boundaries. The
split policy is sound: train-only diagnostic artifact construction,
validation-only threshold/pass-fail selection after train artifacts are frozen,
and no test labels, test co-occurrence, test hidden positives, or test-derived
counterfactuals before model lock.

Candidate identity requirements are also strong enough:
`image_id + relation_index + subject_id + object_id + p_obs + q` must be
preserved across factual, counterfactual, ablation, prior/text,
candidate-negative, and hidden-positive diagnostic rows.

### Reproducibility

The required artifacts and thresholds are mostly sufficient: diagnostic
manifests, train diagnostic score rows, val threshold/pass-fail records,
factual-vs-breaking tables, preserving-stability tables, wrong-box/random-box/
swapped-role/negative-predicate sensitivity, prior/text residuals,
visual-ablation and candidate-negative comparisons, weak-CLIP proxy report,
hidden-positive ranking, object-pair-frequency breakdown, and failure gallery.

Implementation spec should make two details explicit before Coding Agent work:
store enough validation aggregate metrics or score summaries to reproduce
`verifier_diagnostic_thresholds_val.json`, and define relation-breaking
perturbations so object recognizability is monitored rather than silently
destroyed. These are carry-forward implementation requirements, not blockers
for this experiment-gate precheck.

### Claim Boundary

If the gate passes, it can support only the prerequisite claim that the
proposed verifier shows visual fact sensitivity under controlled diagnostics.
It still cannot by itself prove PredCls performance, long-tail gains, official
benchmark improvement, or baseline reproduction. Those require the full
observed-only, EG-PLR, prior-only, text-only, visual-ablation,
candidate-negative, and any required equal-capacity matrix under the approved
PredCls protocol.

If the gate fails, full training may still be reported as partial-label
pipeline behavior or implementation audit, but it cannot support the visual
relation evidence claim.

### Blocking Issues

None for the experiment-gate precheck. The gate is detailed enough to proceed
to Research Lead experiment-gate consideration without relying on rules,
heuristic compatibility tables, prompt-only VLM behavior, BLIP outputs, or
weak CLIP proxy scores as relation-evidence proof.

### Non-Blocking Risks

- [P2] The implementation spec must choose and document the actual verifier
  architecture, training or estimation objective, feature sources, and capacity
  additions. The experiment gate is mechanism-constraining, not an
  architecture spec.
- [P2] Relation-breaking perturbations can be confounded by object removal or
  degraded object recognition. The implementation should include
  object-preservation checks or report this as a diagnostic limitation.
- [P2] Validation is used for verifier gate thresholds and later model
  selection. This is acceptable only if all threshold decisions are frozen and
  recorded before any test evaluation or result-driven rerun.
- [P2] Current VLM/BLIP probes remain feasibility-only. They should not be
  folded into the verifier gate unless a later reviewed protocol supplies
  parseable scores, score-drop heatmaps, prompt controls, and prior/text
  residual analyses.

### Recommendation

accept-to-continue-experiment-gate

The revised predicate-aware verifier diagnostic gate is compatible with the
EG-PLR hypothesis and is sufficiently strict for AAAI/ICLR/NeurIPS-style
experiment-gate consideration. It narrows the novelty claim, blocks weak
proxy overclaiming, and creates a concrete pre-training test for visual fact
sensitivity before the full PredCls matrix can support a visual-evidence claim.

## Predicate-Aware Verifier Implementation Spec Precheck

### Review Scope

This bounded precheck reviews the revised `research/implementation_spec.md`
against the approved `EG-PLR-PredCls-VG-001` hypothesis and experiment gate,
with emphasis on the first future implementation slice: verifier diagnostic
artifacts and tests only. It does not approve Coding Agent work, training,
model-code verifier changes, full EG-PLR matrix execution, VLM/teacher
distillation, or any result claim.

### Strengths

- The spec maps the active work to the approved predicate-aware relation
  evidence verifier diagnostic gate: factual versus relation-breaking,
  relation-preserving stability, wrong/random-box and swapped-role sensitivity,
  negative-predicate probes, prior/text residuals, visual-ablation,
  candidate-negative, hidden-positive ranking, and head/body/tail reporting.
- The draft status is clear. It says the new verifier diagnostic
  implementation gate is not approved, Coding Agent is not approved from the
  draft alone, benchmark training/evaluation is blocked, and full matrix
  results cannot support a visual-evidence claim until the verifier gate
  passes.
- The first-slice execution boundary is explicit: the next implementation
  should be the verifier diagnostic gate only and should not modify EGTR model
  training code, partial-label dataloaders, or condition configs unless a later
  gate expands scope.
- Identity and split safety are substantially specified. The verifier rows must
  preserve `image_id`, `relation_index`, `subject_id`, `object_id`, `p_obs`,
  `q`, and `base_candidate_identity_hash` across factual, counterfactual,
  ablation, prior/text, candidate-negative, and hidden-positive variants.
- The spec preserves VG labels, ground truth, evaluator semantics, metric
  definitions, split policy, hidden-proxy diagnostic-only boundaries, and
  reproduction guardrails. It also rejects stale EC-PPL artifacts, text-only
  final evidence, global-only visual evidence, prior-only evidence, random/no
  checkpoint/tiny/all-zero evidence, and official PredCls reproduction
  overclaims.
- VLM prompt answers, BLIP yes/no outputs, Qwen download status, raw attention,
  and heatmaps without score-drop controls remain diagnostic-only and are
  forbidden as verifier scores, `soft_target`, `negative_weight`, or claim
  evidence.

### Blocking Issues

None. I do not find a P0 or P1 issue that should block Research Lead from
considering a narrow implementation-gate decision for the verifier diagnostic
slice.

### Non-Blocking Risks

- [P2] The broad historical EG-PLR table still lists candidate, visual-evidence,
  partial-label, dataloader, model-loss, config, and run-plan files. The
  execution boundary resolves this for the first slice, but the Research Lead
  gate should explicitly activate only
  `tools/analysis/build_eg_plr_verifier_diagnostic_gate.py`,
  `tools/analysis/check_eg_plr_verifier_diagnostic_gate.py`, and
  `tests/analysis/test_eg_plr_verifier_diagnostic_gate.py`, plus any read-only
  protocol checks needed to reject stale artifacts.
- [P2] The verifier feature source and scoring formula are still expressed as
  an allowed menu of frozen feature sources. The first Coding Agent ticket
  should either name the concrete frozen source to consume or require the
  builder to fail with a provenance error when no compatible relation-conditioned
  feature source is provided.
- [P2] `verifier_diagnostic_thresholds_val.json` and
  `verifier_diagnostic_report.json` should store enough validation aggregate
  scores, margins, candidate counts, threshold-selection metadata, and frozen
  train-artifact checksums to reproduce the pass/fail decision without test
  feedback.
- [P2] Relation-breaking and wrong-box perturbations can confound visual fact
  sensitivity if they destroy object recognizability. The required
  `object_preservation_status` and failure gallery should be treated as
  gate-critical, not cosmetic.
- [P2] Existing Qwen/BLIP/prompt artifacts under `outputs/q_vprs/eg_plr/`
  should be explicitly rejected by the checker if supplied as verifier score
  inputs, even if their manifests are diagnostic-only.

### Recommendation

accept-to-continue-implementation-gate

This recommendation is limited to a Research Lead implementation-gate decision
for the verifier diagnostic artifact/checker/test slice. It should not be read
as approval for full training, model-code verifier changes, dataloader changes,
condition configs, teacher/VLM targets, or claim-supporting EG-PLR execution.
