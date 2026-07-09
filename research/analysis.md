# Analysis

## Linked Hypothesis and Results

- Hypothesis: `research/hypothesis.md`
- Results: `research/results.md`

## Evidence Summary

Current `research/results.md` contains:

- a preflight readiness record;
- a failed single-GPU Option C launch caused by device mapping/OOM;
- a failed legacy `--dist` DDP launch caused by process-group initialization
  order;
- an active Lightning-managed DDP observed-only run.

The failed single-GPU attempted run was:

- condition: `observed_only`
- seed: `13`
- status: `implementation_audit_failed_observed_only_oom`
- root cause recorded in `research/results.md`: `CUDA_VISIBLE_DEVICES=4`
  exposed an RTX 2080 Ti-sized process-local GPU instead of the intended A100,
  causing a CUDA out-of-memory failure before observed-only training
  completed.
- EC-PPL status: not launched.

The failed legacy DDP retry was:

- condition: `observed_only`
- seed: `13`
- status: `implementation_audit_failed_ddp_process_group_not_initialized`
- root cause recorded in `research/results.md`: `--dist` enabled the legacy
  dataloader `DistributedSampler` path before a default distributed process
  group existed.
- EC-PPL status: not launched.

The active Lightning-managed DDP run is:

- condition: `observed_only`
- seed: `13`
- status: `implementation_audit_observed_only_running`
- command shape: `CUDA_VISIBLE_DEVICES=0,1 ... --gpus 0 1`, without `--dist`.
- current evidence: the run crossed epoch `0`, produced intermediate
  checkpoint artifacts, and continues in epoch `1`.
- EC-PPL status: not started until observed-only completes successfully.

Available evidence is limited to readiness artifacts:

- `outputs/q_vprs/ecppl/artifact_collection.json`: `ok=true`.
- `outputs/q_vprs/ecppl/protocol_check.json`: `ok=true`.
- `outputs/q_vprs/ecppl/split_leakage_audit.json`: `ok=true`.
- `outputs/q_vprs/ecppl/run_plan.json`: non-executing plan with
  `claim_supporting_execution=false`.

These artifacts, failed launches, and the observed-only recovery run can show
partial provenance and execution progress, but they do not yet test the
hypothesis. A later methodology audit also found that the current EC-PPL
posterior/control artifacts are not methodologically ready for EC-PPL
execution: instance-level relation evidence is dropped before dataloader
injection, candidate selection is co-occurrence dominated, the text-only
control is global-prior based, and the posterior is deterministic rather than
learned/calibrated.

## Metric Interpretation

No completed metric-bearing comparison exists yet. The failed observed-only
launch printed partial console startup/sanity values, and the active
Lightning-managed DDP run is writing training metrics/checkpoints, but no
completed observed-only baseline, EC-PPL run, control run, or official PredCls
result table exists. There are no valid head/body/tail comparison metrics,
hidden-proxy ranking metrics, calibration metrics, or completed failure table
metrics to interpret as hypothesis evidence.

## Failure Mode Analysis

The first approved staged audit launch failed with CUDA OOM caused by device
mapping: the process used a 10.75 GiB RTX 2080 Ti instead of the intended A100.
The first DDP retry then failed because the legacy `--dist` sampler path ran
before process-group initialization. Both are execution failures, not
model-performance failures.

The Lightning-managed DDP run passed these two blockers but ended before the
approved 30-epoch observed-only audit completed. Its latest metrics reached
epoch `2` / step `21644`, while the recoverable Lightning checkpoint remains
at epoch `0` / global step `7215`. This is still an execution continuity
failure, not model-performance evidence.

The current EC-PPL artifact path has an additional methodology failure: the
relation-conditioned visual evidence is computed per `image_id + relation_index`
upstream but exported and injected using only object-category and observed
predicate keys downstream. This can mix visually conditioned posterior targets
across distinct relation instances.

## Long-Tail and Predicate Frequency Findings

