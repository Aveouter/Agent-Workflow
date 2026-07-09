# Decision

## Current Decision Block

```yaml
current_gate: implementation
status: approved_narrow_diagnostic_slice
approved_by: research_lead
owner: coding_agent
next_action: implement_predicate_aware_verifier_diagnostic_slice
allowed_files:
  - tools/analysis/build_eg_plr_verifier_diagnostic_gate.py
  - tools/analysis/check_eg_plr_verifier_diagnostic_gate.py
  - tests/analysis/test_eg_plr_verifier_diagnostic_gate.py
forbidden:
  - full training
  - model-code verifier changes
  - dataloader/config changes
  - VLM-derived targets
  - claim-supporting EG-PLR execution
  - changes to VG labels, ground truth, evaluator semantics, metric definitions, split policy, or failure filters
source_sections:
  - Predicate-Aware Verifier Diagnostic Implementation Gate
```

## Decision

approve implementation gate

## Gate Status

- Gate: implementation
- Status: approved
- Approved by: research_lead
- Approved inputs:
  - `research/idea.md`: approved
  - `research/hypothesis.md`: approved
  - `research/experiment_spec.md`: approved
  - `research/implementation_spec.md`: approved
  - `research/review.md`: implementation-spec precheck completed with no
    blocking issues
- Blocking issues: none at implementation gate

## Rationale

The implementation spec maps each authorized code change to the approved
experiment requirements and gives Coding Agent explicit file boundaries,
forbidden side effects, tests, smoke checks, and stop-and-report conditions.
The reviewer precheck found no remaining implementation-spec blocking issues.

This approval is narrow. It authorizes Coding Agent to implement only
`research/implementation_spec.md`. It does not authorize changing the
hypothesis, changing the experiment design, modifying Visual Genome labels or
ground truth, changing evaluator semantics, changing metric definitions, or
claiming official EGTR PredCls reproduction.

## Evidence Used

- `research/idea.md`
- `research/hypothesis.md`
- `research/experiment_spec.md`
- `research/implementation_spec.md`
- `research/review.md`
- `AGENTS.md`
- `.codex/agents/research_lead.md`
- `.codex/agents/coding_agent.md`
- `.codex/agents/reviewer_agent.md`
- `reproduction/baselines/egtr/status.md`
- `reproduction/baselines/egtr/checkpoint_manifest.md`
- `reproduction/baselines/egtr/eval_protocol.md`
- `docs/reproduction/baseline_matrix.md`

## Risks and Limitations

- Coding Agent must stop and report if EGTR PredCls mode is absent or
  incompatible with the approved evaluator.
- Coding Agent must stop and report if shared checkpoint initialization cannot
  be loaded with recorded diagnostics.
- Coding Agent must stop and report if train-only candidate generation would
  require validation or test labels.
- Coding Agent must stop and report if implementing EC-PPL requires changing
  evaluator semantics, labels, ground truth, or metric definitions.
- Claim-supporting experiment runs are not approved in this decision; those
  belong to the Experiment Runner stage after implementation checks.
- First Coding Agent implementation completed only protocol/artifact/check
  scaffolding. It did not complete full benchmark configs, model-control
  implementations, or claim-supporting training/evaluation.
- Second Coding Agent implementation completed approved PredCls benchmark
  config scaffolding and config/protocol guardrail checks. It did not run
  claim-supporting training/evaluation or generate approved train-only
  posterior artifacts.
- Existing exploratory posterior artifacts such as
  `outputs/q_vprs/partial_posterior_candidates_reltr_test5000/` are not
  automatically approved claim-supporting artifacts because their source split
  policy predates the revised train-only candidate/posterior requirement.

## Agent Disagreements

- Disagreement: none at implementation gate.
- Resolution: reviewer precheck recommends `accept-to-continue`; Research Lead
  approves the implementation gate with the boundaries above.
- Owner: coding_agent for implementation; research_lead for any stop-and-report
  decision.

## Next File to Edit

Code and tests listed in `research/implementation_spec.md`, but only by Coding
Agent under the approved implementation gate.

## Owner Agent

coding_agent

## Implementation Progress Audit

- Coding Agent: Euler.
- Scope completed:
  - EC-PPL predicate band table builder.
  - Candidate coverage builder.
  - Candidate manifest builder.
  - Posterior and hidden-proxy manifest builders.
  - Split leakage audit.
  - Run-plan builder.
  - Protocol guardrail checker.
  - Per-band metric summarizer.
  - Hidden-proxy ranking diagnostic.
  - Artifact collection manifest.
  - Analysis/protocol tests for the above.
- Scope not completed:
  - Full approved benchmark configs for every condition.
  - Prior-only, text-only, visual-ablation, candidate-negative, and
    equal-capacity model-control implementations.
  - Claim-supporting train-only candidate/posterior artifact generation.
  - Claim-supporting training/evaluation.
  - Reproduction guardrail run.
- Research Lead checks:
  - `python -m py_compile` on new EC-PPL scripts/tests: passed.
  - `python tools/analysis/build_ecppl_predicate_band_table.py --dry-run`:
    passed with head/body/tail counts `10/20/20`.
  - `python tools/analysis/build_ecppl_predicate_band_table.py`: passed on
    real `data/VisualGenome/predicate_frequencies.json`.
  - `python tools/analysis/check_ecppl_protocol.py --dry-run`: passed.
  - `python tools/analysis/evaluate_ecppl_hidden_proxy_ranking.py --dry-run`:
    passed and remained diagnostic-only.
  - Direct function-call tests for `tests/analysis/test_ecppl_artifacts.py` and
    `tests/analysis/test_ecppl_protocol_checks.py`: passed.
  - `python -m pytest ...`: not run successfully because the active base
    Python environment lacks `pytest`.
- No forbidden edits were observed in `lib/evaluation`, `data/VisualGenome`, or
  evaluator semantics during this Research Lead audit.

## Implementation Progress Audit 2

- Coding Agent: Maxwell.
- Scope completed:
  - Added approved PredCls condition configs for observed-only, EC-PPL,
    prior-only, text-only, visual-ablation, candidate-negative, and
    equal-capacity observed-only.
  - Added config fields for seeds `[13, 42, 2026]`, 30-epoch budget,
    validation `mR@100` checkpoint selection, PredCls marker, shared
    preprocessing, shared checkpoint placeholder, candidate manifest, posterior
    manifest, and control mode.
  - Extended `prepare_ecppl_run_plan.py` with all seven conditions.
  - Extended `check_ecppl_protocol.py` to audit config paths, shared protocol
    fields, control modes, forbidden evidence labels, non-evidence dry-runs,
    and run-plan/config `rel_partial_label_weighting` consistency.
  - Extended protocol tests for config-set checks, mismatched control modes,
    dry-run claim evidence rejection, equal-capacity observed-only weighting,
    and weighting mismatch rejection.
- Scope not completed:
  - Actual prior-only/text-only/visual-ablation posterior artifact generation.
  - Claim-supporting train-only candidate/posterior artifacts.
  - Claim-supporting training/evaluation.
  - Real checkpoint checksum/load diagnostics beyond run-plan placeholders.
- Research Lead checks:
  - `python -m py_compile` on updated config/protocol files: passed.
  - `python tools/analysis/check_ecppl_protocol.py --dry-run`: passed with
    expected non-evidence warnings.
  - `python tools/analysis/prepare_ecppl_run_plan.py ...` followed by
    `python tools/analysis/check_ecppl_protocol.py --run-plan ...`: passed
    across all seven conditions.
  - Direct function-call protocol tests: passed.
  - Research Lead identified and Coding Agent fixed an equal-capacity
    run-plan inconsistency where `rel_partial_label_weighting` was initially
    inferred as true for `equal_capacity_observed_only`.
- No forbidden edits were observed in `lib/evaluation`, `data/VisualGenome`, or
  evaluator semantics during this Research Lead audit.

## Implementation Progress Audit 3

- Coding Agent: Goodall.
- Scope completed:
  - Audited whether claim-supporting train-only candidate/posterior artifact
    generation can be completed under the current approved file list.
  - Strengthened candidate manifest provenance checks to require train-only
    claim-supporting candidate artifacts, matching metadata/row source splits,
    required candidate fields, source checksums, and explicit
    `claim_supporting_eligible` / `diagnostic_only` status.
  - Strengthened posterior-training manifest checks to require train-only
    source provenance and continuous `positive_posterior` / `negative_weight`
    fields in `[0, 1]`.
  - Kept hidden-proxy manifests diagnostic-only and ineligible as claim
    evidence.
  - Extended split-leakage audit to reject train-only manifests with non-train
    row splits, diagnostic-only train artifacts, or non-claim-eligible train
    artifacts.
  - Extended analysis tests for candidate provenance, posterior field
    validation, train/val row leakage rejection, and hidden-proxy
    diagnostic-only behavior.
- Stop report:
  - True train-only candidate/posterior artifact generation is blocked by
    `approved file list insufficient`.
  - The current implementation spec authorizes manifest/provenance/audit
    tooling, but does not authorize a generator/exporter such as
    `tools/analysis/export_partial_posterior_candidates.py`.
  - Existing exploratory artifacts, including
    `outputs/q_vprs/partial_posterior_candidates_reltr_test5000/`, must not be
    relabeled as approved train-only claim-supporting artifacts.
- Research Lead checks:
  - `python -m py_compile` on updated EC-PPL manifest/audit/test files:
    passed.
  - Direct function-call tests for `tests/analysis/test_ecppl_artifacts.py`:
    passed `9/9`.
  - Direct function-call tests for
    `tests/analysis/test_ecppl_protocol_checks.py`: passed `9/9`.
  - `python tools/analysis/check_ecppl_protocol.py --dry-run`: passed with
    expected non-evidence warnings.
  - `python -m pytest tests/analysis/test_ecppl_artifacts.py
    tests/analysis/test_ecppl_protocol_checks.py`: not run successfully because
    the active base Python environment lacks `pytest`.
- No forbidden edits were observed in `lib/evaluation`, `data/VisualGenome`, VG
  labels, ground truth, evaluator semantics, or metric definitions during this
  Research Lead audit.

## Research Lead Stop Decision

- Current implementation gate remains approved only for the already scoped
  files.
- Progress toward claim-supporting EC-PPL execution is blocked at the artifact
  generation layer until Research Lead revises `research/implementation_spec.md`
  and obtains reviewer precheck for a narrow train-only posterior generator.
- Next required decision before more Coding Agent work:
  - authorize a train-only candidate/posterior generator file or explicitly
    authorize adapting `tools/analysis/export_partial_posterior_candidates.py`;
  - specify allowed input sources and split policy for generating
    claim-supporting train artifacts;
  - preserve the ban on val/test label use, VG GT/evaluator/metric changes,
    and exploratory artifact promotion.

## Generator Extension Gate

- Gate: implementation generator extension
- Status: approved
- Approved by: research_lead
- Reviewer precheck: `accept-to-continue-generator-extension`
- Approved files:
  - `tools/analysis/export_ecppl_train_posterior_candidates.py`
  - `tests/analysis/test_ecppl_train_posterior_export.py`
  - Existing manifest/protocol files listed in `research/implementation_spec.md`
    may be touched only if needed to validate the new artifact contract.
- Explicitly read-only / forbidden for this slice:
  - `tools/analysis/export_partial_posterior_candidates.py`
  - `data/VisualGenome/*`
  - `lib/evaluation/*`
  - VG labels, ground truth, evaluator semantics, and metric definitions
  - `research/workflow_state.json`
- Approval conditions:
  - The generator must produce only train-split claim-supporting artifacts under
    `outputs/q_vprs/ecppl/`.
  - The generator must not read validation or test labels, test-derived
    co-occurrence, test hidden positives, or exploratory `test5000` artifacts.
  - The default output path must not contain `test5000`, `reltr_test`, `val`, or
    `test`.
  - The emitted artifact must include metadata-level and row-level
    `source_split=train`, source provenance, checksums, candidate identities,
    `positive_posterior`, `negative_weight`, and a claim boundary.
  - EC-PPL and controls that consume candidates must share the same candidate
    identity set.
  - If train-only feature artifacts are missing, Coding Agent must stop with a
    concrete missing-artifact report instead of falling back to old exploratory,
    validation, or test-split artifacts.
  - This approval does not authorize training, final evaluation, result claims,
    model-code expansion beyond the existing approved implementation spec, or
    any evaluator/data/metric change.
- Rationale:
  - The previous stop reason `approved file list insufficient` is resolved by a
    narrow new exporter file plus focused tests.
  - Reviewer found no blocking issues for the generator extension and judged
    the split/provenance/manifest contract sufficient for a focused Coding Agent
    slice.

## Implementation Progress Audit 4

- Coding Agent: Heisenberg.
- Scope completed:
  - Added `tools/analysis/export_ecppl_train_posterior_candidates.py`.
  - Added `tests/analysis/test_ecppl_train_posterior_export.py`.
  - Implemented a narrow train-only exporter interface that normalizes an
    already train-provenance candidate/posterior source into the sparse EC-PPL
    artifact consumed by training and matched controls.
  - Default output path is
    `outputs/q_vprs/ecppl/partial_posterior_candidates_train.json`.
  - Dry-run mode emits a synthetic schema probe with
    `diagnostic_only=true` and `claim_supporting_eligible=false`.
  - Real mode requires `--input-feature-artifact` with explicit
    `metadata.source_split=train` and checksum/provenance; missing or unsafe
    provenance stops with a concrete error.
  - Supported control modes: `full`, `prior_only`, `text_only`,
    `visual_ablation`, and `candidate_negative`, with shared candidate
    identity.
  - Added optional `--band-table` support and `metadata.per_band_counts`;
    candidates without a band table are counted as `unknown`.
  - Strengthened manifest builders so dry-run/diagnostic artifacts cannot be
    laundered into claim-supporting candidate or posterior-training manifests.
- Scope not completed:
  - No real full-VG train-only EC-PPL artifact was generated because a
    claim-supporting train-only feature artifact has not yet been provided or
    approved.
  - No training, validation calibration, final evaluation, or result claim was
    run.
- Research Lead checks:
  - `python -m py_compile` on exporter, manifest builders, leakage audit, and
    updated tests: passed.
  - `python tests/analysis/test_ecppl_train_posterior_export.py`: passed
    `9/9`.
  - Direct function-call tests for `tests/analysis/test_ecppl_artifacts.py`:
    passed `12/12`.
  - `python tools/analysis/export_ecppl_train_posterior_candidates.py
    --dry-run --output /tmp/ecppl_dry_run_candidates_train.json`: passed and
    emitted `per_band_counts={"unknown": 2}`,
    `diagnostic_only=true`, `claim_supporting_eligible=false`.
  - Real-mode synthetic train-provenance fixture plus band table: passed and
    emitted train-only rows with `per_band_counts={"head": 1, "tail": 1}`.
  - Real-mode missing input: correctly failed with `missing-artifact:
    --input-feature-artifact is required outside --dry-run`.
  - Dry-run exporter output passed to `build_ecppl_candidate_manifest.py`:
    correctly failed because diagnostic artifacts are not claim-supporting.
  - Synthetic train-provenance exporter output passed through candidate
    manifest, posterior manifest, and split-leakage audit: passed.
  - `python tools/analysis/check_ecppl_protocol.py --dry-run`: passed with
    expected non-evidence warnings.
  - `python -m pytest tests/analysis/test_ecppl_train_posterior_export.py`:
    not run successfully because the active base Python environment lacks
    `pytest`.
- No forbidden edits were observed in `data/VisualGenome`, `lib/evaluation`, VG
  labels, ground truth, evaluator semantics, metric definitions, or
  `tools/analysis/export_partial_posterior_candidates.py` during this Research
  Lead audit.
- Remaining blocker before claim-supporting EC-PPL training:
  - Produce or authorize a train-only feature artifact with explicit
    provenance/checksum/source split that the exporter can consume. The current
    exporter is a safe normalization/gating layer; it intentionally does not
    mine validation/test annotations or reuse old exploratory `test5000`
    artifacts.

## Train Posterior Source Builder Gate

- Gate: implementation train posterior source extension
- Status: approved
- Approved by: research_lead
- Reviewer precheck: `accept-to-continue-train-posterior-source-extension`
- Approved files:
  - `tools/analysis/build_ecppl_train_posterior_source.py`
  - `tests/analysis/test_ecppl_train_posterior_source.py`
  - Existing exporter/manifest/protocol files listed in
    `research/implementation_spec.md` may be touched only if needed to validate
    the new source artifact contract.
- Explicitly read-only / forbidden for this slice:
  - `tools/analysis/evaluate_vg_learned_feature_posterior.py`
  - `tools/analysis/evaluate_vg_penet_conditioned_reliability.py`
  - `tools/analysis/export_partial_posterior_candidates.py`
  - `data/VisualGenome/*`
  - `lib/evaluation/*`
  - VG labels, ground truth, evaluator semantics, and metric definitions
  - `research/workflow_state.json`
- Approval conditions:
  - The source builder may read `data/VisualGenome/train.json`, `rel.json`, and
    `predicate_frequencies.json` as read-only inputs, but must use only
    `rel["train"]`; access to `rel["val"]` or `rel["test"]` is a violation.
  - The source builder must not import or reuse exploratory all-split helpers,
    including `read_vg_relations()` from
    `tools/analysis/evaluate_vg_learned_feature_posterior.py`.
  - Candidate identity and source rows must be derived only from train-split
    annotations, train-derived predicate frequencies, or explicitly
    train-provenance optional artifacts.
  - Optional text, NLI, relation-feature, or visual-evidence artifacts must
    carry explicit train-safe provenance or be label-free semantic artifacts;
    unknown, validation, test, `test5000`, or `reltr_test` sources must be
    rejected.
  - In `--strict-feature-provenance` mode, missing required train-provenance
    feature artifacts must stop with a concrete missing-artifact/provenance
    error.
  - If no train-safe visual/relation feature artifact exists, the builder may
    only stop or emit an explicitly labeled prior/text-safe source with
    `visual_feature_status=missing`; such an artifact must not be interpreted
    as evidence for the visual-evidence EC-PPL claim.
  - Dry-run outputs must remain `diagnostic_only=true` and
    `claim_supporting_eligible=false`.
  - This approval does not authorize training, validation calibration, final
    evaluation, result claims, model-code expansion beyond the existing
    approved implementation spec, or any evaluator/data/metric change.
- Rationale:
  - Reviewer found no blocking issues for the train posterior source builder
    interface.
  - The extension closes the remaining gap between train-only VG annotations /
    train-provenance optional artifacts and the already approved
    `partial_posterior_candidates_train.json` exporter.
  - The approval preserves the claim boundary: source artifacts are training
    inputs, not benchmark labels, hidden positives, or final performance
    evidence.

## Implementation Progress Audit 5

- Coding Agent: Jason.
- Scope completed:
  - Added `tools/analysis/build_ecppl_train_posterior_source.py`.
  - Added `tests/analysis/test_ecppl_train_posterior_source.py`.
  - Implemented a train-only posterior source builder that reads
    `data/VisualGenome/train.json`, `data/VisualGenome/rel.json`, and
    `data/VisualGenome/predicate_frequencies.json` as read-only sources and
    extracts only `rel["train"]`.
  - Implemented dry-run output with `diagnostic_only=true` and
    `claim_supporting_eligible=false`.
  - Implemented `--strict-feature-provenance`; missing train-safe feature
    artifact fails with a concrete missing-artifact error.
  - Implemented train-only source rows with subject/object labels, observed
    predicate, candidate predicate, rank, posterior score, negative weight,
    prior/text/visual-ablation columns, and row-level `source_split=train`.
  - Generated `outputs/q_vprs/ecppl/train_posterior_source.json` from full VG
    train annotations.
- Generated artifact audit:
  - Path: `outputs/q_vprs/ecppl/train_posterior_source.json`.
  - Size: `564143823` bytes.
  - Rows: `946926`.
  - Metadata: `schema=ecppl_train_posterior_source_v1`,
    `source_split=train`, `generation_scope=full_vg_train`,
    `diagnostic_only=false`, `claim_supporting_eligible=true`,
    `visual_feature_status=missing`.
  - `outputs/` is ignored by `.git/info/exclude`, so the large artifact is not
    staged as repository code.
- Research Lead checks:
  - Inspected builder source: no import/call/reference to forbidden
    exploratory helpers such as `read_vg_relations()`,
    `evaluate_vg_learned_feature_posterior.py`,
    `evaluate_vg_penet_conditioned_reliability.py`, or
    `export_partial_posterior_candidates.py`.
  - Inspected VG input structure: `rel.json` has `train`, `val`, and `test`
    keys; builder uses `extract_train_relations(rel_payload)["train"]` only,
    and tests include a val/test tripwire.
  - `python -m py_compile tools/analysis/build_ecppl_train_posterior_source.py
    tests/analysis/test_ecppl_train_posterior_source.py`: passed.
  - `python tests/analysis/test_ecppl_train_posterior_source.py`: passed
    `8/8`.
  - `python tools/analysis/build_ecppl_train_posterior_source.py --dry-run
    --output /tmp/ecppl_train_posterior_source_dry_run.json`: passed and
    emitted `diagnostic_only=true`, `claim_supporting_eligible=false`.
  - `python tools/analysis/build_ecppl_train_posterior_source.py
    --strict-feature-provenance ...`: correctly failed with
    `missing-artifact: --strict-feature-provenance requires a train-safe
    --feature-artifact`.
  - Full artifact metadata and first/last rows were loaded and inspected; all
    inspected rows have `source_split=train` and posterior/weight fields.
  - `python -m pytest tests/analysis/test_ecppl_train_posterior_source.py`:
    not run successfully because the active base Python environment lacks
    `pytest`.
- No forbidden edits were observed in `data/VisualGenome`, `lib/evaluation`, VG
  labels, ground truth, evaluator semantics, metric definitions, or the
  forbidden exploratory scripts during this Research Lead audit.
- Claim boundary:
  - The generated source artifact is train-only and claim-eligible as a
    source/provenance artifact, but `visual_feature_status=missing`.
  - Therefore it can support pipeline progression, candidate generation, and
    prior/text-safe control construction, but it must not be interpreted as
    evidence for the visual-evidence EC-PPL claim.
  - Full EC-PPL claim support still requires either an approved train-safe
    visual/relation feature artifact or later evidence that full EC-PPL beats
    prior-only, text-only, visual-ablation, and candidate-negative controls
    under the pre-registered PredCls protocol.

## Implementation Progress Audit 6

- Scope completed:
  - Converted the audited train-only source artifact into train-only posterior
    candidate artifacts.
  - Generated shared and condition-specific posterior artifacts under
    `outputs/q_vprs/ecppl/`.
  - Generated candidate and posterior manifests, candidate coverage, split
    leakage audit, updated protocol check, and artifact collection output.
  - Added protocol/artifact guardrails so `visual_feature_status=missing` cannot
    be used as claim-supporting visual-evidence EC-PPL execution.
- Generated artifacts:
  - `partial_posterior_candidates_train.json`: `946926` train rows.
  - `posterior_continuous_full.json`: `946926` train rows.
  - `posterior_prior_only.json`: `946926` train rows.
  - `posterior_text_only.json`: `946926` train rows.
  - `posterior_visual_ablation.json`: `946926` train rows.
  - `posterior_candidate_negative.json`: `946926` train rows.
  - `candidate_manifest.json`.
  - `posterior_training_manifest.json`.
  - `posterior_training_manifest_prior_only.json`.
  - `posterior_training_manifest_text_only.json`.
  - `posterior_training_manifest_visual_ablation.json`.
  - `posterior_training_manifest_candidate_negative.json`.
  - `candidate_coverage.json`.
  - `split_leakage_audit.json`.
  - `artifact_collection.json`.
  - Updated `protocol_check.json`.
- Candidate coverage:
  - Head: `10/10` predicates covered, `673801` candidate rows,
    `29188` relation keys.
  - Body: `20/20` predicates covered, `222989` candidate rows,
    `12244` relation keys.
  - Tail: `20/20` predicates covered, `50136` candidate rows,
    `2560` relation keys.
- Control identity audit:
  - `full`, `prior_only`, `text_only`, `visual_ablation`, and
    `candidate_negative` all share candidate identity hash
    `00013e3e028a01e52176be24286a17615335d1339fe7d996f9c0dc0428aa6ceb`.
  - All audited rows have `source_split=train`.
  - All condition artifacts report `diagnostic_only=false` and
    `claim_supporting_eligible=true` as train-source artifacts.
- Research Lead checks:
  - `python tools/analysis/export_ecppl_train_posterior_candidates.py ...`
    generated the shared and condition-specific train artifacts.
  - `python tools/analysis/build_ecppl_candidate_manifest.py ...`: passed.
  - `python tools/analysis/build_ecppl_posterior_manifest.py ...`: passed for
    full, prior-only, text-only, visual-ablation, and candidate-negative
    artifacts.
  - `python tools/analysis/build_ecppl_candidate_coverage.py ...`: passed.
  - `python tools/analysis/audit_ecppl_split_leakage.py ...`: passed with
    `ok=true` across candidate and posterior manifests.
  - `python tools/analysis/check_ecppl_protocol.py --dry-run`: passed as a
    non-executing implementation audit and emitted the expected warning:
    `visual_feature_status=missing; cannot support visual-evidence claim`.
  - A synthetic claim-supporting plan with the current artifacts correctly
    failed protocol check because EC-PPL config declares visual evidence enabled
    while artifact provenance records `visual_feature_status=missing`.
  - `python tools/analysis/collect_ecppl_artifact_manifest.py --root
    outputs/q_vprs/ecppl`: passed as a collection command but reported
    `ok=false` because `hidden_proxy_manifest.json` remains missing.
  - `python tests/analysis/test_ecppl_protocol_checks.py`: passed `13/13`.
  - `conda run -n hsg python3 tests/analysis/test_ecppl_protocol_checks.py`:
    passed `13/13`.
- Guardrail changes:
  - `tools/analysis/collect_ecppl_artifact_manifest.py` now requires the new
    train source, shared candidate artifact, coverage, split audit, and
    condition-specific posterior manifests.
  - `tools/analysis/check_ecppl_protocol.py` now performs artifact
    compatibility auditing. If `visual_feature_status=missing` while EC-PPL
    config declares `ecppl_visual_evidence='enabled'`, non-executing plans warn
    and claim-supporting plans fail.
  - `tests/analysis/test_ecppl_protocol_checks.py` now covers the visual
    missing warning/failure split and the train-safe visual non-failure case.
- No forbidden edits were observed in `data/VisualGenome`, `lib/evaluation`,
  model files, VG labels, ground truth, evaluator semantics, metric
  definitions, or forbidden exploratory scripts during this Research Lead
  audit.
- Claim boundary:
  - Current train artifacts are split-safe and useful for implementation audit,
    candidate coverage, and prior/text-safe control plumbing.
  - They must not be used as claim-supporting full visual-evidence EC-PPL
    training artifacts because source provenance records
    `visual_feature_status=missing`.
  - The next research-critical blocker is an approved train-safe visual or
    relation feature artifact, or a revised claim that explicitly limits this
    stage to prior/text-safe partial-label learning.

## Visual/Relation Feature Provenance Audit

- Research Lead audit date: 2026-07-08.
- Purpose:
  - Check whether any existing visual/relation feature artifact can close the
    remaining `visual_feature_status=missing` blocker for EC-PPL.
  - Preserve the claim boundary before authorizing any Experiment Runner work.
- Artifacts inspected:
  - `outputs/q_vprs/reltr_relation_features_all_smoke/`.
  - `outputs/q_vprs/reltr_relation_features_all_test1000/`.
  - `outputs/q_vprs/reltr_relation_features_all_test5000/`.
  - `outputs/analysis/primitive_discovery/motifs_on_family/features/`.
  - `outputs/analysis/primitive_discovery/reltr_on_family/features/`.
  - `outputs/gen_sgg/exp015_clip_probe/clip_roi_features.jsonl`.
  - `outputs/q_vprs/frontend_cache/vg_exp009_val_ids*/`.
  - `outputs/q_vprs/frontend_cache/vg_full_global_pair/`.
- Evidence:
  - RelTR relation-feature metadata rows begin with image IDs `2315353` and
    `2315354`; `data/VisualGenome/rel.json` places both IDs in `test`.
  - The RelTR feature paths contain `test1000` / `test5000`, and their
    `coverage_report.json` files do not provide source-split or claim-boundary
    provenance.
  - Primitive-discovery feature metadata also begins with image ID `2315354`,
    which is in `test`, and the feature coverage reports do not provide
    train-only source provenance.
  - The old CLIP ROI probe artifact has no approved train-only metadata,
    checksum contract, row-level source split, or EC-PPL claim boundary.
  - `outputs/q_vprs/frontend_cache/vg_exp009_val_ids*` manifests are val/test
    smoke caches, not train-only relation evidence.
  - `outputs/q_vprs/frontend_cache/vg_full_global_pair/` contains train cache
    manifests with `57724` train records, and sampled `.pt` files record
    `source.split=train`. However, the same directory also contains val cache
    manifests/files, and the tensors are image-level frontend caches
    (`clip_features_raw`, `detector_boxes`, `detector_coco_logits`,
    `detector_queries`), not subject-object relation-level evidence scores or
    posterior targets.
  - Current `tools/analysis/build_ecppl_train_posterior_source.py` validates
    optional feature-artifact provenance but does not consume visual features
    to change `positive_posterior` or `negative_weight`; it still emits
    `posterior_source_policy=train_only_prior_text_safe_scores_no_visual_evidence`
    when generated without a true relation-evidence source.
- Decision:
  - No existing inspected artifact is approved as a claim-supporting
    train-safe visual/relation posterior source for EC-PPL.
  - Existing RelTR, primitive-discovery, CLIP probe, and val/test frontend cache
    artifacts remain exploratory or diagnostic-only for this EC-PPL chain.
  - `vg_full_global_pair` train manifests may be considered only as raw
    train-safe frontend-cache inputs for a future, separately approved
    relation-evidence builder. They must not be passed directly as if they were
    EC-PPL visual evidence.
- Current blocker:
  - Full visual-evidence EC-PPL remains blocked by missing train-only
    relation-level evidence construction.
  - Prior/text-safe EC-PPL plumbing remains valid for implementation audit and
    control construction, but not for the main visual-evidence claim.
- Next required gate:
  - Revise `research/implementation_spec.md` with a narrow train-only
    relation-evidence source builder, then obtain reviewer precheck before any
    Coding Agent edits. The builder must consume only train-safe frontend
    cache manifests or label-free semantic artifacts, emit row-level
    provenance/checksums, and prove that visual evidence changes the posterior
    relative to prior/text-only controls.

## Train Relation-Evidence Source Builder Gate

- Gate: implementation train relation-evidence source extension.
- Status: approved.
- Approved by: research_lead.
- Reviewer precheck:
  - `research/review.md` section
    `Train Relation-Evidence Source Builder Precheck`.
  - Recommendation:
    `accept-to-continue-train-relation-evidence-extension`.
  - Blocking issues: none for this narrow pre-implementation interface.
- Approved files:
  - `tools/analysis/build_ecppl_train_relation_evidence_source.py`.
  - `tests/analysis/test_ecppl_train_relation_evidence_source.py`.
  - `tools/analysis/check_ecppl_protocol.py`, only for relation-evidence
    artifact compatibility checks.
  - `tools/analysis/collect_ecppl_artifact_manifest.py`, only to list the new
    relation-evidence source artifact.
  - `tools/analysis/export_ecppl_train_posterior_candidates.py`, only if
    needed to preserve source metadata from the new posterior source while
    keeping candidate identity and row schema backward compatible.
- Explicitly read-only / forbidden for this slice:
  - `data/VisualGenome/*`.
  - `lib/evaluation/*`.
  - model files, loss files, dataloaders, and configs unless already approved
    elsewhere for a separate gate.
  - VG labels, ground truth, evaluator semantics, metric definitions, and
    baseline filtering.
  - `research/workflow_state.json`.
  - Old RelTR, primitive-discovery, CLIP probe, `test5000`, validation, test,
    or provenance-unknown artifacts as claim-supporting inputs.
- Approval conditions:
  - Candidate identity must come from an approved train-only source artifact
    and must remain identical across full/prior/text/visual-ablation/control
    exports.
  - Visual evidence must be computed only from frozen frontend cache records
    admitted by explicit train-only manifests plus per-file `source.split=train`
    checks, or from label-free semantic artifacts with recorded checksums.
  - The builder may read `data/VisualGenome/train.json` and `rel.json` as
    read-only inputs only to recover train image sizes, train GT
    subject/object boxes, and `rel["train"]` subject/object indices for
    relation-conditioned patch pooling. It must not read `rel["val"]`,
    `rel["test"]`, validation annotations, or test annotations.
  - Claim-eligible visual evidence must pool CLIP patch features over
    subject/object/union regions derived from the train relation boxes. A
    global image-level patch mean shared by all relations in an image is not
    sufficient for `visual_feature_status=train_relation_evidence_available`.
  - The builder must reject val/test/unknown split manifests, mixed directories
    without explicit train-only allowlists, unsafe path tokens, and per-file
    split mismatches.
  - CLIP image features may be compared only with CLIP text/triplet embeddings
    in the same embedding space; E5/BGE-style embeddings may be used only as
    text-control or diagnostic inputs.
  - Geometry may be auxiliary evidence, but geometry-only outputs must not set
    `visual_feature_status=train_relation_evidence_available`.
  - The output must record `prior_posterior`, `text_posterior`,
    `visual_ablation_posterior`, `visual_evidence_score`,
    `visual_delta_from_prior`, `positive_posterior`, `negative_weight`,
    row-level `source_split=train`, source checksums, and a deterministic
    no-val/no-test posterior fusion policy.
  - If the non-diagnostic output leaves `positive_posterior` identical to the
    prior-only score for all rows, Coding Agent must stop or mark the artifact
    diagnostic-only and claim-ineligible.
  - This approval does not authorize training, validation calibration, final
    evaluation, result claims, model-code expansion, evaluator/data/metric
    changes, or promotion of prior/text-safe artifacts to the visual-evidence
    claim.
- Rationale:
  - The current EC-PPL artifact chain is split-safe but visually missing. The
    provenance audit shows no existing relation feature artifact can be
    promoted safely.
  - The approved extension creates a narrow, auditable path from train-only
    frozen frontend cache to relation-level visual evidence, while preserving
    matched controls and preventing leakage through old val/test/test5000
    artifacts.
- Next owner:
  - coding_agent for the approved offline relation-evidence builder slice.
  - research_lead for post-implementation audit before any Experiment Runner
    claim-supporting run.

## Implementation Progress Audit 7

- Coding Agent: Euclid.
- Scope completed:
  - Added `tools/analysis/build_ecppl_train_relation_evidence_source.py`.
  - Added `tests/analysis/test_ecppl_train_relation_evidence_source.py`.
  - Extended `tools/analysis/check_ecppl_protocol.py` to audit
    train-relation-evidence metadata, including schema, source split,
    diagnostic/claim boundary, `visual_feature_status`,
    `spatial_pooling_policy`, candidate identity preservation, and rejection
    of global image-level pooling metadata for claim-supporting plans.
  - Extended `tools/analysis/collect_ecppl_artifact_manifest.py` to require
    `train_relation_evidence_source.json`.
  - Implemented explicit train-only frontend-cache manifest allowlists,
    per-file `source.split=train` checks, CLIP image/text dimensional
    compatibility checks, deterministic no-val/no-test posterior fusion,
    checksum/provenance recording, and diagnostic-only dry-run behavior.
  - Implemented relation-conditioned visual pooling from train GT
    subject/object/union boxes by reading `data/VisualGenome/train.json` and
    only `rel["train"]` from `data/VisualGenome/rel.json` as read-only inputs.
  - Added tests for val/test/unknown manifest rejection, mixed-cache
    allowlists, per-file split mismatch, train relation tripwire behavior,
    relation-conditioned pooling, global-vector rejection, candidate identity,
    provenance/checksum fields, diagnostic protocol rejection, and incompatible
    CLIP image/text dimensions.
- Research Lead checks:
  - `conda run -n hsg python3 -m py_compile
    tools/analysis/build_ecppl_train_relation_evidence_source.py
    tests/analysis/test_ecppl_train_relation_evidence_source.py
    tools/analysis/check_ecppl_protocol.py
    tools/analysis/collect_ecppl_artifact_manifest.py`: passed.
  - `conda run -n hsg python3
    tests/analysis/test_ecppl_train_relation_evidence_source.py`: passed
    `15/15`.
  - `conda run -n hsg python3
    tests/analysis/test_ecppl_protocol_checks.py`: passed `13/13`.
  - `conda run -n hsg python3
    tests/analysis/test_ecppl_train_posterior_export.py`: passed `9/9`.
  - `conda run -n hsg python3
    tools/analysis/build_ecppl_train_relation_evidence_source.py --dry-run
    --output /tmp/ecppl_train_relation_evidence_source_dry_run.json`: passed
    and emitted `diagnostic_only=true`,
    `claim_supporting_eligible=false`,
    `visual_feature_status=diagnostic_synthetic_relation_evidence`, and
    `spatial_pooling_policy=gt_subject_object_union_patch_pooling`.
  - `conda run -n hsg python3 tools/analysis/check_ecppl_protocol.py
    --dry-run --output /tmp/ecppl_protocol_check_after_relation_builder.json`:
    passed as non-executing audit with the expected visual-evidence warning
    because no claim-eligible relation-evidence artifact exists yet.
  - `conda run -n hsg python3
    tools/analysis/collect_ecppl_artifact_manifest.py --root
    outputs/q_vprs/ecppl --output
    /tmp/ecppl_artifact_collection_after_relation_builder.json`: ran and
    reported `ok=false` with missing
    `train_relation_evidence_source.json` and `hidden_proxy_manifest.json`.
  - Real current-cache attempt using
    `outputs/q_vprs/frontend_cache/vg_full_global_pair/manifest_train_s0_n11545.json`
    and
    `data/VisualGenome/vg_pair_triplet_text_embeddings_clip_prompt4.pt`
    failed as expected with
    `incompatible-space: visual cache feature dim 768 ... does not match CLIP
    triplet text embedding dim 512 ... refusing projection/adapter`; no output
    artifact was created.
  - `conda run -n hsg python3 -m pytest ...`: not run successfully because
    `pytest` is unavailable in `hsg` (`No module named pytest`).
- No forbidden edits were observed in model files, dataloaders, configs,
  `data/VisualGenome`, `lib/evaluation`, VG labels, ground truth, evaluator
  semantics, metric definitions, or `research/workflow_state.json`.