No result-level long-tail finding exists yet. The only relevant pre-run note is
that the hidden-proxy manifest is diagnostic-only and val body+tail proxy rows
are below the pre-registered row-count gate for long-tail hidden-proxy
interpretation. This is a diagnostic limitation, not a model result.

## Alternative Explanations

- Not assessable without metrics.
- Potential confounders already registered for future analysis include
  checkpoint mismatch, capacity differences, training budget, data leakage,
  evaluator changes, object-pair prior dominance, and noisy pseudo-labels.

## Support Judgment

does not test hypothesis

Reason: `research/results.md` contains no completed metric-bearing
observed-only versus EC-PPL execution. Earlier launches failed before
completion, and the latest observed-only Lightning-managed DDP run ended
incomplete/interrupted before epoch 30. EC-PPL has not been reached. In
addition, the current EC-PPL artifacts are methodology-blocked and must not be
used to test EC-PPL until instance identity, candidate retrieval/text control,
and posterior calibration/terminology are corrected.

## Next Analysis Needed

- Recover or relaunch the observed-only Lightning-managed DDP audit with
  durable process supervision and explicit exit-code capture.
- Do not launch EC-PPL from the current partial-posterior artifacts. First
  revise the methodology/implementation contract so relation identity is
  preserved and posterior/candidate/text-control claims match the actual
  construction.
- After revised EC-PPL artifacts pass a new reviewer precheck and Research Lead
  gate, launch EC-PPL only if observed-only completes successfully under the
  staged-audit protocol.
- After metrics are recorded, compare each condition against the pre-registered
  minimum effect size and rejection criteria in `research/experiment_spec.md`.
- Analyze official PredCls metrics overall and by head/body/tail bands.
- Analyze hidden-proxy ranking and calibration diagnostics as diagnostic-only
  evidence, never as official VG ground truth.

## Methodology Alignment Audit: User Core Intent

The user's clarified core intent has two parts:

1. recover missing relation labels in a partial/multi-label learning direction;
2. use visual relation evidence in the spirit of CAGE-SGG's
   propose-then-verify design.

Current status: partially aligned, but not yet methodologically sufficient for
the final claim.

- Aligned part:
  - The revised infrastructure preserves relation-instance identity and can
    attach candidate-level soft supervision to unobserved predicates.
  - The P0/P1 coding slice makes semantic retrieval and text-only control
    auditable, rather than silently using object-pair/global frequency.
- Misaligned part:
  - If the paper is framed as embedding margin learning, it misses the user's
    actual problem: label recovery under incomplete VG annotations.
  - If the visual path remains a fixed CLIP score, it is only an evidence
    proxy, not the CAGE-style verification mechanism the method needs.
  - If candidates or scores are dominated by object-pair co-occurrence, the
    method risks becoming a prior system rather than visual relation recovery.

The next method version should therefore be judged by a stricter question:

```text
For an observed relation instance, can the method propose plausible missing
predicates, verify them with relation-conditioned visual evidence, and inject
them as soft multi-label supervision without turning unobserved labels into
hard negatives or co-occurrence priors?
```

First validation experiments should separate the two mechanisms:

- Label-recovery validation: candidate recall and hidden-positive proxy ranking
  for unobserved predicates, compared against object-pair prior, global prior,
  semantic-only, and model-logit-only controls.
- Visual-verification validation: factual candidate score versus
  relation-breaking and relation-preserving visual perturbations, with visual
  ablation and semantic-only controls.
- Training validation: observed-only versus evidence-guided partial-label
  recovery, candidate-negative, semantic-only, prior-only, visual-ablation, and
  no-counterfactual/no-PU ablations under the same PredCls protocol.

This reframing keeps PE-Net and RA-SGG comparisons cleaner: PE-Net primarily
changes predicate representation, RA-SGG retrieves pseudo labels, while the
target method changes unobserved-predicate supervision by verifying whether a
retrieved latent label is visually supported in the specific relation instance.