- Claim boundary:
  - The relation-evidence builder implementation is accepted as a guarded
    offline infrastructure slice.
  - No claim-supporting `train_relation_evidence_source.json` exists yet.
  - Full visual-evidence EC-PPL remains blocked by the current feature-space
    mismatch: existing frontend cache stores 768-dimensional CLIP vision hidden
    patch features, while existing triplet text embeddings are 512-dimensional
    CLIP text projection embeddings.
  - The next required research decision is whether to create a train-only
    projected CLIP patch cache in the shared CLIP projection space, or to
    provide an equally justified label-free text/visual artifact in the same
    embedding space. No learned adapter or post-hoc projection is approved.

## Train CLIP Projection Cache Builder Gate

- Gate: implementation train CLIP projection-cache extension.
- Status: approved.
- Approved by: research_lead.
- Reviewer precheck:
  - `research/review.md` section
    `Train CLIP Projection Cache Builder Precheck`.
  - Recommendation:
    `accept-to-continue-train-clip-projection-cache-extension`.
  - Blocking issues: none for this narrow pre-implementation interface.
- Feasibility evidence:
  - Base Python CPU can load local `openai/clip-vit-base-patch16` and reports
    `visual_projection` shape `(512, 768)`, `text_projection` shape
    `(512, 512)`, vision hidden size `768`, and projection dimension `512`.
  - `hsg` currently cannot load the cached HF `.bin` CLIP weights with
    Transformers because torch `2.5.1` is below the library safety threshold
    for `torch.load`; this environment exception is allowed only for offline
    CPU artifact generation if recorded in metadata, and must not support GPU,
    training, or reproduction claims.
  - Existing train frontend-cache manifests under
    `outputs/q_vprs/frontend_cache/vg_full_global_pair/` contain six
    `manifest_train*.json` files with `57724` train records.
- Approved files:
  - `tools/analysis/build_ecppl_train_clip_projection_cache.py`.
  - `tests/analysis/test_ecppl_train_clip_projection_cache.py`.
  - `tools/analysis/build_ecppl_train_relation_evidence_source.py`, only to
    accept/validate projected 512-dimensional train patch cache records.
  - `tools/analysis/check_ecppl_protocol.py`, only for projection-cache
    provenance checks if needed.
  - `tools/analysis/collect_ecppl_artifact_manifest.py`, only to list the new
    projection-cache manifest if needed.
- Explicitly read-only / forbidden for this slice:
  - model files, dataloaders, losses, configs, `data/VisualGenome/*`, and
    `lib/evaluation/*`.
  - VG labels, ground truth, evaluator semantics, metric definitions,
    checkpoint policy, seed policy, and baseline filtering.
  - `research/workflow_state.json`.
  - Learned projections, learned adapters, or any projection fitted from VG
    labels.
  - Validation/test/test5000/reltr_test/provenance-unknown artifacts as
    claim-supporting inputs.
- Approval conditions:
  - The projection must use frozen `openai/clip-vit-base-patch16`
    `visual_projection` with shape `(512, 768)`.
  - Inputs must be explicit train-only frontend-cache manifests and per-file
    cache records with `source.split=train`.
  - Outputs must be written under
    `outputs/q_vprs/ecppl/projected_clip_patch_cache/` and must not overwrite
    the original frontend cache.
  - Output records must preserve image identity and token order, record CLS
    keep/drop policy, projection source, projection-weight checksum, input
    manifest checksums, input cache checksums, input feature key/shape, output
    shape, normalization policy, and row-level `source_split=train`.
  - Projected patch vectors must be 512-dimensional and L2-normalized after
    projection.
  - If the cached 768-dimensional tokens are incompatible with the frozen CLIP
    `visual_projection` input contract, Coding Agent must stop or mark outputs
    diagnostic-only and claim-ineligible.
  - This approval does not authorize training, validation calibration, final
    evaluation, result claims, model-code expansion, evaluator/data/metric
    changes, or promotion of cache artifacts alone to the visual-evidence
    claim.
- Rationale:
  - The current blocker is a feature-space mismatch, not data leakage.
  - Frozen CLIP `visual_projection` is the most natural way to align the image
    patch cache with the already approved CLIP text triplet projection space
    without adding learned capacity or a new semantic embedding policy.
- Next owner:
  - coding_agent for the approved offline projection-cache builder slice.
  - research_lead for post-implementation audit and for deciding whether to
    generate a claim-eligible `train_relation_evidence_source.json`.

## Implementation Progress Audit 8

- Coding Agent: Euclid.
- Scope completed:
  - Added `tools/analysis/build_ecppl_train_clip_projection_cache.py`.
  - Added `tests/analysis/test_ecppl_train_clip_projection_cache.py`.
  - Extended `tools/analysis/build_ecppl_train_relation_evidence_source.py` so
    relation evidence can consume only provenance-valid projected
    `projected_clip_features` records in 512-dimensional CLIP projection
    space.
  - Extended `tests/analysis/test_ecppl_train_relation_evidence_source.py` for
    projected-cache acceptance and diagnostic-cache rejection.
  - Extended `tools/analysis/collect_ecppl_artifact_manifest.py` to list
    `projected_clip_patch_cache/manifest_train_projected.json`.
  - Implemented explicit train-only frontend-cache manifest allowlists,
    per-file `source.split=train` checks, 768-dimensional input checks,
    frozen CLIP `visual_projection` shape checks, 512-dimensional projected
    output checks, L2 normalization, token-order preservation with
    `cls_policy=keep`, projection/input checksum recording, source provenance,
    and no-overwrite checks.
- Research Lead audit fixes requested and completed:
  - External or in-memory `--projection-matrix` inputs are now forced
    `diagnostic_only=true` and `claim_supporting_eligible=false` with
    `diagnostic_reason=external_projection_matrix_not_claim_eligible`.
  - Only `projection_loader.loader_kind=transformers_clip_model` can remain
    claim-eligible when all other full-run conditions hold.
  - `--dry-run` now refuses to overwrite an existing projected manifest unless
    `--overwrite` is explicit.
  - Relation-evidence loading now rejects projected cache records whose source
    provenance is `diagnostic_only=true`, missing `diagnostic_only=false`, or
    `claim_supporting_eligible=false`.
- Research Lead checks:
  - Inspected the projection builder, relation-evidence projected-cache
    validation path, projection-cache tests, relation-evidence tests, protocol
    checks, and artifact collector.
  - `conda run -n hsg python3 -m py_compile
    tools/analysis/build_ecppl_train_clip_projection_cache.py
    tests/analysis/test_ecppl_train_clip_projection_cache.py
    tools/analysis/build_ecppl_train_relation_evidence_source.py
    tests/analysis/test_ecppl_train_relation_evidence_source.py
    tools/analysis/check_ecppl_protocol.py
    tools/analysis/collect_ecppl_artifact_manifest.py
    tests/analysis/test_ecppl_protocol_checks.py`: passed.
  - `conda run -n hsg python3
    tests/analysis/test_ecppl_train_clip_projection_cache.py`: passed
    `12/12`.
  - `conda run -n hsg python3
    tests/analysis/test_ecppl_train_relation_evidence_source.py`: passed
    `18/18`.
  - `conda run -n hsg python3
    tests/analysis/test_ecppl_protocol_checks.py`: passed `13/13`.
  - `conda run -n hsg python3
    tools/analysis/build_ecppl_train_clip_projection_cache.py --dry-run ...`:
    passed with `diagnostic_only=true`, `claim_supporting_eligible=false`, and
    no projection-weight checksum.
  - `conda run -n hsg python3
    tools/analysis/build_ecppl_train_relation_evidence_source.py --dry-run
    ...`: passed with `visual_feature_status=diagnostic_synthetic_relation_evidence`
    and `claim_supporting_eligible=false`.
  - `conda run -n hsg python3
    tools/analysis/collect_ecppl_artifact_manifest.py --root
    outputs/q_vprs/ecppl ...`: ran and reported `ok=false` because
    `projected_clip_patch_cache/manifest_train_projected.json`,
    `train_relation_evidence_source.json`, and `hidden_proxy_manifest.json`
    are missing.
  - `conda run -n hsg python3 -m pytest
    tests/analysis/test_ecppl_train_clip_projection_cache.py
    tests/analysis/test_ecppl_train_relation_evidence_source.py
    tests/analysis/test_ecppl_protocol_checks.py`: not run successfully
    because `pytest` is unavailable in `hsg` (`No module named pytest`).
  - Base Python CPU smoke using local `openai/clip-vit-base-patch16` on one
    train frontend-cache record passed and wrote only to `/tmp`; output
    features had shape `[197, 512]`, L2 norms approximately `1.0`, loader kind
    `transformers_clip_model`, and remained diagnostic-only because
    `--max-records 1` was used.
  - The same one-record projection attempt in `hsg` failed as expected with
    `projection-load-error`, matching the recorded local PyTorch/Transformers
    safety limitation. The builder did not fall back to an arbitrary
    projection.
  - No files were created under
    `outputs/q_vprs/ecppl/projected_clip_patch_cache/` during this audit.
- No forbidden edits were observed in `data/VisualGenome`, `lib/evaluation`,
  VG labels, ground truth, evaluator semantics, metric definitions, or
  `research/workflow_state.json` during this Research Lead audit.
- Claim boundary:
  - The projection-cache builder is accepted as guarded offline infrastructure
    for resolving the 768-dimensional vision hidden to 512-dimensional CLIP
    projection-space mismatch.
  - No claim-supporting
    `outputs/q_vprs/ecppl/projected_clip_patch_cache/manifest_train_projected.json`
    exists yet.
  - No claim-supporting `train_relation_evidence_source.json` exists yet.
  - A projected cache alone is not visual-evidence EC-PPL evidence. The visual
    claim remains blocked until a full train-only projected cache is generated
    with frozen CLIP projection provenance, consumed by the relation-evidence
    builder, shown to change posterior rows relative to prior/text controls,
    and accepted by manifest/leakage/protocol checks.
- Next required decision:
  - Research Lead may either authorize generating the full train-only
    projected cache using a safe CPU/base-Python or torch>=2.6 environment with
    recorded metadata, or keep the visual EC-PPL path blocked and continue only
    prior/text-safe implementation audit work.

## Full Train CLIP Projection Cache Generation Decision

- Decision: authorize full train-only projected CLIP cache generation.
- Scope:
  - Generate only the offline projected patch cache under
    `outputs/q_vprs/ecppl/projected_clip_patch_cache/`.
  - Use only explicit train frontend-cache shard manifests from
    `outputs/q_vprs/frontend_cache/vg_full_global_pair/`.
  - Do not run training, validation calibration, final evaluation, or result
    claims.
  - Do not change model code, dataloaders, configs, evaluator, VG labels,
    ground truth, metric definitions, checkpoint policy, seed policy, or
    baseline filtering.
- Preflight evidence:
  - Workspace filesystem has sufficient free space (`65T` available on
    `/workspace`).
  - Input frontend cache shard size is about `20.05 GiB`; projected tensor
    payload estimate is about `21.69 GiB` before PyTorch file overhead.
  - Five train shard manifests contain `57723` unique image records with no
    missing cache paths and all declared shapes `[197, 768]`.
  - The singleton `manifest_train.json` duplicates image `498334` from
    `manifest_train_s0_n11545.json`; it must be excluded from the full
    allowlist to avoid duplicate image IDs.
  - Base Python CPU can load local `openai/clip-vit-base-patch16` and project a
    one-record diagnostic fixture from the five-shard allowlist; output shape
    was `[197, 512]`, vectors were L2-normalized, loader kind was
    `transformers_clip_model`, and the output remained diagnostic-only because
    `--max-records 1` was used.
  - `hsg` still fails to load the cached HF `.bin` CLIP weights with
    `projection-load-error`, so full projection generation should use base
    Python CPU or a torch>=2.6 environment and must record that loader
    environment in metadata.
- Approved command shape:
  - `/root/miniconda3/bin/python3
    tools/analysis/build_ecppl_train_clip_projection_cache.py`
  - with the five shard manifests:
    `manifest_train_s0_n11545.json`,
    `manifest_train_s11545_n11545.json`,
    `manifest_train_s23090_n11545.json`,
    `manifest_train_s34635_n11545.json`,
    `manifest_train_s46180_n11543.json`.
- Claim boundary:
  - The projected cache is a provenance artifact, not benchmark evidence.
  - The visual EC-PPL claim remains blocked until the relation-evidence builder
    consumes the projected cache, emits a claim-eligible
    `train_relation_evidence_source.json`, and downstream protocol checks and
    PredCls experiments meet the approved evidence standard.

## Implementation Progress Audit 9

- Research Lead action:
  - Generated the full train-only projected CLIP cache authorized by the
    `Full Train CLIP Projection Cache Generation Decision`.
  - Generated the full train-only relation-evidence source from the projected
    cache.
  - Regenerated the full EC-PPL posterior candidate artifact and matched
    prior-only, text-only, visual-ablation, and candidate-negative posterior
    control artifacts from the relation-evidence source.
  - Regenerated candidate/posterior manifests, candidate coverage,
    split-leakage audit, protocol check, and artifact collection.
- Coding Agent follow-up fixes:
  - Fixed `tools/analysis/build_ecppl_train_relation_evidence_source.py` so it
    accepts projected-cache manifests whose split provenance is stored in
    `metadata.source_split=train`, while still rejecting unsafe top-level,
    metadata-level, record-level, or path-level split declarations.
  - Fixed `tools/analysis/check_ecppl_protocol.py` so valid current
    relation-evidence metadata suppresses misleading nested historical
    `visual_feature_status=missing` warnings, while invalid relation evidence
    still fails or warns.
  - Added/updated tests in
    `tests/analysis/test_ecppl_train_relation_evidence_source.py` and
    `tests/analysis/test_ecppl_protocol_checks.py`.
- Generated projected-cache artifact:
  - Path:
    `outputs/q_vprs/ecppl/projected_clip_patch_cache/manifest_train_projected.json`.
  - Projected `.pt` files: `57723`.
  - Directory size: about `23G`.
  - Metadata: `schema=ecppl_train_clip_projection_cache_v1`,
    `source_split=train`, `generation_scope=full_vg_train`,
    `diagnostic_only=false`, `claim_supporting_eligible=true`,
    `projection_policy=frozen_openai_clip_vit_base_patch16_visual_projection`,
    `projection_source=openai/clip-vit-base-patch16`,
    `projection_weight_sha256=3a3f6939db38da1f4f8803f1a402fa5f86a11fbcc6185553d66df896f0ebf4df`,
    `normalization_policy=l2_normalize_after_projection`, `cls_policy=keep`.
  - Loader metadata records base Python CPU:
    `/root/miniconda3/bin/python3`, `loader_kind=transformers_clip_model`.
  - Audited samples at first/middle/last records had shape `[197, 512]`,
    `source.split=train`, `output_cache_space=clip_projection_512`,
    `diagnostic_only=false`, `claim_supporting_eligible=true`, and L2 norms
    approximately `1.0`.
- Generated relation-evidence source:
  - Path: `outputs/q_vprs/ecppl/train_relation_evidence_source.json`.
  - Size: about `947M`.
  - Rows: `946926`.
  - Metadata: `schema=ecppl_train_relation_evidence_source_v1`,
    `source_split=train`, `generation_scope=full_vg_train`,
    `diagnostic_only=false`, `claim_supporting_eligible=true`,
    `visual_feature_status=train_relation_evidence_available`,
    `visual_feature_dim=512`, `text_embedding_dim=512`,
    `cache_files_checked=57723`,
    `candidate_identity_preserved=true`,
    `global_image_pooling_used=false`,
    `relation_conditioned_pooling_verified=true`.
  - Posterior audit:
    - `prior_posterior` range: `0.0019050642876638484` to
      `0.8685322363400851`, mean `0.12775440792131781`.
    - `visual_evidence_score` range: `0.36070096492767334` to
      `0.5358322113752365`, mean `0.4429443073632767`.
    - `positive_posterior` range: `0.1829234860155007` to
      `0.6723938776419007`, mean `0.28534935764229635`.
    - `negative_weight` range: `0.32760612235809927` to
      `0.8170765139844993`, mean `0.7146506423578097`.
    - `946926/946926` rows changed relative to prior-only posterior.
    - All audited rows have `source_split=train`,
      `evidence_source=frozen_clip_triplet_patch_pooling`, and
      `spatial_pooling_policy=gt_subject_object_union_patch_pooling`.
- Regenerated posterior/control artifacts:
  - `partial_posterior_candidates_train.json`: `946926` candidates.
  - `posterior_continuous_full.json`: `946926` candidates.
  - `posterior_prior_only.json`: `946926` candidates.
  - `posterior_text_only.json`: `946926` candidates.
  - `posterior_visual_ablation.json`: `946926` candidates.
  - `posterior_candidate_negative.json`: `946926` candidates.
  - All five posterior/control artifacts share candidate identity hash
    `25bf7f34d3a848ed99f9b1b5f20fc2c34cacd058811bf8adba744a00aee96cca`
    and source path `outputs/q_vprs/ecppl/train_relation_evidence_source.json`.
  - Per-band candidate counts remain:
    `head=673801`, `body=222989`, `tail=50136`.
- Research Lead checks:
  - `conda run -n hsg python3 -m py_compile
    tools/analysis/build_ecppl_train_relation_evidence_source.py
    tests/analysis/test_ecppl_train_relation_evidence_source.py`: passed.
  - `conda run -n hsg python3
    tests/analysis/test_ecppl_train_relation_evidence_source.py`: passed
    `19/19`.
  - `conda run -n hsg python3 -m py_compile
    tools/analysis/check_ecppl_protocol.py
    tests/analysis/test_ecppl_protocol_checks.py`: passed.
  - `conda run -n hsg python3
    tests/analysis/test_ecppl_protocol_checks.py`: passed `16/16`.
  - `conda run -n hsg python3
    tools/analysis/audit_ecppl_split_leakage.py ...`: passed with
    `ok=true` across candidate and all posterior-training manifests.
  - `conda run -n hsg python3
    tools/analysis/check_ecppl_protocol.py --dry-run ...`: passed with
    `ok=true`; warnings are only `plan is non-executing and cannot be claim
    evidence` and the equal-capacity non-required note. Artifact compatibility
    has `ok=true`, no failures, and no visual-missing warning.
  - `conda run -n hsg python3
    tools/analysis/collect_ecppl_artifact_manifest.py --root
    outputs/q_vprs/ecppl ...`: ran and reported `ok=false` only because
    `hidden_proxy_manifest.json` remains missing.
- No forbidden edits were observed in `data/VisualGenome`, `lib/evaluation`,
  VG labels, ground truth, evaluator semantics, metric definitions, checkpoint
  policy, seed policy, baseline filtering, or `research/workflow_state.json`.
- Claim boundary:
  - The artifact chain now has a train-only, relation-conditioned visual
    evidence source and matched posterior/control artifacts.
  - This is still not benchmark evidence and does not support the hypothesis by
    itself. It only unblocks a future Experiment Runner stage.
  - Full hypothesis support still requires approved PredCls training/evaluation
    runs against observed-only, prior-only, text-only, visual-ablation, and
    candidate-negative controls under the pre-registered protocol.
  - `hidden_proxy_manifest.json` remains missing; Research Lead must decide
    whether to authorize a diagnostic hidden-proxy construction slice or
    revise/defer the hidden-proxy diagnostic requirement before treating the
    pre-run artifact collection as complete.

## Diagnostic Hidden-Proxy Manifest Builder Gate

- Gate: implementation diagnostic hidden-proxy manifest extension.
- Status: approved.
- Approved by: research_lead.
- Reviewer precheck:
  - `research/review.md` section
    `Diagnostic Hidden-Proxy Manifest Extension Precheck`.
  - Recommendation:
    `accept-to-continue-hidden-proxy-manifest-extension`.
  - Blocking issues: none for this narrow pre-implementation interface.
- Approved files:
  - `tools/analysis/build_ecppl_hidden_proxy_manifest.py`.
  - `tests/analysis/test_ecppl_hidden_proxy_manifest.py`.
  - `tools/analysis/collect_ecppl_artifact_manifest.py`, only if required to
    keep artifact completeness/status wording aligned with the diagnostic
    hidden-proxy contract.
  - `tools/analysis/audit_ecppl_split_leakage.py`, only if required to
    validate the hidden-proxy manifest diagnostic split policy.
- Explicitly read-only / forbidden for this slice:
  - model files, dataloaders, losses, configs, training code, and evaluator
    code.
  - `data/VisualGenome/*` except read-only access to `rel.json`, `train.json`,
    and `val.json` for train/val diagnostic proxy construction.
  - `data/VisualGenome/test.json`, `rel["test"]`, test hidden positives, final
    test predictions, and any test-derived proxy labels.
  - VG labels, ground truth, evaluator semantics, metric definitions,
    checkpoint policy, seed policy, baseline filtering, and
    `research/workflow_state.json`.
- Approval conditions:
  - The builder must emit
    `outputs/q_vprs/ecppl/hidden_proxy_manifest.json` with
    `schema=ecppl_hidden_proxy_manifest_v1`,
    `manifest_kind=hidden_proxy`,
    `artifact_role=hidden_proxy_diagnostic`,
    `diagnostic_only=true`, and
    `claim_supporting_eligible=false`.
  - The only approved construction rule is
    `multi_predicate_object_pair_hide_one_observed_predicate`.
  - Requested splits are limited to `train` and `val`; every row must carry a
    row-level `source_split` matching the requested split.
  - Train rows are training diagnostics only, val rows are model-selection
    diagnostics only, and test rows are forbidden before final lock.
  - The manifest must report per-split counts, per-band counts, predicate IDs,
    object-pair counts, source artifact checksums, leakage policy, allowed
    usage, and a claim boundary stating that proxy diagnostics do not support
    official benchmark or main-hypothesis claims by themselves.
  - If val-only body+tail proxy rows are fewer than `500` or cover fewer than
    `10` body/tail predicates, the manifest must record that val-only
    long-tail hidden-proxy diagnostics are insufficient for long-tail
    interpretation, even if train+val rows are plentiful.
  - Synthetic placeholders, single-predicate relaxed proxies, or any proxy rows
    appended to official VG ground truth/evaluator inputs are forbidden.
  - This approval does not authorize training, validation calibration, final
    evaluation, result claims, model-code expansion, evaluator/data/metric
    changes, or benchmark/reproduction claims.
- Rationale:
  - Reviewer precheck found no blocking issues for the hidden-proxy manifest
    interface.
  - The extension closes the only remaining pre-run artifact-collection gap
    while preserving the diagnostic-only boundary required by the approved
    experiment spec.
- Next owner:
  - coding_agent for the approved offline hidden-proxy manifest builder slice.
  - research_lead for post-implementation audit before any Experiment Runner
    claim-supporting run.

## Implementation Progress Audit 10

- Coding Agent: persistent coding_agent
  `019f430e-4293-7f31-9b96-702d6412e67a`.
- Scope completed:
  - Added `tools/analysis/build_ecppl_hidden_proxy_manifest.py`.
  - Added `tests/analysis/test_ecppl_hidden_proxy_manifest.py`.
  - Generated
    `outputs/q_vprs/ecppl/hidden_proxy_manifest.json` using the approved
    train/val diagnostic hide-one-observed-predicate construction rule.
  - Regenerated `outputs/q_vprs/ecppl/split_leakage_audit.json` so the audit
    now covers candidate, posterior-training, and hidden-proxy manifests.
  - Regenerated `outputs/q_vprs/ecppl/artifact_collection.json`, which now
    reports all required pre-run artifacts present.
- Generated hidden-proxy artifact:
  - Path: `outputs/q_vprs/ecppl/hidden_proxy_manifest.json`.
  - Rows: `37140`.
  - Metadata: `schema=ecppl_hidden_proxy_manifest_v1`,
    `manifest_kind=hidden_proxy`,
    `artifact_role=hidden_proxy_diagnostic`,
    `source_splits=["train", "val"]`,
    `diagnostic_only=true`,
    `claim_supporting_eligible=false`.
  - Split counts: `train=35218`, `val=1922`.
  - Band counts: `head=28486`, `body=7505`, `tail=1149`.
  - Val body+tail diagnostic quality: `414` rows and `33` unique body/tail
    predicates. This is recorded as insufficient for long-tail hidden-proxy
    interpretation because the row count is below the pre-registered `500`
    row gate, even though predicate coverage exceeds the `10` predicate gate.
- Research Lead checks:
  - Inspected the hidden-proxy builder, hidden-proxy tests, generated manifest
    metadata, sample rows, and artifact collection output.
  - Confirmed the builder validates requested splits before relation access
    and only indexes `rel["train"]` / `rel["val"]`; `test` requests are
    rejected.
  - `conda run -n hsg python3 -m py_compile
    tools/analysis/build_ecppl_hidden_proxy_manifest.py
    tests/analysis/test_ecppl_hidden_proxy_manifest.py`: passed.
  - `conda run -n hsg python3
    tests/analysis/test_ecppl_hidden_proxy_manifest.py`: passed `9/9`.
  - `conda run -n hsg python3
    tools/analysis/build_ecppl_hidden_proxy_manifest.py --dry-run --output
    /tmp/ecppl_hidden_proxy_manifest_dry_run_research_lead.json`: passed and
    emitted a diagnostic-only, claim-ineligible synthetic fixture.
  - `conda run -n hsg python3
    tools/analysis/build_ecppl_hidden_proxy_manifest.py --splits train val
    --output outputs/q_vprs/ecppl/hidden_proxy_manifest.json`: passed.
  - `conda run -n hsg python3
    tools/analysis/audit_ecppl_split_leakage.py
    outputs/q_vprs/ecppl/candidate_manifest.json
    outputs/q_vprs/ecppl/posterior_training_manifest.json
    outputs/q_vprs/ecppl/posterior_training_manifest_prior_only.json
    outputs/q_vprs/ecppl/posterior_training_manifest_text_only.json
    outputs/q_vprs/ecppl/posterior_training_manifest_visual_ablation.json
    outputs/q_vprs/ecppl/posterior_training_manifest_candidate_negative.json
    outputs/q_vprs/ecppl/hidden_proxy_manifest.json
    --output outputs/q_vprs/ecppl/split_leakage_audit.json`: passed with
    `ok=true`.
  - `conda run -n hsg python3
    tools/analysis/collect_ecppl_artifact_manifest.py --root
    outputs/q_vprs/ecppl --output
    outputs/q_vprs/ecppl/artifact_collection.json`: passed with `ok=true`.
- No training, validation calibration, final evaluation, model-code expansion,
  evaluator/data/metric changes, or result claims were made in this slice.
- Claim boundary:
  - The pre-run EC-PPL artifact collection is now complete as an
    implementation/pre-experiment artifact set.
  - Hidden-proxy diagnostics remain diagnostic-only and claim-ineligible.
  - Val-only hidden-proxy long-tail interpretation is explicitly limited by
    the `414 < 500` body+tail row count.
  - Full hypothesis support still requires approved PredCls training and
    evaluation against observed-only, prior-only, text-only, visual-ablation,
    and candidate-negative controls under the pre-registered protocol.
- Next required decision:
  - Decide whether to enter the Experiment Runner stage and, if so, prepare
    an A100/2080Ti-safe run plan with checkpoint, seed, and device policy
    recorded before launching any training or evaluation.

## Implementation Progress Audit 11

- Coding Agent: persistent coding_agent
  `019f430e-4293-7f31-9b96-702d6412e67a`.
- Scope completed:
  - Replaced the placeholder checkpoint SHA in
    `configs/VisualGenome/EGTR_PredCls_ObservedOnly.py` with the real EGTR
    archive SHA256 inherited by all EC-PPL PredCls configs:
    `39e9f9ee9ff755ad4233f68a30333f8da756db3f2d95a236e3e1b5e142d5d2fe`.
  - Strengthened `tools/analysis/check_ecppl_protocol.py` so run plans and
    configs reject missing checkpoint SHA values, non-64-character hex values,
    and repeated-character placeholder hashes such as all-zero or all-`a`
    strings.
  - Extended `tests/analysis/test_ecppl_protocol_checks.py` for placeholder
    run-plan SHA rejection and missing config SHA rejection.
  - Regenerated `outputs/q_vprs/ecppl/run_plan.json` with the real EGTR
    archive path and SHA.
  - Regenerated `outputs/q_vprs/ecppl/protocol_check.json`.
- Checkpoint provenance:
  - Archive path used by configs and run plan:
    `outputs/pretrained/egtr/egtr_vg.tar.gz`.
  - Archive SHA256:
    `39e9f9ee9ff755ad4233f68a30333f8da756db3f2d95a236e3e1b5e142d5d2fe`.
  - Extracted checkpoint path recorded in reproduction manifest:
    `outputs/pretrained/egtr/egtr__pretrained_detr__SenseTime__deformable-detr__batch__32__epochs__150_50__lr__1e-05_0.0001__visual_genome__finetune__version_0/batch__64__epochs__50_25__lr__2e-07_2e-06_0.0002__visual_genome__finetune/version_0/checkpoints/epoch=03-validation_loss=1.71.ckpt`.
  - Extracted checkpoint SHA256:
    `8926640facecd2784160c221c048dd4209df7d623ceb3c9eda289a11cb1f84d5`.
- Research Lead checks:
  - Inspected the config checkpoint fields, protocol checker hash validation,
    tests, regenerated run plan, and regenerated protocol check.
  - `conda run -n hsg python3 -m py_compile
    tools/analysis/check_ecppl_protocol.py
    tests/analysis/test_ecppl_protocol_checks.py
    configs/VisualGenome/EGTR_PredCls_ObservedOnly.py`: passed.
  - `conda run -n hsg python3
    tests/analysis/test_ecppl_protocol_checks.py`: passed `18/18`.
  - `conda run -n hsg python3
    tools/analysis/prepare_ecppl_run_plan.py --checkpoint-path
    outputs/pretrained/egtr/egtr_vg.tar.gz --checkpoint-sha256
    39e9f9ee9ff755ad4233f68a30333f8da756db3f2d95a236e3e1b5e142d5d2fe
    --output outputs/q_vprs/ecppl/run_plan.json`: passed.
  - `conda run -n hsg python3
    tools/analysis/check_ecppl_protocol.py --run-plan
    outputs/q_vprs/ecppl/run_plan.json --output
    outputs/q_vprs/ecppl/protocol_check.json`: passed with `ok=true`.
- Remaining warnings:
  - `plan is non-executing and cannot be claim evidence`.
  - `equal-capacity control recorded as not required because EC-PPL adds no
    trainable capacity`.
- Claim boundary:
  - The EGTR checkpoint remains a VG SGDet checkpoint candidate for shared
    initialization only.
  - This does not establish official EGTR PredCls reproduction.
  - No training, validation calibration, final evaluation, metric result, or
    benchmark claim was produced in this slice.
- Next required decision:
  - Experiment Runner may now perform a preflight-only run readiness record.
    Claim-supporting training/evaluation still requires an explicit device and
    resource decision before launch.

## Experiment Runner Preflight Audit

- Experiment Runner Agent: Dalton
  `019f4379-e592-74d0-aa44-9bb458724688`.
- Scope completed:
  - Updated `research/results.md` with a preflight-only readiness record.
  - Updated `research/agent_roster.md` with Experiment Runner handoff notes.
  - Did not run training, validation, testing, smoke evaluation, inference, or
    any GPU workload.
- Results status:
  - Run ID: `EC-PPL-PredCls-VG-001-preflight-2026-07-08`.
  - Status: `preflight_ready_no_training_run`.
  - `research/results.md` explicitly states that no metrics exist and no
    conclusion can be drawn.
- Recorded readiness evidence:
  - Required command environment: `conda run -n hsg python3`.
  - Run plan:
    `outputs/q_vprs/ecppl/run_plan.json`.
  - Artifact collection:
    `outputs/q_vprs/ecppl/artifact_collection.json`, `ok=true`.
  - Protocol check:
    `outputs/q_vprs/ecppl/protocol_check.json`, `ok=true`.
  - Split leakage audit:
    `outputs/q_vprs/ecppl/split_leakage_audit.json`, `ok=true`.
  - Checkpoint archive:
    `outputs/pretrained/egtr/egtr_vg.tar.gz`.
  - Checkpoint archive SHA256:
    `39e9f9ee9ff755ad4233f68a30333f8da756db3f2d95a236e3e1b5e142d5d2fe`.
  - Extracted checkpoint SHA256:
    `8926640facecd2784160c221c048dd4209df7d623ceb3c9eda289a11cb1f84d5`.
  - Full future condition matrix: observed-only, EC-PPL, prior-only,
    text-only, visual-ablation, candidate-negative, and equal-capacity
    observed-only over seeds `13`, `42`, and `2026`.
- Research Lead spot checks:
  - Read `research/results.md` and confirmed it uses a non-result preflight
    status and does not report benchmark metrics.
  - Confirmed `outputs/q_vprs/ecppl/artifact_collection.json` has `ok=true`
    and no missing artifacts.
  - Confirmed `outputs/q_vprs/ecppl/split_leakage_audit.json` has `ok=true`
    across candidate, posterior-training, and hidden-proxy manifests.
  - Confirmed `outputs/q_vprs/ecppl/protocol_check.json` has `ok=true`; the
    only warnings are the non-executing-plan boundary and equal-capacity note.
- Current resource snapshot, read-only:
  - UTC time: `2026-07-08 20:45:01 UTC Wednesday`.
  - A100 physical `nvidia-smi` index `3`: `49%` utilization,
    `11001/40960 MiB` used.
  - A100 physical `nvidia-smi` index `4`: `0%` utilization,
    `423/40960 MiB` used.
  - No job was launched from this snapshot.
- Claim boundary:
  - This preflight record is not evidence for the EC-PPL hypothesis.
  - Result Analyst remains blocked until approved full PredCls training and
    evaluation produce checkpoint-backed metrics under the pre-registered
    protocol.
  - Full training/evaluation requires explicit user approval of the selected
    device/resource policy before launch, including A100 co-existence checks
    and selected CUDA device IDs.

## Current Decision

- Gate: experiment execution.
- Status: waiting for user resource approval.
- Approved to run now: none.
- Approved without additional user confirmation:
  - read-only preflight checks;
  - documentation updates that preserve the no-result claim boundary.
- Not approved without user confirmation:
  - full training;
  - validation/testing;
  - smoke runs that use GPU;
  - A100 jobs;
  - any result claim.
- Next owner:
  - user to choose whether to launch full EC-PPL PredCls runs and on which
    device policy;
  - experiment_runner for execution only after user approval.

## Run Command Template Correction

- Research Lead correction:
  - Updated `research/results.md` future command template to distinguish
    approved GPU identity from visible in-process Lightning GPU ids.
- Rationale:
  - `research/runtime_environment.md` records that PyTorch CUDA indices differ
    from `nvidia-smi` indices.
  - The local training harness normalizes a single `--gpus <id>` list to
    `devices=1`, which selects the first visible GPU.
  - Superseding correction after Option C failure: in this container,
    `CUDA_VISIBLE_DEVICES` must use the PyTorch/CUDA ordinal from
    `research/runtime_environment.md`, not the physical `nvidia-smi` id. The
    intended physical A100 `nvidia-smi` id `4` maps to PyTorch/CUDA ordinal
    `1`, so the correct single-card mask is `CUDA_VISIBLE_DEVICES=1` with
    process-local `--gpus 0`.
  - Multi-GPU DDP runs should set `CUDA_VISIBLE_DEVICES` to the approved
    PyTorch/CUDA ordinals, pass local visible ids such as `--gpus 0 1`, and add
    `--dist` only after device/resource approval.
- Claim boundary:
  - This is a command-template correction only. No training, validation,
    testing, GPU job, metric, or result claim was produced.

## Experiment Execution Approval Packet

- Research Lead status: ready to request user approval for execution strategy.
- Current date/time snapshot:
  - `2026-07-08 20:51:33 UTC Wednesday`.
  - This is a weekday weeknight window under `research/runtime_environment.md`;
    A100 use may be allowed only after the co-existence check passes and the
    user approves the selected policy.
- Read-only GPU snapshot:
  - `nvidia-smi` `0`: RTX 2080 Ti, `0%`, `157/11264 MiB`.
  - `nvidia-smi` `1`: RTX 2080 Ti, `0%`, `157/11264 MiB`.
  - `nvidia-smi` `2`: RTX 2080 Ti, `0%`, `157/11264 MiB`.
  - `nvidia-smi` `3`: A100, `42%`, `11001/40960 MiB`.
  - `nvidia-smi` `4`: A100, `0%`, `423/40960 MiB`.
  - `nvidia-smi` `5`: RTX 2080 Ti, `0%`, `157/11264 MiB`.
  - `nvidia-smi` `6`: RTX 2080 Ti, `0%`, `157/11264 MiB`.
  - No GPU job was launched from this snapshot.
- Current readiness:
  - `outputs/q_vprs/ecppl/artifact_collection.json`: `ok=true`.
  - `outputs/q_vprs/ecppl/protocol_check.json`: `ok=true`.
  - `outputs/q_vprs/ecppl/split_leakage_audit.json`: `ok=true`.
  - `outputs/q_vprs/ecppl/run_plan.json`: seven conditions and seeds
    `[13, 42, 2026]`, but `claim_supporting_execution=false` because it is a
    non-executing readiness plan.
- Approval options:
  - Option A: no execution. Keep the project at preflight-ready status.
  - Option B: pipeline smoke only. Run one tiny single-GPU command to verify
    dataset loading, checkpoint initialization, partial-posterior target
    injection, logging, and failure capture. This must be labeled
    `pipeline_smoke_only` and cannot support or reject the hypothesis.
  - Option C: staged implementation audit. Run full-data or near-full-data
    training for a small subset of conditions, recommended first pair:
    `observed_only` and `ecppl` with seed `13`. This can validate that the
    main comparison can train and write metrics, but it remains
    `implementation_audit` until all pre-registered seeds/controls are run.
  - Option D: full claim-supporting matrix. Run all seven conditions over
    seeds `13`, `42`, and `2026` with 30 epochs and the locked validation
    selection rule. This is the first option that can later support or reject
    the hypothesis, but only after all metrics, failures, and controls are
    recorded in `research/results.md`.
- Recommended next approval:
  - Option C on a single approved A100 if `nvidia-smi` id `4` remains idle and
    passes the co-existence check immediately before launch.
  - Use `CUDA_VISIBLE_DEVICES=4` and pass `--gpus 0` inside the process for a
    single-card A100 run.
  - Do not use A100 `nvidia-smi` id `3` while another workload is active unless
    the user explicitly approves co-existence and the free-VRAM threshold still
    passes.
- Claim boundary:
  - Options B and C are not claim-supporting evidence.
  - Option D is claim-supporting only if every run follows the approved
    protocol and all failures/deviations are recorded.
  - No execution option is approved until the user selects it.

## Pre-Result Analysis Gate

- Research Lead action:
  - Updated `research/analysis.md` to prevent TBD placeholders from being
    mistaken for result interpretation.
- Current analysis judgment:
  - `does not test hypothesis`.
- Reason:
  - `research/results.md` contains only a preflight readiness record.
  - No training, validation, testing, smoke evaluation, inference, GPU
    workload, or metric-bearing execution has been approved or launched.
  - No PredCls R/mR, head/body/tail, hidden-proxy ranking, calibration, or
    failure-table metrics exist.
- Boundary:
  - This is not a negative result and not evidence against EC-PPL.
  - It is only a guardrail stating that Result Analyst must wait for
    user-approved Experiment Runner metrics before judging support, weakness,
    failure, or rejection.

## Option C Execution Failure Audit

- Execution attempted:
  - Condition: `observed_only`.
  - Seed: `13`.
  - Command used: `CUDA_VISIBLE_DEVICES=4 ... --gpus 0`.
  - Status: `implementation_audit_failed_observed_only_oom`.
  - EC-PPL condition: not launched because the approved stop condition fired.
- Failure evidence:
  - Output directory:
    `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_audit_20260709`.
  - `run.log` reports process-local `GPU 0: NVIDIA GeForce RTX 2080 Ti`.
  - Traceback reports `torch.OutOfMemoryError` with process-local GPU capacity
    `10.75 GiB`.
  - Physical A100 `nvidia-smi` id `4` remained idle in the recorded checks,
    confirming the run did not execute on the intended A100.
- Root cause:
  - Research Lead used the physical `nvidia-smi` id in `CUDA_VISIBLE_DEVICES`.
  - In this container, `CUDA_VISIBLE_DEVICES` follows the PyTorch/CUDA ordinal
    mapping documented in `research/runtime_environment.md`.
  - Read-only torch probes after failure showed:
    - `CUDA_VISIBLE_DEVICES=0`: A100, `39.38 GiB`.
    - `CUDA_VISIBLE_DEVICES=1`: A100, `39.38 GiB`.
    - `CUDA_VISIBLE_DEVICES=2..6`: RTX 2080 Ti, `10.75 GiB`.
  - Therefore physical A100 `nvidia-smi` id `4` should be selected with
    `CUDA_VISIBLE_DEVICES=1 --gpus 0`.
- Current decision:
  - Do not auto-retry without user confirmation because the launch command
    must change from the previously recorded command.
  - The failure is an execution/device-mapping failure, not evidence for or
    against EC-PPL.
  - Result Analyst remains blocked from substantive interpretation.

## Experiment Execution Approval: Option C DDP Retry

- User approval:
  - User requested to inspect the blocking reason and use multi-card DDP for
    faster training: `查看阻塞原因、我希望你利用多卡ddp快速训练`.
- Blocking reason confirmed:
  - The previous staged audit failed because `CUDA_VISIBLE_DEVICES=4` exposed a
    process-local RTX 2080 Ti-sized GPU (`10.75 GiB`) rather than the intended
    physical A100.
  - EC-PPL was not launched, so the failure remains an execution/device-mapping
    failure only.
- Correct device mapping for retry:
  - Physical A100 `nvidia-smi` ids `3` and `4` correspond to PyTorch/CUDA
    ordinals `0` and `1` in this runtime.
  - Multi-card retry must use `CUDA_VISIBLE_DEVICES=0,1` and in-process
    `--gpus 0 1 --dist`.
- Pre-launch co-existence check:
  - UTC time: `2026-07-09 01:09:45 UTC Thursday`.
  - A100 `nvidia-smi` id `3`: `82-100%`, `11613/40960 MiB`.
  - A100 `nvidia-smi` id `4`: `0%`, `423/40960 MiB`.
  - PyTorch probe with `CUDA_VISIBLE_DEVICES=0,1` exposed two
    `NVIDIA A100-PCIE-40GB` devices with `39.38 GiB` each.
  - Decision: proceed with DDP staged implementation audit because the user
    explicitly requested multi-card DDP, current time is outside the
    weekday 09:00-18:00 high-sensitivity window, and both A100s satisfy the
    free-VRAM co-existence threshold. Re-check A100 occupancy within two
    minutes after launch.
- Approved execution scope:
  - Staged implementation audit only.
  - Conditions: `observed_only` first, then `ecppl` only if observed-only
    completes successfully.
  - Seed: `13`.
  - Epochs: `30`.
  - DDP command shape:

```bash
CUDA_VISIBLE_DEVICES=0,1 conda run -n hsg python3 train.py \
  --method EGTR \
  --dataname VisualGenome \
  --config_file <condition-config> \
  --eval_mode predcls \
  --seed 13 \
  --epoch 30 \
  --gpus 0 1 \
  --dist \
  --output_dir outputs \
  --ex_name <condition-experiment-name>
```

- Claim boundary:
  - This retry remains `implementation_audit`.
  - It may validate whether the approved staged comparison can train and emit
    metrics under corrected A100/DDP execution.
  - It cannot support, weakly support, or reject the hypothesis until the full
    pre-registered matrix, controls, and seed set are run and analyzed.

## Experiment Execution Approval: Option C Lightning-Managed DDP Retry

- Trigger:
  - The first DDP retry used the corrected dual-A100 mask but failed before
    training because `--dist` caused `DistributedSampler` construction before
    any default process group existed.
- Diagnosis:
  - In this repository, `--dist` is a legacy dataloader sampler switch.
  - Lightning-managed DDP is selected by passing more than one GPU through
    `--gpus 0 1`; `src/exp.py` resolves this to
    `ddp_find_unused_parameters_true`.
  - Therefore the next DDP retry should not pass `--dist`. It should allow
    Lightning to initialize the process group at `trainer.fit()` and handle
    distributed sampler replacement.
- Approved execution scope:
  - Same scope as Option C DDP retry: `implementation_audit` only.
  - Conditions: `observed_only` first, then `ecppl` only if observed-only
    completes successfully.
  - Seed: `13`.
  - Epochs: `30`.
  - Device mask: `CUDA_VISIBLE_DEVICES=0,1`, exposing two A100 GPUs as
    process-local devices `0` and `1`.
  - Command shape:

```bash
CUDA_VISIBLE_DEVICES=0,1 conda run -n hsg python3 train.py \
  --method EGTR \
  --dataname VisualGenome \
  --config_file <condition-config> \
  --eval_mode predcls \
  --seed 13 \
  --epoch 30 \
  --gpus 0 1 \
  --output_dir outputs \
  --ex_name <condition-experiment-name>
```

- Boundary:
  - Do not treat omission of `--dist` as single-GPU execution. With
    `--gpus 0 1`, Lightning should use DDP strategy internally.
  - Record Lightning startup evidence (`strategy`, `LOCAL_RANK`, or equivalent
    log lines) in `research/results.md`.
  - Stop before EC-PPL if observed-only fails.
  - No method-code, data-label, GT, evaluator, or baseline-definition changes
    are approved by this decision.

## Experiment Execution Decision: Interrupted Observed-Only DDP Audit

- Trigger:
  - The Lightning-managed DDP observed-only audit no longer has live training
    processes, and A100 physical ids `3` and `4` are idle again.
- Observed evidence:
  - Output directory:
    `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_audit_20260709`.
  - Metrics reached epoch `2` / step `21644`.
  - Last recorded validation row is epoch `1`, step `14429`, with
    `predcls_R@100=0.3889802396297455` and
    `predcls_mR@100=0.26157137751579285`.
  - Recoverable checkpoints `last.ckpt`, `best.ckpt`, and
    `best-epoch=00-val_loss=1.728.ckpt` all record epoch `0` and global step
    `7215`.
  - No EC-PPL output directory was created under this staged approval.
- Decision:
  - Mark this run as `implementation_audit_incomplete_interrupted`, not as a
    completed observed-only baseline.
  - Do not launch EC-PPL from this run because the precondition "observed-only
    completes successfully" is not satisfied.
  - A recovery attempt may resume from
    `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_audit_20260709/checkpoints/last.ckpt`
    using the same observed-only config, seed `13`, epoch budget `30`,
    `CUDA_VISIBLE_DEVICES=0,1`, `--gpus 0 1`, and no `--dist`.
  - The recovery launch must use durable supervision with a PID file, log file,
    and explicit exit-code file so a future Codex session interruption does
    not erase the run outcome.
- Claim boundary:
  - Intermediate epoch `1` validation metrics are implementation-audit
    diagnostics only.
  - They do not support, weaken, or reject EC-PPL.
  - The result analyst remains blocked until completed condition metrics are
    recorded in `research/results.md`.

## Research Lead Decision: EC-PPL Methodology Consistency Block

- Trigger:
  - User raised a review-style audit identifying hard methodology and
    implementation-consistency problems in the current EC-PPL path.
  - Research Lead verified the relevant code and artifact paths.
- Verified blocking evidence:
  - `outputs/q_vprs/ecppl/train_relation_evidence_source.json` includes
    instance-level `image_id` and `relation_index`.
  - `tools/analysis/export_ecppl_train_posterior_candidates.py` drops
    `image_id` and `relation_index` when writing training candidate rows.
  - `data/dataloaders/partial_posterior.py` builds its lookup key only from
    `(subject_label, object_label, observed_predicate)`, so same-label
    relation instances can receive mixed posterior targets.
  - `tools/analysis/build_ecppl_train_posterior_source.py` constructs the
    initial score using a fixed object-pair/global prior formula rather than
    embedding retrieval or a learned posterior.
  - `tools/analysis/build_ecppl_train_relation_evidence_source.py` fuses visual
    evidence with a fixed average, not a learned or val-calibrated reliability
    posterior.
  - The current text-only control inherits `text_posterior` from global prior
    rather than a semantic embedding score.
- Decision:
  - Override prior artifact/protocol readiness for EC-PPL execution. The
    existing `protocol_check.json` remains a provenance/split/config check, but
    it is insufficient for methodology readiness because it does not audit
    instance identity preservation, semantic retrieval, text-only semantics, or
    posterior calibration.
  - Mark current EC-PPL posterior/control artifacts as
    `methodology_blocked_stale_pre_audit` for claim-supporting or staged EC-PPL
    execution.
  - Do not launch EC-PPL, prior-only, text-only, visual-ablation, or
    candidate-negative training from the current partial-posterior artifacts.
  - The observed-only recovery audit may continue because it does not consume
    partial-posterior artifacts and remains useful as a project-internal
    implementation-audit baseline.
- Required correction before a new EC-PPL implementation/experiment gate:
  - Preserve `image_id + relation_index` end-to-end in exported candidate rows,
    manifests, dataloader injection, and tests.
  - Either revise terminology from `learned calibrated posterior` to
    deterministic evidence score, or add an approved learned/calibrated
    reliability stage with val-only calibration and ECE/Brier reporting.
  - If embedding retrieval is claimed, replace or supplement the co-occurrence
    candidate source with frozen semantic/prototype retrieval and include a
    real semantic text-only control.
  - Reframe PE-Net comparison around unobserved-predicate supervision unless
    the revised method truly changes predicate representation.
- Gate status:
  - `ecppl_execution_gate=blocked_pending_methodology_revision`.
  - `observed_only_recovery_gate=allowed_to_continue_as_implementation_audit`.
  - `result_analyst=blocked_pending_completed_metrics_and_revised_ecppl_artifacts`.

## Reviewer Precheck Decision: Methodology Revision Contract

- Reviewer precheck:
  - Agent: `reviewer_agent` (`019f4308-9c7b-78b1-b262-a9ffd6206c3f`).
  - Recommendation: `revise-methodology-contract-before-coding`.
  - Output: `research/review.md`, section `Methodology Revision Gate
    Precheck`.
- Blocking issues confirmed:
  - P0 identity preservation was directionally correct but not enforceable
    enough because manifest/protocol rejection of identity-losing artifacts was
    optional.
  - P1 still allowed a mere renaming of co-occurrence candidate generation,
    which would not restore the user's original embedding/semantic-evidence
    aligned method goal.
  - Text-only semantic control lacked a concrete embedding artifact, prompt
    policy, scoring formula, provenance fields, and rejection condition for
    global-frequency reuse.
  - Calibration/reliability-posterior language remained unsupported unless the
    method either removes probability terminology or adds a split-safe
    calibration/reliability stage.
- Research Lead action:
  - Revised `research/implementation_spec.md` so identity-losing
    candidate/posterior/manifest/protocol artifacts must fail.
  - Required claim-supporting candidate generation to include frozen semantic
    retrieval over full triplet prompts, initially using the same frozen CLIP
    triplet text embedding/provenance family as the relation-evidence builder.
  - Required text-only control to use semantic retrieval scores on the exact
    same instance-level candidate identity set.
  - Replaced unsupported `learned/calibrated posterior` wording for the
    current fixed-fusion path with deterministic semantic-visual evidence
    target, unless a separate calibration/reliability gate is approved.
- Gate status:
  - `p0_instance_identity_coding_gate=not_approved_pending_second_precheck`.
  - `p1_semantic_candidate_text_control_gate=revised_contract_pending_review`.
  - `calibrated_posterior_gate=not_approved`.
  - `ecppl_execution_gate=blocked`.

## Research Lead Gate: P0/P1 Methodology Fix Implementation

- Reviewer second precheck:
  - Agent: `reviewer_agent` (`019f4308-9c7b-78b1-b262-a9ffd6206c3f`).
  - Recommendation: `accept-to-continue-p0-p1-methodology-fix`.
  - Output: `research/review.md`, section
    `Second Methodology Revision Contract Precheck`.
- Decision:
  - Approve a narrow Coding Agent implementation gate for P0 instance identity
    preservation and P1 semantic candidate/text-control enforcement only.
  - This approval does not authorize EC-PPL/control training, evaluation,
    result interpretation, calibration/reliability heads, model/loss expansion
    beyond the named files, new benchmark claims, data/evaluator/metric
    changes, or reuse of stale pre-audit EC-PPL artifacts.
- Approved coding scope:
  - P0 instance identity:
    - `tools/analysis/export_ecppl_train_posterior_candidates.py`
    - `tests/analysis/test_ecppl_train_posterior_export.py`
    - `data/dataloaders/partial_posterior.py`
    - `tests/dataloaders/test_partial_posterior_augmentor.py`
    - `tools/analysis/build_ecppl_candidate_manifest.py`
    - `tools/analysis/build_ecppl_posterior_manifest.py`
    - `tools/analysis/check_ecppl_protocol.py`
    - `tests/analysis/test_ecppl_protocol_checks.py`
  - P1 semantic/text-control contract:
    - `tools/analysis/build_ecppl_train_posterior_source.py`
    - `tests/analysis/test_ecppl_train_posterior_source.py`
    - `tools/analysis/build_ecppl_train_relation_evidence_source.py`
    - `tests/analysis/test_ecppl_train_relation_evidence_source.py`
    - `tools/analysis/export_ecppl_train_posterior_candidates.py`
    - `tests/analysis/test_ecppl_train_posterior_export.py`
    - manifest/protocol checks needed to enforce the semantic-control contract
- Required implementation outcomes:
  - Claim-supporting candidate/posterior artifacts preserve `image_id`,
    `relation_index`, and an identity hash over
    `image_id + relation_index + observed_predicate + candidate_predicate`.
  - Identity-losing claim-supporting artifacts fail protocol checks.
  - Candidate generation includes frozen triplet-prompt semantic retrieval with
    recorded CLIP text embedding provenance, scoring formula, and frozen
    candidate budget.
  - Text-only control uses `semantic_retrieval_score` over the exact same
    instance-level candidate set and cannot reuse global frequency,
    object-pair prior, visual score, or fused score as text-only evidence.
  - Current fixed-fusion path is described only as a deterministic
    semantic-visual evidence target. `learned posterior`, `calibrated
    posterior`, and `P(q is reliable)` language remains disallowed until a
    separate calibration/reliability gate is approved.
- Gate status:
  - `p0_p1_methodology_fix_coding_gate=approved`.
  - `ecppl_execution_gate=blocked_until_revised_artifacts_regenerated_and_rechecked`.
  - `calibrated_posterior_gate=not_approved`.

## Experiment Execution Approval: Option C

- User approval:
  - User replied `批准` after Research Lead requested approval for Option C
    using A100 `nvidia-smi` id `4`.
- Approved execution scope:
  - Staged implementation audit only.
  - Conditions: `observed_only` and `ecppl`.
  - Seed: `13`.
  - Device policy: single A100 using physical `nvidia-smi` id `4`, masked via
    `CUDA_VISIBLE_DEVICES=4` and visible in-process as `--gpus 0`.
- Not approved in this decision:
  - Full seven-condition, three-seed claim-supporting matrix.
  - Using A100 `nvidia-smi` id `3`.
  - Validation/test reruns outside the normal training/evaluation flow.
  - Any metric/result claim beyond `implementation_audit`.
- Pre-launch co-existence check:
  - UTC time: `2026-07-09 00:48:19 UTC Thursday`.
  - A100 `nvidia-smi` id `3`: `87%`, `11633/40960 MiB`.
  - A100 `nvidia-smi` id `4`: `0%`, `423/40960 MiB`.
  - Decision: use only id `4`.
- Readiness immediately before approval:
  - `outputs/q_vprs/ecppl/artifact_collection.json`: `ok=true`.
  - `outputs/q_vprs/ecppl/protocol_check.json`: `ok=true`.
  - `outputs/q_vprs/ecppl/split_leakage_audit.json`: `ok=true`.
- Claim boundary:
  - This execution is `implementation_audit`.
  - Results from this staged audit may validate execution plumbing and reveal
    failures, but cannot support, weakly support, or reject the hypothesis
    until the approved full matrix and controls are run and analyzed.

## Research Lead Methodology Alignment Decision: Two Core Ideas

- User clarification:
  - Core idea 1: recover missing Visual Genome relation labels in a
    partial/multi-label direction, instead of treating every unannotated
    predicate as a reliable negative.
  - Core idea 2: use visual relation evidence with candidate-conditioned
    propose-then-verify logic, adapted to closed-set VG SGG and missing-label
    recovery.
- Alignment audit:
  - The current infrastructure is directionally aligned with core idea 1 only
    at the supervision interface: it can inject instance-level soft targets and
    negative weights for unobserved candidate predicates.
  - The method claim must not be centered on embedding margin learning.
    Semantic triplet retrieval is only a high-recall candidate proposer and a
    text-only control; it is not the main contribution.
  - The current fixed semantic-visual score is not yet enough for core idea 2.
    It is a deterministic evidence target, not a learned or causally verified
    visual relation verifier.
  - External open-vocabulary verifier papers should not be used as reproduction
    targets or as substitutes for this method's own evidence.
- Revised method direction:
  - Main claim: evidence-guided partial-label recovery for SGG.
  - Candidate stage: propose plausible latent predicates for each observed
    relation instance with identity-preserving, high-recall retrieval.
  - Verification stage: estimate whether each candidate predicate has
    relation-conditioned visual evidence in the subject/object/union context.
  - Supervision stage: use the verified candidate as soft multi-label
    supervision and reduce false-negative pressure only when evidence is
    present.
  - Unverified, conflicting, or evidence-absent candidates remain negatives or
    receive low soft-positive support.
- Design constraint:
  - Avoid a rule-engineering method. Evidence types may be used for analysis
    and explanation, but the claim-supporting method should prefer learned or
    frozen-VLM relation-conditioned evidence queries, PU/partial-label risk,
    and data-generated consistency over curated rule tables.
- Gate status:
  - `p0_p1_methodology_fix_code=verified_as_infrastructure`.
  - `semantic_embedding_margin_as_main_method=rejected`.
  - `evidence_guided_partial_label_recovery_method_v2=required_before_training`.
  - `ecppl_execution_gate=blocked_until_method_v2_spec_and_revised_artifacts`.

## Hypothesis Gate: Evidence-Guided Partial Label Recovery V2

- Hypothesis Agent:
  - Agent: `hypothesis_agent` (`019f4649-656a-7931-8605-190678c7b684`).
  - Output: `research/hypothesis.md`.
- Research Lead review:
  - The revised hypothesis is testable and aligned with the user's clarified
    core ideas.
  - It frames the method as evidence-guided partial-label recovery for
    closed-set VG SGG.
  - It explicitly separates two mechanisms:
    - missing VG relation-label recovery as partial/multi-label learning;
    - candidate-conditioned relation visual evidence verification before soft
      supervision.
  - It demotes semantic/text embedding retrieval to high-recall candidate
    proposal or text-only control.
  - It removes unsupported claims of learned posterior, calibrated probability,
    or `P(q is reliable)` unless a future split-safe calibration gate is
    approved.
- Decision:
  - Approve the revised hypothesis gate for
    `EG-PLR-PredCls-VG-001`.
  - Mark the prior EC-PPL experiment and implementation specs stale where they
    center learned/calibrated posterior wording or embedding-margin semantics.
  - Require an experiment-spec revision before any implementation or EC-PPL
    execution resumes.
- Gate status:
  - `hypothesis_gate_v2=approved`.
  - `experiment_spec_v2=pending_experiment_planner_revision`.
  - `implementation_spec_v2=blocked_until_experiment_gate`.
  - `coding_agent=blocked_for_method_v2`.
  - `ecppl_execution_gate=blocked`.

## Experiment Gate: Evidence-Guided Partial Label Recovery V2

- Experiment Planner:
  - Agent: `experiment_planner` (`019f464c-3d8d-7522-b628-e1d3a4c174d2`).
  - Output: `research/experiment_spec.md`.
- Reviewer precheck:
  - Agent: `reviewer_agent` (`019f4308-9c7b-78b1-b262-a9ffd6206c3f`).
  - Output: `research/review.md`, section
    `EG-PLR V2 Experiment Gate Precheck`.
  - Recommendation: `accept-to-continue-experiment-gate-v2`.
  - Blocking issues: none.
- Research Lead review:
  - The revised experiment spec tests the two approved mechanisms:
    - missing-label recovery as partial/multi-label supervision;
    - relation-conditioned visual evidence verification before soft training
      targets are used.
  - Semantic/text embedding retrieval is restricted to candidate proposal or
    text-only control, not final relation evidence.
  - The control matrix is sufficient for the experiment gate:
    observed-only, candidate-negative, prior-only, text-only, visual-ablation,
    no-counterfactual/no-consistency if applicable, and equal-capacity
    observed-only if a trainable verifier is added.
  - Baseline, Visual Genome split, evaluator, checkpoint provenance,
    diagnostic-only hidden proxies, long-tail analysis, predicate-frequency
    analysis, and object-pair prior domination checks are pre-registered.
- Decision:
  - Approve the v2 experiment gate for `EG-PLR-PredCls-VG-001`.
  - Do not approve implementation yet.
  - Mark the existing `research/implementation_spec.md` as stale for EG-PLR
    v2 until it is rewritten against the approved v2 experiment and reviewed.
  - Keep all EC-PPL/EG-PLR training and control execution blocked until a fresh
    v2 implementation-spec gate is approved.
- Non-blocking risks carried forward:
  - Candidate proposal can still be object-pair-prior dominated unless proposal
    source composition and prior-domination diagnostics are enforced.
  - If only shuffle/noise perturbation proxies are feasible, claims must be
    limited to visual-feature dependence rather than causal relation evidence
    verification.
  - A VG-trained SGDet EGTR checkpoint can support only a within-protocol
    project baseline, not official EGTR PredCls reproduction.
- Gate status:
  - `hypothesis_gate_v2=approved`.
  - `experiment_gate_v2=approved`.
  - `implementation_spec_v2=required_next`.
  - `implementation_gate_v2=not_approved`.
  - `coding_agent=blocked_for_method_v2`.
  - `experiment_runner=blocked_for_eg_plr_v2`.

## Implementation Gate: Evidence-Guided Partial Label Recovery V2

- Implementation spec:
  - File: `research/implementation_spec.md`.
  - Experiment: `EG-PLR-PredCls-VG-001`.
  - Status before review: draft for Reviewer precheck.
- Reviewer precheck:
  - Agent: `reviewer_agent` (`019f4308-9c7b-78b1-b262-a9ffd6206c3f`).
  - Output: `research/review.md`, section
    `EG-PLR V2 Implementation Gate Precheck`.
  - Recommendation: `accept-to-continue-implementation-gate-v2`.
  - Blocking issues: none.
- Research Lead review:
  - The v2 implementation spec maps code work to the approved EG-PLR
    experiment stages: candidate proposer, visual relation verifier, and
    partial-label recovery supervision.
  - It preserves Visual Genome labels, GT, splits, evaluator semantics, metric
    definitions, hidden-proxy diagnostic boundaries, and reproduction claim
    boundaries.
  - It requires relation-instance identity and shared candidate identities
    across EG-PLR and controls.
  - It restricts semantic/text embedding to candidate proposal or text-only
    control, and requires full EG-PLR soft targets to derive from
    relation-conditioned visual evidence.
  - It forbids probability, learned-posterior, calibrated-posterior, and
    official EGTR PredCls reproduction claims.
  - It requires v2 claim artifacts under `outputs/q_vprs/eg_plr/`; stale
    EC-PPL artifacts and namespace paths remain non-claim legacy/audit
    material.
- Decision:
  - Approve the EG-PLR v2 implementation gate for the file scopes and
    verification checks in `research/implementation_spec.md`.
  - Authorize Coding Agent to implement only the approved v2 files and tests.
  - Do not authorize benchmark training, evaluation, result interpretation,
    artifact promotion, data/evaluator/metric changes, calibration/reliability
    heads, or official reproduction claims.
  - Coding Agent must stop and report if implementation requires files outside
    the approved table or if the visual verifier collapses to global-only,
    geometry-only, text-only, or object-pair-prior evidence.
- Non-blocking risks carried forward:
  - Empirical object-pair prior domination remains a result-analysis risk and
    must be tested with prior-only controls and correlation/rank-agreement
    diagnostics.
  - Frozen VLM/model evidence is acceptable for the first implementation, but
    causal visual-grounding claims must remain limited unless
    relation-breaking and relation-preserving diagnostics pass.
  - Broad shared files such as `data/dataloaders/coco.py`,
    `src/methods/egtr_method.py`, and `src/modules/egtr/egtr.py` require
    observed-only equality and evaluator-output safety tests before run-plan
    approval.
- Gate status:
  - `hypothesis_gate_v2=approved`.
  - `experiment_gate_v2=approved`.
  - `implementation_spec_v2=approved`.
  - `implementation_gate_v2=approved`.
  - `coding_agent=approved_for_eg_plr_v2_scoped_implementation`.
  - `experiment_runner=blocked_until_post_implementation_protocol_check`.

## Implementation Progress Audit: EG-PLR V2 First Slice

- Coding Agent:
  - Agent: `coding_agent` (`019f430e-4293-7f31-9b96-702d6412e67a`).
  - Scope: bounded first implementation slice under the approved EG-PLR v2
    implementation gate.
- Files implemented:
  - `tools/analysis/build_eg_plr_candidate_proposals.py`
  - `tools/analysis/build_eg_plr_visual_evidence.py`
  - `tools/analysis/export_eg_plr_partial_labels.py`
  - `tools/analysis/check_eg_plr_protocol.py`
  - `tools/analysis/collect_eg_plr_artifact_manifest.py`
  - `tools/analysis/prepare_eg_plr_run_plan.py`
  - `data/dataloaders/partial_label_recovery.py`
  - train-only hook in `data/dataloaders/coco.py`
  - focused tests under `tests/analysis/test_eg_plr_*` and
    `tests/dataloaders/test_partial_label_recovery_augmentor.py`
- Research Lead audit outcome:
  - Candidate proposal, visual evidence, partial-label export, protocol, run
    plan, artifact collection, and train-only dataloader augmentor scaffolding
    are implemented for EG-PLR v2 naming and namespace.
  - Claim-supporting artifacts are restricted to `outputs/q_vprs/eg_plr/`.
  - No real `outputs/q_vprs/eg_plr/` claim artifacts were written during this
    audit; only `/tmp/eg_plr_v2_research_lead_smoke/` dry-run artifacts were
    generated.
  - Local `data/VisualGenome/train.json` was inspected and is COCO-style with
    top-level `annotations`, so the candidate builder's explicit schema guard
    matches the local file shape. Full generation still requires an explicit
    train-safe semantic score artifact.
  - A P1 audit issue was found and fixed: external visual-source scores and
    claim partial-label `soft_target` / `negative_weight` now fail if outside
    `[0, 1]` instead of being silently clipped.
- Research Lead verification commands:
  - `conda run -n hsg python3 -m py_compile ...`: passed for the new EG-PLR
    scripts, dataloader hook, tests, and EGTR partial-label loss test module.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_candidate_proposals.py`:
    passed `6/6`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_visual_evidence.py`:
    passed `4/4`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_partial_label_export.py`:
    passed `4/4`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_protocol_checks.py`:
    passed `6/6`.
  - `conda run -n hsg python3 tests/dataloaders/test_partial_label_recovery_augmentor.py`:
    passed `6/6`.
  - `conda run -n hsg python3 tests/modules/test_egtr_partial_label_loss.py`:
    not runnable directly because `pytest` is missing in `hsg`.
  - `/tmp` dry-run artifact chain generated candidate, visual evidence,
    partial-label, run-plan, and artifact-collection smoke artifacts; protocol
    check correctly rejected them as `diagnostic_only` and claim-ineligible.
- Remaining required implementation work before Experiment Runner:
  - real `predicate_band_table.csv` and candidate coverage builder under
    EG-PLR naming;
  - real train-safe semantic proposal score artifact or adapter;
  - real relation-conditioned visual source/artifact for full train rows;
  - hidden-proxy diagnostic artifact;
  - EG-PLR condition configs and config/protocol checks;
  - predicate-band metric summarizer;
  - full regenerated `outputs/q_vprs/eg_plr/` artifacts and passing
    `check_eg_plr_protocol.py`.
- Gate status:
  - `eg_plr_v2_first_implementation_slice=verified`.
  - `eg_plr_v2_full_implementation=partial`.
  - `experiment_runner=blocked_until_remaining_v2_artifacts_and_protocol_pass`.
  - `claim_supporting_training=not_approved`.

## Implementation Progress Audit: EG-PLR V2 Second Slice

- Coding Agent:
  - Agent: `coding_agent` (`019f430e-4293-7f31-9b96-702d6412e67a`).
  - Scope: bounded second implementation slice under the approved EG-PLR v2
    implementation gate.
- User-methodology constraint reaffirmed:
  - The method has two core ideas:
    - recover missing VG relation labels as partial/multi-label learning, so
      unannotated predicates are not treated as automatic negatives;
    - use relation-conditioned visual evidence with candidate-conditioned
      propose-then-verify logic to decide whether a candidate relation can
      become soft supervision.
  - Semantic/text embeddings remain candidate proposal or text-only controls,
    not the main evidence source and not the paper's central claim.
- Scope completed:
  - Added EG-PLR v2 predicate-band, candidate-coverage, hidden-proxy,
    hidden-proxy ranking, and predicate-band metric analysis tools.
  - Added EG-PLR condition configs for full, candidate-negative, prior-only,
    text-only, and visual-ablation conditions.
  - Converted `configs/VisualGenome/EGTR_PredCls_ObservedOnly.py` from stale
    EC-PPL naming to the EG-PLR v2 observed-only baseline contract.
  - Extended `prepare_eg_plr_run_plan.py` so the run plan records all six
    condition config paths by default.
  - Extended `check_eg_plr_protocol.py` to load repo configs robustly from the
    CLI path and to validate all supplied condition configs.
  - Added a protocol test that checks the prepared run plan against the real
    six-condition repo config set.
- Research Lead / quality-reviewer audit outcome:
  - `VERDICT: PASS` for implementation scaffolding readiness.
  - A real guardrail issue was found and fixed: the prepared run plan
    previously omitted config paths, and the observed-only config still carried
    the stale `EC-PPL-PredCls-VG-001` experiment id. A complete six-config
    protocol check would fail before this fix.
  - A second guardrail issue was found and fixed: config loading from
    `check_eg_plr_protocol.py` failed when run from the script entry point
    because repo root was absent from `sys.path`.
  - No real `outputs/q_vprs/eg_plr/` claim artifacts were written.
  - No training, evaluation, data-label, GT, evaluator, or metric change was
    performed.
- Research Lead verification commands:
  - `conda run -n hsg python3 -m py_compile ...`: passed for updated EG-PLR
    protocol/run-plan/config/test files.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_candidate_proposals.py`:
    passed `6/6`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_visual_evidence.py`:
    passed `4/4`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_partial_label_export.py`:
    passed `4/4`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_protocol_checks.py`:
    passed `9/9`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_artifacts.py`:
    passed `5/5`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_hidden_proxy.py`:
    passed `5/5`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_metrics.py`:
    passed `2/2`.
  - `conda run -n hsg python3 tests/dataloaders/test_partial_label_recovery_augmentor.py`:
    passed `6/6`.
- Remaining required work before Experiment Runner:
  - generate full train-only EG-PLR artifacts under `outputs/q_vprs/eg_plr/`;
  - provide or build an approved train-safe relation-conditioned visual evidence
    source for full train rows;
  - run `collect_eg_plr_artifact_manifest.py` and `check_eg_plr_protocol.py`
    on real artifacts and the prepared run plan;
  - record checkpoint initialization/load diagnostics before any
    claim-supporting PredCls training.
- Gate status:
  - `eg_plr_v2_second_implementation_slice=verified`.
  - `eg_plr_v2_full_implementation=partial`.
  - `experiment_runner=blocked_until_real_eg_plr_artifacts_and_protocol_pass`.
  - `claim_supporting_training=not_approved`.

## Implementation Progress Audit: EG-PLR V2 Candidate Artifacts

- Research Lead audit date: 2026-07-09.
- Scope:
  - Generate full-train EG-PLR candidate-side artifacts without training,
    evaluation, data-label changes, evaluator changes, or metric changes.
  - Keep semantic/text embeddings restricted to candidate proposal and
    controls, not final EG-PLR evidence.
- Code changes completed in this audit:
  - `tools/analysis/build_eg_plr_candidate_proposals.py` now supports a
    label-free CLIP triplet-text embedding artifact directly via
    `--triplet-text-embeddings`.
  - The candidate semantic score is:
    `semantic_proposal_score=(cosine(E(s,p_obs,o), E(s,q,o))+1)/2`.
  - This score is proposal-only. The full EG-PLR target is still required to
    come from relation-conditioned visual evidence `e_vr`.
  - `tools/analysis/build_eg_plr_candidate_coverage.py` now validates row-level
    `candidate_identity_hash`, reads only `rel["train"]` for denominator
    counts, and reports pre-registered sufficiency flags.
  - Focused tests were extended for CLIP triplet-text proposal, identity hash
    mismatch rejection, and candidate coverage sufficiency output.
- Generated EG-PLR artifacts:
  - `outputs/q_vprs/eg_plr/predicate_band_table.csv`.
  - `outputs/q_vprs/eg_plr/candidate_proposals_train.jsonl`.
  - `outputs/q_vprs/eg_plr/candidate_manifest.json`.
  - `outputs/q_vprs/eg_plr/candidate_coverage.json`.
  - `outputs/q_vprs/eg_plr/hidden_proxy_manifest.json`.
  - `outputs/q_vprs/eg_plr/run_plan.json`.
  - `outputs/q_vprs/eg_plr/protocol_check.json`.
  - `outputs/q_vprs/eg_plr/artifact_collection.json`.
- Candidate artifact facts:
  - Candidate budget: top-5 unobserved predicates per train relation instance.
  - Candidate rows: `1,578,210`.
  - Candidate artifact size: approximately `655M`.
  - Candidate identity checksum:
    `585414530f5fd0f891f318e8e1c9f6aab9b5aa84967020729e9b7634b762ac57`.
  - Source split: `train`.
  - `diagnostic_only=false`.
  - `claim_supporting_eligible=true` for the candidate artifact.
  - Proposal source composition:
    `semantic_text=true`, `object_pair_train_prior=true`,
    `train_frequency=true`, `final_visual_evidence=false`.
  - CLIP triplet-text embedding checksum:
    `20946654611cfa6f5379a481615408ced24e6b2c323bb7efb1bedefd968bcf70`.
- Candidate coverage:
  - Head: `10/10` predicates covered, `593582` candidate rows,
    relation-instance ratio over all train relations `0.970596435201906`,
    sufficient for registered claim: `true`.
  - Body: `20/20` predicates covered, `417811` candidate rows,
    relation-instance ratio over all train relations `0.8905532216878616`,
    sufficient for registered claim: `true`.
  - Tail: `19/20` predicates covered, `566817` candidate rows,
    relation-instance ratio over all train relations `0.9469842416408463`,
    sufficient for registered claim: `true`.
  - Decision on candidate budget:
    top-5 is retained for the next artifact stage because it passes the
    pre-registered body/tail candidate sufficiency thresholds. Increasing to
    top-10 may be considered later as an ablation or val-selected candidate
    count, but it is not required to unblock the current candidate-coverage
    gate.
- Hidden proxy diagnostic:
  - `outputs/q_vprs/eg_plr/hidden_proxy_manifest.json` generated with
    `37140` rows from `train` and `val`.
  - It remains `diagnostic_only=true` and
    `claim_supporting_eligible=false`.
  - Proxy rows are not appended to VG GT, evaluator inputs, metrics,
    checkpoint selection, or final benchmark claims.
- Protocol/artifact status:
  - `collect_eg_plr_artifact_manifest.py` reports `ok=false`.
  - Missing artifacts:
    - `visual_evidence_train.jsonl`
    - `visual_evidence_manifest.json`
    - `partial_label_training_train.jsonl`
    - `partial_label_training_manifest.json`
  - `check_eg_plr_protocol.py --run-plan outputs/q_vprs/eg_plr/run_plan.json`
    correctly fails because the visual-evidence and partial-label manifests are
    missing.
- Verification:
  - `conda run -n hsg python3 -m py_compile ...`: passed for the updated
    candidate proposal and coverage scripts/tests.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_candidate_proposals.py`:
    passed `7/7`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_artifacts.py`:
    passed `5/5`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_protocol_checks.py`:
    passed `9/9`.
- No forbidden edits observed:
  - no `data/VisualGenome/*` mutation;
  - no `lib/evaluation/*` mutation;
  - no VG label, GT, evaluator, metric, checkpoint-selection, training, or
    result-interpretation change.
- Gate status:
  - `eg_plr_v2_candidate_artifacts=generated_train_only`.
  - `eg_plr_v2_candidate_coverage=passes_registered_sufficiency_thresholds`.
  - `eg_plr_v2_visual_evidence_artifact=missing`.
  - `eg_plr_v2_partial_label_artifact=missing`.
  - `eg_plr_v2_full_protocol_check=failed_expected_missing_visual_and_partial_artifacts`.
  - `experiment_runner=blocked_until_visual_and_partial_artifacts_protocol_pass`.
  - `claim_supporting_training=not_approved`.

## Implementation Progress Audit: EG-PLR V2 Full Artifact Readiness

- Research Lead audit date: 2026-07-09.
- Scope:
  - Complete the approved non-training EG-PLR v2 artifact chain under
    `outputs/q_vprs/eg_plr/`.
  - Generate relation-conditioned visual evidence `e_vr` and partial-label
    targets for the already generated train candidate set.
  - Preserve the claim boundary: this is artifact/protocol readiness, not SGG
    performance evidence.
- Code changes completed in this audit:
  - `tools/analysis/build_eg_plr_visual_evidence.py` now supports direct
    train-only projected CLIP patch cache pooling:
    subject GT box patches, object GT box patches, and union GT box patches are
    pooled and scored against candidate triplet CLIP text queries.
  - The full EG-PLR evidence score is:
    `e_vr=clip01((cosine(relation_patch_pool, candidate_triplet_text)+1)/2)`.
  - `e_vr` is not a learned posterior, calibrated probability, or
    object-pair/text-only score.
  - `tests/analysis/test_eg_plr_visual_evidence.py` now covers the cache-mode
    relation-patch pooling path and checks that `positive_posterior` is not
    emitted.
- Cache namespace handling:
  - Created
    `outputs/q_vprs/eg_plr/projected_clip_patch_cache/manifest_train_projected.json`.
  - The manifest contains `57723` train image records and namespace-local
    symlinks to train-safe projected CLIP patch tensors.
  - This avoids copying the existing `23G` projected patch tensor cache and
    avoids consuming stale EC-PPL relation-evidence or posterior artifacts.
  - The EG-PLR visual evidence manifest records only EG-PLR namespace cache
    paths, train VG geometry artifacts, candidate artifact checksum, and the
    label-free CLIP triplet text embedding checksum.
- Generated visual evidence artifacts:
  - `outputs/q_vprs/eg_plr/visual_evidence_train.jsonl`.
  - `outputs/q_vprs/eg_plr/visual_evidence_manifest.json`.
  - Rows: `1,578,210`.
  - Size: approximately `1.3G`.
  - `visual_feature_status=relation_conditioned_visual_evidence_available`.
  - `visual_feature_source=frozen_clip_triplet_patch_pooling`.
  - `visual_encoder_space=clip_projection_512`.
  - `text_or_query_encoder_space=clip_text_space`.
  - `global_image_pooling_used=false`.
  - Candidate identity checksum:
    `585414530f5fd0f891f318e8e1c9f6aab9b5aa84967020729e9b7634b762ac57`.
- Generated partial-label artifacts:
  - Full EG-PLR:
    `outputs/q_vprs/eg_plr/partial_label_training_train.jsonl`.
  - Candidate-negative:
    `outputs/q_vprs/eg_plr/partial_label_training_candidate_negative_train.jsonl`.
  - Prior-only:
    `outputs/q_vprs/eg_plr/partial_label_training_prior_only_train.jsonl`.
  - Text-only:
    `outputs/q_vprs/eg_plr/partial_label_training_text_only_train.jsonl`.
  - Visual-ablation:
    `outputs/q_vprs/eg_plr/partial_label_training_visual_ablation_train.jsonl`.
  - Each artifact has `1,578,210` rows and the same candidate identity checksum.
  - Full EG-PLR manifest policy:
    `soft_target=e_vr; negative_weight=1-e_vr`.
- Artifact/protocol checks:
  - `outputs/q_vprs/eg_plr/artifact_collection.json`: `ok=true`.
  - `outputs/q_vprs/eg_plr/protocol_check.json`: `ok=true`.
  - Protocol checked all six condition configs:
    observed-only, EG-PLR, candidate-negative, prior-only, text-only, and
    visual-ablation.
  - Candidate, visual evidence, and full partial-label manifests share the same
    candidate identity checksum.
- Evidence-score sanity:
  - Full EG-PLR soft target rows: `1,578,210`.
  - `soft_target` min: `0.35933759808540344`.
  - `soft_target` max: `0.5383318588137627`.
  - `soft_target` mean: `0.44417295704381454`.
  - Full EG-PLR soft targets are not identical to text-only scores:
    mean absolute delta from text-only `0.5520973884187459`.
  - Full EG-PLR soft targets are not identical to prior-only scores:
    mean absolute delta from prior-only `0.4192834339401562`.
- Risk carried forward:
  - The current frozen CLIP patch evidence scores are relatively narrow
    (`~0.36` to `~0.54`). This may weaken training signal strength even though
    the protocol is now complete.
  - Therefore artifact readiness does not support a performance claim. It only
    authorizes considering a later Experiment Runner gate after checkpoint/load
    diagnostics and run approval.
- Verification:
  - `conda run -n hsg python3 -m py_compile
    tools/analysis/build_eg_plr_visual_evidence.py
    tests/analysis/test_eg_plr_visual_evidence.py`: passed.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_visual_evidence.py`:
    passed `5/5`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_partial_label_export.py`:
    passed `4/4`.
  - `conda run -n hsg python3 tests/analysis/test_eg_plr_protocol_checks.py`:
    passed `9/9`.
- No forbidden edits observed:
  - no `data/VisualGenome/*` mutation;
  - no `lib/evaluation/*` mutation;
  - no VG label, GT, evaluator, metric, checkpoint-selection, training, or
    result-interpretation change.
- Gate status:
  - `eg_plr_v2_candidate_artifacts=generated_train_only`.
  - `eg_plr_v2_visual_evidence_artifact=generated_train_only`.
  - `eg_plr_v2_partial_label_artifacts=generated_train_only_all_controls`.
  - `eg_plr_v2_artifact_collection=ok`.
  - `eg_plr_v2_protocol_check=ok`.
  - `experiment_runner=blocked_until_checkpoint_load_diagnostics_and_run_approval`.
  - `claim_supporting_training=not_approved`.

## Checkpoint Load Diagnostics: EG-PLR V2

- Research Lead audit date: 2026-07-09.
- Scope:
  - Verify the shared EGTR checkpoint candidate required by
    `EG-PLR-PredCls-VG-001`.
  - Do not train, evaluate, or claim PredCls reproduction.
- Diagnostic artifact:
  - `outputs/q_vprs/eg_plr/checkpoint_load_diagnostics.json`.
- Checkpoint identity:
  - Archive path: `outputs/pretrained/egtr/egtr_vg.tar.gz`.
  - Archive SHA256:
    `39e9f9ee9ff755ad4233f68a30333f8da756db3f2d95a236e3e1b5e142d5d2fe`.
  - Resolved checkpoint path:
    `outputs/pretrained/egtr/egtr__pretrained_detr__SenseTime__deformable-detr__batch__32__epochs__150_50__lr__1e-05_0.0001__visual_genome__finetune__version_0/batch__64__epochs__50_25__lr__2e-07_2e-06_0.0002__visual_genome__finetune/version_0/checkpoints/epoch=03-validation_loss=1.71.ckpt`.
  - Resolved checkpoint SHA256:
    `8926640facecd2784160c221c048dd4209df7d623ceb3c9eda289a11cb1f84d5`.
  - Both hashes match `reproduction/baselines/egtr/checkpoint_manifest.md`.
- Checkpoint structure:
  - Lightning checkpoint top-level keys include `epoch`, `global_step`,
    `state_dict`, `optimizer_states`, and `lr_schedulers`.
  - State dict keys: `633`.
  - All state dict keys use the official Lightning `model.` prefix.
  - Epoch: `3`.
  - Global step: `3608`.
  - `model.rel_dist` exists with shape `[50]` and sum-abs `1.0`.
  - `model.triplet_dist` exists with shape `[151, 151, 50]` and sum-abs
    `13485808.0`.
- CPU-only load smoke:
  - Command shape:
    `CUDA_VISIBLE_DEVICES= conda run -n hsg python3 -c build_egtr(EGTR_PredCls_EGPLR.py, device=cpu, egtr_pretrained_path=archive)`.
  - Status: passed.
  - Loader output: `missing=0`, `unexpected=0`.
  - Loaded model class: `DetrForSceneGraphGeneration`.
  - Feature extractor: `DeformableDetrFeatureExtractor`.
  - Frequency-bias tensors loaded nonzero as above.
- Config consistency:
  - Six condition configs reference the same archive path and SHA256:
    observed-only, EG-PLR, candidate-negative, prior-only, text-only, and
    visual-ablation.
  - Observed-only has `rel_partial_label_weighting=false`.
  - EG-PLR and all controls that consume candidates have
    `rel_partial_label_weighting=true`.
- Artifact/protocol inputs:
  - `outputs/q_vprs/eg_plr/artifact_collection.json`: `ok=true`.
  - `outputs/q_vprs/eg_plr/protocol_check.json`: `ok=true`.
- Active resource blocker:
  - A previous observed-only audit process is still running on GPUs.
  - A PENet SGDet evaluation process is also running.
  - Current GPUs are occupied, including A100 devices.
  - Therefore no EG-PLR DDP run is launched in this audit.
- Claim boundary:
  - This diagnostic validates checkpoint availability and load compatibility
    for a shared project-internal initialization candidate.
  - It is not official EGTR PredCls reproduction evidence.
  - It is not SGG training, evaluation, mR/R evidence, or hypothesis support.
- Gate status:
  - `eg_plr_v2_checkpoint_load_diagnostics=passed`.
  - `eg_plr_v2_artifact_collection=ok`.
  - `eg_plr_v2_protocol_check=ok`.
  - `experiment_runner=blocked_by_active_gpu_jobs_and_pending_run_approval`.
  - `claim_supporting_training=not_approved`.

## Run-Gate Resource Snapshot: EG-PLR V2

- Research Lead audit date: 2026-07-09.
- Snapshot UTC: 2026-07-09T12:15:07Z.
- Scope:
  - Re-check whether the completed EG-PLR artifact/protocol/checkpoint gates
    can move to Experiment Runner launch.
  - Do not start training or evaluation.
- Current resource evidence:
  - Physical A100 id `3`: `28002/40960 MiB`, `100%` utilization.
  - Physical A100 id `4`: `26865/40960 MiB`, `100%` utilization.
  - Both A100s fail the recorded co-existence policy because free VRAM is
    below `25 GB`.
  - RTX 2080 Ti devices are also heavily occupied in the current
    `nvidia-smi` snapshot.
- Active blocking jobs:
  - Observed-only EGTR PredCls audit:
    `ecppl_predcls_observed_only_seed13_lightning_ddp_resume_epoch0_audit_20260709`.
  - PENet SGDet evaluation:
    `PENet_pr84base_official_sgdet_full_vg_no_overlap_union_relu`.
- Observed-only audit status:
  - Metrics path:
    `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_resume_epoch0_audit_20260709/lightning/metrics.csv`.
  - Latest inspected training row was around epoch `2`, step `19661`.
  - Exit-code file absent at snapshot time.
- Decision:
  - Do not launch EG-PLR DDP from this resource state.
  - Keep Experiment Runner blocked until active GPU jobs finish or the user
    gives an explicit resource-management instruction, and until a separate
    EG-PLR run approval is recorded.
- Gate status:
  - `eg_plr_v2_artifacts_protocol_checkpoint=ready`.
  - `eg_plr_v2_training_launch=blocked_by_resource_policy_and_pending_run_approval`.
  - `claim_supporting_training=not_started`.

## Experiment Runner Launch Approval Packet: EG-PLR V2

- Research Lead audit date: 2026-07-09.
- Recheck UTC: 2026-07-09T12:17:14Z.
- Current readiness:
  - `collect_eg_plr_artifact_manifest.py --root outputs/q_vprs/eg_plr`:
    `ok=true`.
  - `check_eg_plr_protocol.py --run-plan outputs/q_vprs/eg_plr/run_plan.json`:
    `ok=true`, failures `[]`.
  - Checkpoint/load diagnostics are already passed with `missing=0` and
    `unexpected=0`.
- Current blocker:
  - GPU resources remain occupied.
  - User/full-matrix run approval is still not recorded.
- Non-executing launch queue:
  - `outputs/q_vprs/eg_plr/experiment_runner_launch_queue.json`.
  - Status: `prepared_not_launched`.
  - Matrix size: six conditions x three seeds = `18` planned runs.
- Launch-shape decision:
  - Fresh observed-only, EG-PLR, and control fine-tuning must rely on the
    config-level shared initialization:
    `egtr_pretrained_path=outputs/pretrained/egtr/egtr_vg.tar.gz`.
  - Do not pass the EGTR tar archive as `--ckpt_path` for fresh training.
    `--ckpt_path` is only for Lightning `.ckpt` resume or compatible external
    `.pth/.pt` loading paths.
- Full VG matrix required for claim-supporting evidence:
  - Conditions:
    observed-only, EG-PLR, candidate-negative, prior-only, text-only,
    visual-ablation.
  - Seeds: `13`, `42`, `2026`.
  - Dataset/task: full Visual Genome PredCls under unchanged VG labels,
    evaluator, split, and metric semantics.
  - Epoch budget: `30` maximum per condition/seed with the registered
    validation checkpoint-selection rule.
  - Device policy: dual A100 DDP only when the A100 co-existence policy passes;
    otherwise do not launch a full-matrix job.
- Command template after resource and user approval:

```bash
CUDA_VISIBLE_DEVICES=0,1 PYTHONUNBUFFERED=1 \
NCCL_ASYNC_ERROR_HANDLING=1 TORCH_NCCL_ASYNC_ERROR_HANDLING=1 \
conda run --no-capture-output -n hsg python3 train.py \
  --method EGTR \
  --dataname VisualGenome \
  --config_file <condition_config.py> \
  --eval_mode predcls \
  --seed <13|42|2026> \
  --epoch 30 \
  --gpus 0 1 \
  --output_dir outputs \
  --ex_name <eg_plr_predcls_condition_seed_ddp_tag>
```

- Claim boundary:
  - The current `outputs/q_vprs/eg_plr/run_plan.json` and condition configs
    still record `claim_supporting_execution=false` and
    `evidence_label=implementation_audit` as safety labels.
  - A single completed condition/seed, or any incomplete subset of the matrix,
    remains `implementation_audit` and cannot support/reject the hypothesis.
  - Claim-supporting interpretation requires the full approved matrix or an
    explicit later Research Lead decision that narrows the claim before seeing
    results.
- Decision:
  - Do not launch now.
  - When GPUs satisfy policy and the user approves, Experiment Runner may start
    the full VG matrix using the command template above, recording each run in
    `research/results.md`.
- Gate status:
  - `eg_plr_v2_launch_packet=prepared`.
  - `eg_plr_v2_training_launch=blocked_by_resource_policy_and_pending_user_approval`.

## Method Review Decision: Visual Evidence Line Insufficient

- Research Lead audit date: 2026-07-09.
- Trigger:
  - User agreed that the current visual relation evidence line is not strong
    enough.
  - Method review focused on whether EG-PLR really verifies proposed relation
    candidates with relation-conditioned visual evidence.
- Evidence reviewed:
  - `research/idea.md`.
  - `research/hypothesis.md`.
  - `research/experiment_spec.md`.
  - `research/results.md`.
  - `research/review.md`, section
    `EG-PLR Method Novelty Review: Visual Evidence Line`.
  - Current artifact facts: full EG-PLR visual evidence uses frozen CLIP
    subject/object/union patch pooling against candidate triplet text; evidence
    scores are narrow and artifact readiness is not performance or grounding
    evidence.
- Decision:
  - Keep the core method framing:
    missing-label partial/multi-label recovery plus relation-conditioned
    evidence gating.
  - Downgrade the current frozen-CLIP visual artifact to
    `visual_feature_dependence_audit` for claim purposes.
  - Do not claim that the current EG-PLR artifact solves robust or causal
    relation evidence verification.
  - Do not run the current full VG matrix as a claim-supporting AAAI method
    evaluation unless the visual claim is narrowed to the current proxy or a
    stronger verifier/diagnostic revision is approved.
- Required next method strengthening:
  - relation-breaking diagnostic where necessary evidence removal or mismatch
    lowers `e_vr`;
  - relation-preserving diagnostic where irrelevant perturbation keeps `e_vr`
    stable;
  - prior residual diagnostic against object-pair co-occurrence;
  - text residual diagnostic against triplet/predicate text similarity;
  - visual-ablation control showing full EG-PLR exceeds visual-disabled
    evidence.
- Gate status:
  - `visual_evidence_line_current_strength=insufficient_for_strong_visual_claim`.
  - `current_full_matrix_claim_support=not_approved`.
  - `current_artifacts_allowed_use=implementation_audit_or_visual_feature_dependence_audit`.
  - `method_revision_required_before_strong_visual_claim`.

## Visual Evidence Design Principle: Effectiveness Over Rules

- Research Lead audit date: 2026-07-09.
- User constraint:
  - The visual evidence component must pursue empirical effectiveness.
  - Rule-engineering methods are rejected for the claim-supporting method.
- Decision:
  - Do not use curated evidence-type tables, handcrafted conflict lattices,
    manually assigned promote/suppress/ignore rules, or if-else predicate
    logic as the claim-supporting visual verifier.
  - Evidence-type language may be used only for explanation, diagnostics,
    error analysis, or reporting. It must not define the training target or
    final verification score.
  - The visual line should be revised toward a learned or frozen-foundation
    relation-conditioned verifier whose behavior is validated empirically.
- Preferred mechanism class:
  - predicate/candidate-conditioned attention over subject, object, union, and
    context tokens;
  - data-generated counterfactuals rather than hand-written relation rules;
  - continuous evidence score learned or estimated from visual features;
  - consistency losses or contrastive objectives for factual, relation-breaking,
    and relation-preserving views;
  - strict controls showing gains are not explained by object-pair prior,
    text-only similarity, visual feature shuffling, or candidate exposure.
- Forbidden claim-supporting shortcuts:
  - hard-coded predicate conflict lists;
  - deterministic semantic granule rules;
  - object-pair prior as verifier;
  - text/predicate embedding similarity as verifier;
  - geometry-only thresholds as verifier;
  - manual thresholds selected without the pre-registered validation protocol.
- Gate status:
  - `visual_verifier_design_principle=learned_or_foundation_model_evidence_over_rules`.
  - `rule_engineering_visual_verifier=forbidden_for_claim_supporting_method`.
  - `evidence_type_rules=diagnostic_only`.

## Original Semantic-Granule Probe Supersession Audit

- Research Lead audit date: 2026-07-09.
- Original referenced task:
  - The pasted initial task requested a Triplet-Conditioned Multi-Granule
    Negative Learning offline probe with curated semantic granules, conflict
    edges, object-pair prior terms, probe-set rules, and hand-specified
    `w_neg` thresholds.
- Later user constraints:
  - The method should not be a rule-engineering route.
  - The core idea is missing-label recovery plus visual relation evidence
    verification.
  - Visual verification should pursue effectiveness through learned or
    foundation-model evidence, not manually curated compatibility logic.
- Decision:
  - The original deterministic semantic-granule probe is superseded for the
    active EG-PLR method route.
  - Do not create or revive `triplet_semantic_granules.json`,
    `triplet_semantic_granule_probe.json`, or semantic-granule probe figures as
    current-method deliverables unless the user explicitly reopens that
    diagnostic branch.
  - Existing historical research-loop notes may remain as provenance, but they
    must not define the active method, training target, verifier score, or claim
    evidence.
- Gate status:
  - `original_semantic_granule_probe=superseded`.
  - `semantic_granule_claim_route=not_active`.
  - `rule_based_w_neg_probe=not_current_deliverable`.
  - `active_route=eg_plr_visual_evidence_partial_label_recovery`.

## Method Scope Update: External Verifier Paper Retired

- Research Lead audit date: 2026-07-09.
- User constraint:
  - The CAGE-SGG paper is abandoned for this project and must not be used as a
    source, baseline, citation anchor, or method analogy in the active EG-PLR
    design.
- Decision:
  - Supersede earlier CAGE-inspired wording in active EG-PLR method documents.
  - Keep only the generic mechanism: high-recall candidate proposal followed
    by learned or foundation-model relation-conditioned visual evidence
    verification.
  - Future method comparisons should use current SGG, open-vocabulary SGG,
    relation grounding, VLM grounding, and partial-label learning literature
    without relying on CAGE-SGG.
- Gate status:
  - `external_cage_framing=retired`.
  - `visual_verifier_source_policy=paper_agnostic_current_literature_required`.
  - `cage_sgg_no_longer_active_reference=true`.

## Visual Evidence Diagnostic Policy: Heatmaps

- Research Lead audit date: 2026-07-09.
- User preference:
  - The ideal visual component should find visual relation evidence and, if
    possible, expose the evidence spatially as a heatmap.
- Decision:
  - Heatmaps are useful as feasibility, diagnosis, and paper visualization, but
    they are not sufficient claim evidence by themselves.
  - Prefer occlusion or patch-deletion heatmaps over raw VLM attention maps:
    heat value should mean the verifier score drops when that region is
    removed or masked.
  - Raw attention maps may be reported only as auxiliary visualization, not as
    evidence that the model used the correct relation cue.
  - Claim-supporting visual evidence still requires quantitative controls:
    visual-ablation, text-only, prior-only, relation-breaking sensitivity, and
    relation-preserving stability.
- Gate status:
  - `relation_evidence_heatmap=diagnostic_allowed`.
  - `raw_attention_heatmap=auxiliary_not_claim_supporting`.
  - `occlusion_score_drop_heatmap=preferred_visual_diagnostic`.

## Grounded VLM Relation Representation Diagnostic Compatibility Gate

- Research Lead audit date: 2026-07-09.
- Trigger:
  - User proposed that the visual component should find visual relation evidence
    and, if appropriate, expose it through a heatmap.
  - User clarified that VLM is only a trial to test whether a strong VLM can
    provide an effective relation representation or relation-evidence signal,
    not the proposed method itself.
- Inputs reviewed:
  - `research/idea.md`: records the grounded VLM path as a visual relation
    representation probe, not as an approved VLM-distillation route or
    training target.
  - `research/hypothesis.md`: treats grounded VLM scoring and
    occlusion/patch-deletion heatmaps as future-gated relation-representation
    diagnostics only.
  - `research/experiment_spec.md`: defines diagnostic controls for pair-marked
    prompts, VLM/verifier agreement, prompt sensitivity, prior/text
    residual checks, and occlusion score-drop localization.
  - `research/results.md`: records prompt-only feasibility and the incomplete
    Qwen download/inference attempt; no VLM prediction or real heatmap exists.
  - `research/review.md`: Reviewer Agent recommendation is
    `accept-to-continue-diagnostic`, with no blocking issues for diagnostic-only
    continuation.
- Decision:
  - Approve grounded VLM scoring and occlusion/patch-deletion heatmaps as a
    diagnostic-compatible future probe of relation representation feasibility.
  - Do not approve grounded VLM outputs, heatmaps, raw attention maps,
    VLM distillation, VLM-derived `soft_target`, or VLM-derived
    `negative_weight` as claim-supporting artifacts or training targets.
  - Do not approve any new implementation gate for training, model-code changes,
    evaluator changes, label changes, or benchmark claims from this diagnostic.
  - Any future claim-supporting use must first complete a revised
    hypothesis/experiment/reviewer/decision chain and must show quantitative
    controls against object-pair priors, text-only shortcuts, wrong-box or
    swapped-role controls, relation-breaking sensitivity, relation-preserving
    stability, and head/body/tail failure analysis.
- Gate status:
  - `grounded_vlm_relation_representation_probe=approved_future_gated`.
  - `grounded_vlm_claim_method=not_approved`.
  - `grounded_vlm_training_target=not_approved`.
  - `vlm_heatmap_claim_evidence=not_approved`.
  - `vlm_prompt_only_feasibility=passed`.
  - `vlm_inference_status=incomplete_no_predictions`.
  - `vlm_occlusion_heatmap_status=not_generated`.

## Grounded VLM Relation Representation Diagnostic Run Packet

- Research Lead packet date: 2026-07-09.
- Status:
  - Prepared for user review.
  - Not launched.
  - Not an implementation gate.
  - Not claim-supporting training/evaluation.
- Purpose:
  - Test whether a grounded VLM can produce pair-marked relation evidence
    judgments and whether occlusion/patch-deletion score drops reveal an
    effective relation-instance representation rather than prompt-only,
    object-pair-prior, or box-marking artifacts.
- Minimal diagnostic command shape:

```bash
conda run -n hsg python tools/analysis/probe_vlm_relation_teacher_feasibility.py \
  --output-dir outputs/q_vprs/eg_plr/vlm_teacher_feasibility_qwen_diagnostic \
  --max-instances 8 \
  --candidate-predicates "on,near,riding,wearing,holding,under,behind,painted on" \
  --model-name Qwen/Qwen2.5-VL-3B-Instruct \
  --device cuda:0 \
  --max-image-side 768 \
  --max-new-tokens 80 \
  --run-model \
  --heatmap \
  --heatmap-grid 3 \
  --heatmap-max-probes 2
```

- Resource boundary:
  - Use only an idle non-A100 GPU or an explicitly approved A100 under the A100
    coexistence policy in `AGENTS.md`.
  - If the selected VLM weights are not cached and the download stalls or fails,
    record the failure in `research/results.md` and stop.
- Required success checks before interpretation:
  - `manifest.status == "model_completed"`.
  - `manifest.num_model_predictions > 0`.
  - Prediction JSONL exists and every interpreted row has a parseable answer,
    confidence, and `uses_marked_pair` field.
  - Heatmap files exist for the requested `--heatmap-max-probes`.
  - The diagnostic report records failure cases, not only visually pleasing
    examples.
- Required controls before any method claim:
  - no-image or image-blinded prompt control;
  - unmarked-image and wrong/random-box controls;
  - swapped subject/object prompt control;
  - negative/contradictory candidate predicates for the same marked pair;
  - prior-only and text-only residual analysis;
  - relation-breaking versus relation-preserving perturbation gap;
  - head/body/tail and object-pair-frequency breakdown.
- Stop conditions:
  - model download incomplete;
  - CUDA OOM or device conflict;
  - JSON answer parsing unstable;
  - VLM ignores marked pair;
  - heatmap score drops concentrate on box borders or unrelated background;
  - outputs require changes to VG labels, evaluator semantics, training targets,
    or model code.
- Gate status:
  - `vlm_diagnostic_run_packet=prepared_not_launched`.
  - `vlm_diagnostic_user_approval=pending`.
  - `vlm_diagnostic_claim_support=not_approved`.

## Predicate-Aware Relation Evidence Verifier Revision Gate

- Research Lead audit date: 2026-07-09.
- User assessment:
  - The project has a strong problem and a plausible partial-label recovery
    frame.
  - The current core weakness is visual relation evidence: static union/ROI
    features and CLIP compatibility are not enough to prove that visual facts
    are filtering missing predicates.
  - VLM probing is only a feasibility attempt for relation representation, not
    the method itself.
- Evidence reviewed:
  - `research/results.md` records that Qwen2.5-VL did not reach inference and
    BLIP-VQA only showed two small VQA predictions with no heatmap or controls.
  - `research/review.md` records that the current frozen-CLIP visual evidence
    line is insufficient for a strong visual-verification claim.
  - Existing EG-PLR artifacts support pipeline/protocol readiness, but not yet
    visual-evidence claim strength.
- Decision:
  - Revise the active method framing toward a learned or foundation-assisted
    predicate-aware relation evidence verifier followed by evidence-gated
    partial-label recovery.
  - Do not treat full EG-PLR training as the next proof step until a verifier
    diagnostic gate shows visual fact sensitivity beyond priors, text-only
    compatibility, visual ablation, and candidate exposure.
  - Do not use VLM prompt answers, BLIP yes/no outputs, or Qwen download status
    as evidence for relation representation quality.
  - Route the next hypothesis and experiment-spec revisions through the existing
    subagent gate chain before any new model-code implementation.
- Required verifier diagnostics before claim-supporting training interpretation:
  - predicate-query evidence extraction over subject, object, union, context,
    and geometry tokens;
  - factual score greater than relation-breaking counterfactual score;
  - stability under relation-preserving perturbations;
  - residual signal after prior-only and text-only controls;
  - sensitivity to wrong boxes, swapped subject/object roles, and negative or
    contradictory predicates;
  - head/body/tail and object-pair-frequency analysis;
  - hidden-positive ranking improvement.
- Gate status:
  - `predicate_aware_relation_verifier_revision=required`.
  - `current_clip_proxy_visual_claim=not_approved`.
  - `vlm_probe_relation_quality=not_established`.
  - `full_matrix_as_visual_claim_shortcut=not_approved`.
  - `next_hypothesis_revision=required`.
  - `next_experiment_spec_revision=required`.

## Predicate-Aware Relation Evidence Verifier Experiment Gate

- Research Lead decision date: 2026-07-09.
- Inputs reviewed:
  - `research/idea.md`: records the core visual evidence gap and the upgraded
    target story, learned predicate-aware verifier plus evidence-gated
    partial-label recovery.
  - `research/hypothesis.md`: revised by Hypothesis Agent to center on a learned
    or foundation-assisted predicate-aware relation evidence verifier before
    evidence-gated partial-label recovery.
  - `research/experiment_spec.md`: revised by Experiment Planner to add a
    pre-training `Predicate-Aware Relation Evidence Verifier Diagnostic Gate`.
  - `research/results.md`: records Qwen download timeout, BLIP-VQA two-prediction
    fallback, and the method-stage verifier gap assessment.
  - `research/review.md`: Reviewer Agent appended
    `Predicate-Aware Relation Evidence Verifier Gate Precheck`.
- Reviewer precheck:
  - Recommendation: `accept-to-continue-experiment-gate`.
  - Blocking issues: none.
  - Non-blocking implementation carry-forwards:
    - implementation spec must define the actual verifier architecture,
      objective, feature sources, and any capacity additions;
    - relation-breaking perturbations must monitor object preservation;
    - validation threshold records must be sufficient to reproduce gate
      decisions;
    - VLM/BLIP probes remain feasibility-only unless a later reviewed protocol
      supplies parseable scores, controls, and residual analyses.
- Research Lead decision:
  - Approve the revised experiment gate for a predicate-aware relation evidence
    verifier diagnostic.
  - The verifier diagnostic gate is mandatory before full PredCls matrix results
    may support a visual-evidence claim.
  - Full EG-PLR matrix execution remains downstream and not newly approved by
    this decision.
  - Coding Agent is not yet approved for new verifier implementation work; a
    revised implementation spec and review are required first.
  - If the verifier gate fails, later training may still test partial-label
    pipeline behavior, but it cannot support the claim that visual relation
    evidence filters missing predicates.
- Gate status:
  - `hypothesis_predicate_aware_verifier=approved`.
  - `experiment_gate_predicate_aware_verifier=approved`.
  - `verifier_diagnostic_gate=required_before_visual_claim`.
  - `implementation_spec_revision=required`.
  - `implementation_gate_for_new_verifier=not_approved`.
  - `claim_supporting_training=not_approved`.
  - `vlm_probe_relation_quality=not_established`.

## Predicate-Aware Verifier Diagnostic Implementation Gate

- Research Lead decision date: 2026-07-09.
- Inputs reviewed:
  - `research/implementation_spec.md`: revised draft for predicate-aware
    relation evidence verifier diagnostic implementation planning.
  - `research/experiment_spec.md`: approved verifier diagnostic gate and
    downstream full-matrix boundary.
  - `research/review.md`: Reviewer Agent appended
    `Predicate-Aware Verifier Implementation Spec Precheck`.
- Reviewer precheck:
  - Recommendation: `accept-to-continue-implementation-gate`.
  - Blocking issues: none.
  - Reviewer boundary:
    - only the verifier diagnostic artifact/checker/test slice is covered;
    - no full training;
    - no model-code verifier changes;
    - no dataloader or config changes;
    - no VLM-derived targets;
    - no claim-supporting EG-PLR execution.
- Research Lead decision:
  - Approve a narrow Coding Agent implementation gate for the predicate-aware
    verifier diagnostic slice only.
  - Activated write scope:
    - `tools/analysis/build_eg_plr_verifier_diagnostic_gate.py`;
    - `tools/analysis/check_eg_plr_verifier_diagnostic_gate.py`;
    - `tests/analysis/test_eg_plr_verifier_diagnostic_gate.py`.
  - Coding Agent may read existing EG-PLR analysis scripts, manifests, tests,
    and `outputs/q_vprs/eg_plr/*` artifacts for compatibility, but must not edit
    files outside the activated write scope.
  - The builder must preserve candidate identity with `image_id`,
    `relation_index`, `subject_id`, `object_id`, `observed_predicate`, and
    `candidate_predicate`.
  - The checker must reject stale diagnostic-only VLM/BLIP/Qwen outputs as
    verifier scores or training targets.
  - If no compatible relation-conditioned frozen feature source is available,
    the builder/checker must fail with a provenance error rather than inventing a
    new verifier or falling back to text/prior/global image scores.
  - Relation-breaking and wrong-box diagnostics must record
    `object_preservation_status` or an equivalent limitation flag.
  - Validation threshold outputs must contain enough aggregate scores, margins,
    counts, checksums, and threshold-selection metadata to reproduce pass/fail
    decisions without test feedback.
- Not approved:
  - edits to `src/`, `data/dataloaders/`, `configs/`, evaluator files, or
    training code;
  - new trainable verifier, adapter, projection, evidence head, depth/mask/pose
    input, or VLM scoring protocol;
  - partial-label target export changes;
  - full EG-PLR matrix execution;
  - benchmark, baseline reproduction, or visual-evidence claim support.
- Gate status:
  - `implementation_gate_predicate_aware_verifier_diagnostic=approved_narrow`.
  - `coding_agent_write_scope=verifier_diagnostic_gate_only`.
  - `model_code_changes=not_approved`.
  - `dataloader_config_changes=not_approved`.
  - `full_training_execution=not_approved`.
  - `claim_supporting_training=not_approved`.

## First-Principle AAAI Research Objective Reset

- Research Lead decision date: 2026-07-09.
- User correction:
  - The project should not optimize for a narrow implementation gate.
  - The goal is first-principle research that can produce publishable SGG
    results.
  - The active objective is to solve missing-predicate recovery by building a
    strong relation evidence representation/verifier, then using it for
    evidence-gated partial-label recovery.
- Evidence reviewed:
  - The original semantic-granule offline probe is superseded and must not be
    revived as the active method without a new user decision.
  - The current frozen-CLIP and VLM probe results are insufficient for a
    visual-evidence claim.
  - The latest implementation gate approves only a diagnostic
    artifact/checker/test slice; it does not approve or define the paper-level
    verifier.
- Decision:
  - Treat the narrow predicate-aware verifier diagnostic implementation gate as
    an engineering guardrail only.
  - Do not let the next Research Lead or Coding Agent interpret that narrow gate
    as the research strategy.
  - The active research strategy is:

    ```text
    predicate-aware relation evidence representation/verifier
    + evidence-gated partial-label recovery for VG SGG
    ```

  - The verifier must be defined from first principles:
    candidate predicate `q` queries subject/object/union/context/geometry or
    stronger relation tokens and outputs a relation-instance evidence score.
  - The method must empirically reject shortcut explanations from object-pair
    co-occurrence, predicate/text embedding similarity, frozen CLIP
    compatibility, candidate exposure, and VLM prompt answers.
  - Before claim-supporting full training, Stage A must refine the verifier
    mechanism and Stage B must pass relation-evidence diagnostics.
  - Coding Agent should not be resumed merely to implement the narrow checker
    if doing so displaces first-principle method design. It may be resumed only
    after an explicit Research Lead decision that the implementation supports
    the first-principle verifier route or after a direct user request.
- Active stage targets:
  - Stage A: method definition for a predicate-aware relation evidence verifier
    and reviewer/planner audit.
  - Stage B: verifier diagnostic showing factual greater than breaking,
    preserving stability, wrong-box/random-box/swapped-role sensitivity,
    negative-predicate sensitivity, and residual signal beyond prior/text/visual
    ablations.
  - Stage C: evidence-gated partial-label recovery only after Stage B passes.
  - Stage D: full PredCls matrix with observed-only, full, prior-only,
    text-only, visual-ablation, candidate-negative, and equal-capacity controls
    where applicable.
- Gate status:
  - `first_principle_aaai_goal=active`.
  - `narrow_checker_as_research_strategy=not_approved`.
  - `narrow_checker_as_engineering_guardrail=approved`.
  - `predicate_aware_relation_evidence_representation=required_core_method`.
  - `coding_agent_next_step=defer_until_method_design_or_explicit_user_request`.
  - `claim_supporting_training=not_approved_until_verifier_gate_passes`.

## Stage A Method Candidate: PARE-V

- Research Lead decision date: 2026-07-09.
- Inputs reviewed:
  - `research/idea.md`: first-principle paper objective and core visual evidence
    gap.
  - `research/hypothesis.md`: partial-label recovery hypothesis and verifier
    diagnostic requirements.
  - `research/experiment_spec.md`: existing verifier gate and controls.
  - Local EGTR/PE-Net code inspection: EGTR already has relation-pair hidden
    representations and partial-label loss plumbing; PE-Net exposes ROI and
    union-feature extraction that may be useful as a train-safe visual token
    source.
- Method candidate:
  - Adopt `PARE-V` as the current Stage A verifier design candidate.
  - `PARE-V` is a predicate-query relation evidence verifier over
    subject/object/union/context tokens and role-aware geometry.
  - It should be trained as positive-unlabeled plus counterfactual evidence
    learning:
    - observed `(relation instance, observed predicate)` is factual positive;
    - unobserved `(relation instance, candidate predicate)` is unlabeled, not a
      hard negative;
    - relation-breaking counterfactuals for the same observed predicate provide
      reliable lower-margin examples;
    - relation-preserving perturbations constrain score stability.
- Rationale:
  - This directly addresses the central false-negative issue: the verifier does
    not learn by assuming missing labels are negative.
  - It gives a more natural visual-evidence mechanism than CLIP/text margin
    learning, object-pair priors, or prompt answers.
  - Counterfactual evidence training creates verifier diagnostics that match the
    paper claim: relation evidence should disappear when the relation evidence
    is broken and remain stable when irrelevant visual factors change.
- Current gate status:
  - `pare_v_stage_a_method_candidate=drafted`.
  - `pare_v_as_claim_supporting_method=not_approved_until_review_and_diagnostics`.
  - `pare_v_model_code_implementation=not_approved`.
  - `pare_v_full_training=not_approved`.
  - `unobserved_predicates_as_verifier_hard_negatives=forbidden`.
- Required next review:
  - A reviewer or Research Lead review must audit whether PARE-V has enough
    novelty and feasibility versus PE-Net-style predicate prototypes,
    RA-SGG-style partial annotation, and ordinary relation classifiers.
  - The review must specifically check whether the counterfactual negatives
    preserve object identity, whether the verifier can avoid object-pair prior
    domination, and whether the planned controls are sufficient before Coding
    Agent implementation.
