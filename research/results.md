# Results

## Linked Experiment

`research/experiment_spec.md`

## Preflight Summary

- Run ID: `EC-PPL-PredCls-VG-001-preflight-2026-07-08`
- Status: `preflight_ready_no_training_run`
- Date recorded: `2026-07-08T20:44:59Z`
- Runner scope: pre-flight only. No training, validation, testing, benchmark
  evaluation, smoke evaluation, inference, or GPU workload was run.
- Current git HEAD: `edf3d9274d9500570f0c6d53d2ed8edcf768d185`
- Git/diff state summary at preflight: dirty worktree with `9` modified
  tracked entries and `45` untracked entries. `git diff --stat` for tracked
  files reported changes in `AGENTS.md`, EGTR/PENet method/model/metric files,
  dataloader code, and `tests/reproduction/test_penet_adapter.py`.
- Authoritative gate state: `research/decision.md` Implementation Progress
  Audit 11 permits an Experiment Runner preflight-only readiness record. It
  does not authorize claim-supporting training/evaluation without a device and
  resource decision.

## Environment

- Runtime environment reference: `research/runtime_environment.md`.
- Required command environment for future OpenSGG Python/PyTorch commands:
  `conda run -n hsg python3`.
- `hsg` record from `research/runtime_environment.md`: Python `3.10.8`,
  PyTorch `2.5.1+cu121`, PyTorch CUDA `12.1`, CUDA available, `7` CUDA
  devices.
- GPU policy reference: A100 devices are PyTorch/CUDA `0` and `1`
  corresponding to `nvidia-smi` `3` and `4`; RTX 2080 Ti devices are
  PyTorch/CUDA `2` through `6`.
- A100 policy: on weekdays 09:00-18:00, explicit user approval is required
  before launching A100 jobs, and the co-existence check must still pass.
  Weeknights/weekends may use A100s only after the recorded co-existence
  policy passes. Full training/evaluation requires user approval of the
  device/resource policy before launch.
- No device was selected and no A100 co-existence check was needed for this
  preflight record because no GPU workload was launched.

## Checkpoint Provenance

- Shared initialization identity in `outputs/q_vprs/ecppl/run_plan.json`:
  `outputs/pretrained/egtr/egtr_vg.tar.gz`.
- Archive exists locally: yes.
- Archive SHA256:
  `39e9f9ee9ff755ad4233f68a30333f8da756db3f2d95a236e3e1b5e142d5d2fe`.
- Reproduction manifest: `reproduction/baselines/egtr/checkpoint_manifest.md`.
- Extracted checkpoint path recorded in the manifest:
  `outputs/pretrained/egtr/egtr__pretrained_detr__SenseTime__deformable-detr__batch__32__epochs__150_50__lr__1e-05_0.0001__visual_genome__finetune__version_0/batch__64__epochs__50_25__lr__2e-07_2e-06_0.0002__visual_genome__finetune/version_0/checkpoints/epoch=03-validation_loss=1.71.ckpt`.
- Extracted checkpoint exists locally: yes.
- Extracted checkpoint SHA256:
  `8926640facecd2784160c221c048dd4209df7d623ceb3c9eda289a11cb1f84d5`.
- Provenance boundary: EGTR Visual Genome SGDet checkpoint candidate, shared
  initialization only. This is not official EGTR PredCls reproduction evidence.

## Artifact Readiness

- Artifact collection:
  `outputs/q_vprs/ecppl/artifact_collection.json`, `ok=true`; all required
  pre-run artifacts were present when inspected.
- Protocol check:
  `outputs/q_vprs/ecppl/protocol_check.json`, `ok=true`; warnings preserved:
  the plan is non-executing and cannot be claim evidence, and the
  equal-capacity control is recorded as not required because EC-PPL adds no
  trainable capacity.
- Split leakage audit:
  `outputs/q_vprs/ecppl/split_leakage_audit.json`, `ok=true`; candidate and
  posterior-training manifests use train rows, and the hidden-proxy manifest is
  diagnostic-only with train/val rows.
- Candidate coverage:
  `outputs/q_vprs/ecppl/candidate_coverage.json`; head/body/tail predicate
  coverage was recorded as `1.0` for each band.
- Hidden proxy status:
  `outputs/q_vprs/ecppl/hidden_proxy_manifest.json` is diagnostic-only and
  claim-ineligible. Val body+tail hidden-proxy rows were recorded in
  `research/decision.md` Audit 10 as `414`, below the pre-registered `500`
  row gate for long-tail hidden-proxy interpretation.

## Run Plan

- Run plan: `outputs/q_vprs/ecppl/run_plan.json`.
- Schema: `ecppl_predcls_run_plan_v1`.
- Experiment ID: `EC-PPL-PredCls-VG-001`.
- Task: `predcls`.
- Dataset: `VisualGenome`.
- Baseline label: `project_internal_predcls_baseline`.
- Plan evidence label: `implementation_audit`.
- Claim-supporting execution flag in plan: `false`.
- Seeds: `13`, `42`, `2026`.
- Max epochs: `30`.
- Early stop: patience `5`, starts after epoch `10`, selection metric
  `val_predcls_mR@100`, tie breakers `val_body_tail_mR@100` then `val_loss`.
- Conditions and configs:
  - `observed_only`:
    `configs/VisualGenome/EGTR_PredCls_ObservedOnly.py`
  - `ecppl`: `configs/VisualGenome/EGTR_PredCls_ECPPL.py`
  - `prior_only`: `configs/VisualGenome/EGTR_PredCls_ECPPLPriorOnly.py`
  - `text_only`: `configs/VisualGenome/EGTR_PredCls_ECPPLTextOnly.py`
  - `visual_ablation`:
    `configs/VisualGenome/EGTR_PredCls_ECPPLVisualAblated.py`
  - `candidate_negative`:
    `configs/VisualGenome/EGTR_PredCls_ECPPLCandidateNegative.py`
  - `equal_capacity_observed_only`:
    `configs/VisualGenome/EGTR_PredCls_EqualCapacityObservedOnly.py`

## Future Command Template

Do not execute without explicit user approval of the device/resource policy and
without re-checking current GPU availability.

```bash
RUN_DATE=$(date -u +%Y%m%d)
CONDITION=<observed_only|ecppl|prior_only|text_only|visual_ablation|candidate_negative|equal_capacity_observed_only>
CONFIG=<matching config path from outputs/q_vprs/ecppl/run_plan.json>
SEED=<13|42|2026>
CUDA_VISIBLE_ORDINALS=<approved PyTorch/CUDA ordinals after policy check>
LIGHTNING_GPU_ARGS=<0 for one visible GPU, or "0 1" for two visible GPUs>

CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_ORDINALS} \
conda run -n hsg python3 train.py \
  --method EGTR \
  --dataname VisualGenome \
  --config_file ${CONFIG} \
  --eval_mode predcls \
  --seed ${SEED} \
  --epoch 30 \
  --gpus ${LIGHTNING_GPU_ARGS} \
  --output_dir outputs \
  --ex_name ecppl_predcls_${CONDITION}_seed${SEED}_${RUN_DATE}
```

Device numbering note: `research/runtime_environment.md` records that PyTorch
CUDA indices differ from `nvidia-smi` indices. Because the training harness
normalizes a single `--gpus <id>` list to `devices=1`, single-card runs should
mask the approved PyTorch/CUDA ordinal with `CUDA_VISIBLE_DEVICES=<cuda
ordinal>` and then pass `--gpus 0` inside the process. For example, this
runtime maps PyTorch/CUDA ordinal `1` to physical `nvidia-smi` id `4`, so the
correct mask for that A100 is `CUDA_VISIBLE_DEVICES=1`, not
`CUDA_VISIBLE_DEVICES=4`. For future multi-GPU DDP, set
`CUDA_VISIBLE_DEVICES` to the approved PyTorch/CUDA ordinals, pass visible
local ids to `--gpus`, and add `--dist` only after the selected devices and
A100 co-existence policy are approved and recorded.

Intended output/log directory pattern:

```text
outputs/runs/ecppl_predcls_<condition>_seed<seed>_<YYYYMMDD>*/
```

Required future per-run artifacts remain: raw train/eval logs, checkpoint
selection/load report, official PredCls metric JSON, per-predicate CSV,
head/body/tail metric JSON, candidate coverage JSON, hidden-proxy ranking
diagnostics, posterior calibration JSON, and a failure/deviation table.

## Metrics

No metrics exist yet. No train, validation, test, benchmark, smoke, or
inference result was produced for this record.

| Condition | Seed | Config | Checkpoint | Split | Evaluator | Metric | Value | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| N/A | N/A | N/A | N/A | N/A | N/A | no_metrics_preflight_only | N/A | N/A |

## Claim Boundary

This `results.md` entry is a preflight readiness record only. It cannot support
or reject the EC-PPL hypothesis, cannot establish benchmark performance, cannot
claim official EGTR PredCls reproduction, and cannot be used as Visual Genome
PredCls baseline evidence. No conclusion can be drawn from `research/results.md`
until approved full training/evaluation produces checkpoint-backed metrics
under the pre-registered protocol.

Full training/evaluation remains blocked on explicit user approval of the
device/resource policy, including the A100 weekday 09:00-18:00 approval rule,
co-existence checks, selected device IDs, and output/log budget.

Pending approval options are recorded in `research/decision.md` under
`Experiment Execution Approval Packet`: no execution, pipeline-smoke-only,
staged implementation audit, or the full claim-supporting matrix. No option has
been approved or launched in this `results.md` record.

## Failures or Deviations

- Preflight record only: no execution occurred before the Option C staged audit
  section below.
- The workspace was dirty at preflight time; this is recorded for provenance
  and does not imply any result.

## Implementation Audit Runs

### Option C Staged Audit: 2026-07-09

- Status: `implementation_audit_failed_observed_only_oom`
- Approval source: `research/decision.md`, section
  `Experiment Execution Approval: Option C`.
- Approved label: `implementation_audit` only.
- Conditions approved, in order: `observed_only`, then `ecppl`.
- Seed: `13`.
- Epoch CLI budget: `--epoch 30`.
- Device policy approved by user: physical `nvidia-smi` id `4` only, command
  mask `CUDA_VISIBLE_DEVICES=4`, process-local `--gpus 0`.
- Claim boundary: this staged audit is not claim-supporting evidence. It
  cannot support, weakly support, or reject the EC-PPL hypothesis by itself.
  No benchmark, reproduction, or full-matrix result claim is made.
- Git HEAD at launch: `3c2396973ae7a9836f19ba2390d7fc54ba2745e9`.
- Git state at launch: dirty worktree on
  `features-codex/penet-official-sgdet-parity`, behind origin by `3`, with
  tracked changes and untracked research/config/tool/test files already
  present.

#### Pre-Launch Co-Existence Check

Command:

```bash
nvidia-smi --query-gpu=index,utilization.gpu,memory.used,memory.total --format=csv,noheader | grep -E "^3,|^4,"
```

UTC time: `2026-07-09T00:50:49Z`.

```text
3, 68 %, 11633 MiB, 40960 MiB
4, 0 %, 423 MiB, 40960 MiB
```

Decision: physical A100 id `4` passed the free-VRAM policy at pre-launch; only
id `4` was used in the approved command mask.

#### Observed-Only

- Condition: `observed_only`.
- Status: `failed`.
- Failure label: `implementation_audit_failed_oom`.
- Start UTC: `2026-07-09T00:51:01Z`.
- End UTC: `2026-07-09T00:52:34Z`.
- Exit code: `1`.
- Config: `configs/VisualGenome/EGTR_PredCls_ObservedOnly.py`.
- Output directory:
  `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_audit_20260709`.
- Persisted artifacts:
  - `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_audit_20260709/run.log`
  - `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_audit_20260709/metadata.json`
  - `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_audit_20260709/config/config.json`
  - `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_audit_20260709/config/args.json`
  - `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_audit_20260709/lightning/hparams.yaml`
  - `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_audit_20260709/lightning/metrics.csv`
- `metrics.csv` content status: only learning-rate row at step `0`; no
  persisted official PredCls result table.
- Checkpoint provenance from run config:
  - `egtr_pretrained_path`: `outputs/pretrained/egtr/egtr_vg.tar.gz`
  - `shared_checkpoint_path`: `outputs/pretrained/egtr/egtr_vg.tar.gz`
  - `shared_checkpoint_sha256`:
    `39e9f9ee9ff755ad4233f68a30333f8da756db3f2d95a236e3e1b5e142d5d2fe`
  - `ckpt_path`: `None`
  - Provenance boundary: EGTR VG SGDet checkpoint archive used as shared
    initialization candidate only, not official EGTR PredCls reproduction.

Command run:

```bash
CUDA_VISIBLE_DEVICES=4 conda run -n hsg python3 train.py --method EGTR --dataname VisualGenome --config_file configs/VisualGenome/EGTR_PredCls_ObservedOnly.py --eval_mode predcls --seed 13 --epoch 30 --gpus 0 --output_dir outputs --ex_name ecppl_predcls_observed_only_seed13_audit_20260709
```

Post-launch A100 checks:

- `2026-07-09T00:51:08Z`:

```text
3, 70 %, 11633 MiB, 40960 MiB
4, 0 %, 423 MiB, 40960 MiB
```

- `2026-07-09T00:51:50Z`:

```text
3, 91 %, 11633 MiB, 40960 MiB
4, 0 %, 423 MiB, 40960 MiB
```

- `2026-07-09T00:52:30Z`:

```text
3, 93 %, 11633 MiB, 40960 MiB
4, 0 %, 423 MiB, 40960 MiB
```

Post-failure A100 check:

- `2026-07-09T00:52:59Z`:

```text
3, 90 %, 11633 MiB, 40960 MiB
4, 0 %, 423 MiB, 40960 MiB
```

Failure summary:

- The process loaded configs/data, built/loaded the EGTR custom CUDA extension,
  initialized Lightning with `LOCAL_RANK: 0 - CUDA_VISIBLE_DEVICES: [4]`, and
  failed during the first training optimization step.
- Traceback failure:
  `torch.OutOfMemoryError: CUDA out of memory. Tried to allocate 436.00 MiB.`
- The traceback reported `GPU 0 has a total capacity of 10.75 GiB`, with
  `359.56 MiB` free and another process using `10.24 GiB`. This indicates the
  executed `CUDA_VISIBLE_DEVICES=4` command exposed an RTX 2080 Ti-sized
  process-local GPU, not the intended 40 GB A100, under the container's CUDA
  device ordering.
- Because observed-only failed, the approved stop condition fired and EC-PPL
  was not launched.

Console-only startup/sanity metrics printed before the OOM, recorded strictly
as partial implementation-audit console output:

| Condition | Seed | Source | Metric | Value |
| --- | ---: | --- | --- | ---: |
| observed_only | 13 | console startup/sanity output | predcls_R@10 | 0.4296 |
| observed_only | 13 | console startup/sanity output | predcls_R@20 | 0.4379 |
| observed_only | 13 | console startup/sanity output | predcls_R@50 | 0.4379 |
| observed_only | 13 | console startup/sanity output | predcls_R@100 | 0.4379 |
| observed_only | 13 | console startup/sanity output | predcls_mR@10 | 0.3524 |
| observed_only | 13 | console startup/sanity output | predcls_mR@20 | 0.3613 |
| observed_only | 13 | console startup/sanity output | predcls_mR@50 | 0.3613 |
| observed_only | 13 | console startup/sanity output | predcls_mR@100 | 0.3613 |
| observed_only | 13 | console startup/sanity output | val_loss | 1.727 |

These console values are not claim-supporting metrics, are not a completed
observed-only baseline, and cannot be used to compare against EC-PPL.

#### EC-PPL

- Condition: `ecppl`.
- Status: `not_run_observed_only_failed`.
- Command not launched:

```bash
CUDA_VISIBLE_DEVICES=4 conda run -n hsg python3 train.py --method EGTR --dataname VisualGenome --config_file configs/VisualGenome/EGTR_PredCls_ECPPL.py --eval_mode predcls --seed 13 --epoch 30 --gpus 0 --output_dir outputs --ex_name ecppl_predcls_ecppl_seed13_audit_20260709
```

- Output directory: none found for
  `ecppl_predcls_ecppl_seed13_audit_20260709`.

#### Audit Conclusion Boundary

This staged audit reached only the observed-only launch and failed before
completing the observed-only run. EC-PPL was not reached. No full
implementation-audit pair, no full seed, no control matrix, and no
claim-supporting result exists. The current evidence is a recorded execution
failure and device-mapping/OOM issue only.

#### Device Mapping Diagnosis

After the failure, Research Lead ran read-only torch device probes with single
`CUDA_VISIBLE_DEVICES` values. The probes showed:

| `CUDA_VISIBLE_DEVICES` | Process-local GPU 0 | Capacity |
| --- | --- | ---: |
| `0` | NVIDIA A100-PCIE-40GB | 39.38 GiB |
| `1` | NVIDIA A100-PCIE-40GB | 39.38 GiB |
| `2` | NVIDIA GeForce RTX 2080 Ti | 10.75 GiB |
| `3` | NVIDIA GeForce RTX 2080 Ti | 10.75 GiB |
| `4` | NVIDIA GeForce RTX 2080 Ti | 10.75 GiB |
| `5` | NVIDIA GeForce RTX 2080 Ti | 10.75 GiB |
| `6` | NVIDIA GeForce RTX 2080 Ti | 10.75 GiB |

This confirms that `CUDA_VISIBLE_DEVICES` uses the runtime PyTorch/CUDA ordinal
mapping, not the physical `nvidia-smi` id mapping. According to
`research/runtime_environment.md`, the intended physical A100 `nvidia-smi` id
`4` corresponds to PyTorch/CUDA ordinal `1`. A retry on that approved physical
device should therefore use `CUDA_VISIBLE_DEVICES=1 --gpus 0`, after a fresh
co-existence check and explicit user approval.

### Option C DDP Retry: 2026-07-09

- Status: `implementation_audit_failed_observed_only_ddp_process_group`
- Approval source: `research/decision.md`, section
  `Experiment Execution Approval: Option C DDP Retry`.
- Approved label: `implementation_audit` only.
- Conditions approved, in order: `observed_only`, then `ecppl` only if
  observed-only completes successfully.
- Seed: `13`.
- Epoch CLI budget: `--epoch 30`.
- Device policy approved by user: dual A100 DDP using PyTorch/CUDA ordinals
  `0,1`, corresponding to physical `nvidia-smi` ids `3,4`; command mask
  `CUDA_VISIBLE_DEVICES=0,1`, in-process `--gpus 0 1 --dist`.
- Claim boundary: this DDP retry is not claim-supporting evidence. It cannot
  support, weakly support, or reject the EC-PPL hypothesis by itself. No
  benchmark, reproduction, or full-matrix result claim is made.
- Git HEAD at launch: `3c2396973ae7a9836f19ba2390d7fc54ba2745e9`.
- Git state at launch: dirty worktree on
  `features-codex/penet-official-sgdet-parity`, behind origin by `3`, with
  tracked changes and untracked research/config/tool/test files already
  present.

#### DDP Retry Pre-Launch Checks

UTC time and A100 co-existence command:

```bash
nvidia-smi --query-gpu=index,name,utilization.gpu,memory.used,memory.total --format=csv,noheader | grep -E '^(3|4),'
```

UTC time: `2026-07-09T01:12:51Z`.

```text
3, NVIDIA A100-PCIE-40GB, 89 %, 11613 MiB, 40960 MiB
4, NVIDIA A100-PCIE-40GB, 0 %, 423 MiB, 40960 MiB
```

Free VRAM: id `3` had `29347 MiB` free; id `4` had `40537 MiB` free. Both
passed the explicit `>=25GB` resource guardrail.

PyTorch visibility command:

```bash
CUDA_VISIBLE_DEVICES=0,1 conda run -n hsg python3 -c "import torch; print(torch.cuda.device_count()); [print(i, torch.cuda.get_device_name(i), round(torch.cuda.get_device_properties(i).total_memory/1024**3, 2)) for i in range(torch.cuda.device_count())]"
```

Output:

```text
2
0 NVIDIA A100-PCIE-40GB 39.38
1 NVIDIA A100-PCIE-40GB 39.38
```

Decision: resources and PyTorch visibility passed, so the approved observed-only
DDP audit command was launched.

#### Observed-Only DDP Retry

- Condition: `observed_only`.
- Status: `failed`.
- Failure label: `implementation_audit_failed_ddp_process_group_not_initialized`.
- Start UTC: `2026-07-09T01:13:10Z`.
- End UTC: `2026-07-09T01:13:28Z`.
- Exit code: `1`.
- Config: `configs/VisualGenome/EGTR_PredCls_ObservedOnly.py`.
- Output directory:
  `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_ddp_audit_20260709`.
- Persisted artifacts:
  - `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_ddp_audit_20260709/metadata.json`
- Log path: no `run.log` was created before failure.
- Metrics artifacts: none.
- Metadata confirms:
  - `gpu_count`: `2`
  - `gpu_names`: `["NVIDIA A100-PCIE-40GB", "NVIDIA A100-PCIE-40GB"]`
  - `torch_version`: `2.5.1+cu121`
  - `python_version`: `3.10.8`
  - `git_dirty`: `true`

Command run:

```bash
CUDA_VISIBLE_DEVICES=0,1 conda run -n hsg python3 train.py \
  --method EGTR \
  --dataname VisualGenome \
  --config_file configs/VisualGenome/EGTR_PredCls_ObservedOnly.py \
  --eval_mode predcls \
  --seed 13 \
  --epoch 30 \
  --gpus 0 1 \
  --dist \
  --output_dir outputs \
  --ex_name ecppl_predcls_observed_only_seed13_ddp_audit_20260709
```

Post-launch A100 check within two minutes:

- `2026-07-09T01:13:17Z`:

```text
3, NVIDIA A100-PCIE-40GB, 85 %, 11613 MiB, 40960 MiB
4, NVIDIA A100-PCIE-40GB, 0 %, 423 MiB, 40960 MiB
```

Post-failure A100 check:

- `2026-07-09T01:13:47Z`:

```text
3, NVIDIA A100-PCIE-40GB, 80 %, 11613 MiB, 40960 MiB
4, NVIDIA A100-PCIE-40GB, 0 %, 423 MiB, 40960 MiB
```

Failure summary:

- The process loaded the config and Visual Genome annotations, then failed
  while creating the train dataloader with `DistributedSampler(dataset_train)`.
- Traceback failure:
  `ValueError: Default process group has not been initialized, please make sure to call init_process_group.`
- Error location:
  `torch.utils.data.distributed.DistributedSampler.__init__` called
  `dist.get_world_size()` before the default distributed process group existed.
- This is a DDP initialization/order failure before training, not an EC-PPL
  method result and not evidence for or against the hypothesis.
- Because observed-only failed, the approved stop condition fired and EC-PPL
  was not launched.

#### EC-PPL DDP Retry

- Condition: `ecppl`.
- Status: `not_run_observed_only_failed`.
- Command not launched:

```bash
CUDA_VISIBLE_DEVICES=0,1 conda run -n hsg python3 train.py \
  --method EGTR \
  --dataname VisualGenome \
  --config_file configs/VisualGenome/EGTR_PredCls_ECPPL.py \
  --eval_mode predcls \
  --seed 13 \
  --epoch 30 \
  --gpus 0 1 \
  --dist \
  --output_dir outputs \
  --ex_name ecppl_predcls_ecppl_seed13_ddp_audit_20260709
```

- Output directory: none found for
  `ecppl_predcls_ecppl_seed13_ddp_audit_20260709`.

#### DDP Retry Boundary

This retry successfully verified that `CUDA_VISIBLE_DEVICES=0,1` exposes two
A100 GPUs, but the observed-only DDP run failed before training because the
default process group was not initialized before `DistributedSampler` creation.
No observed-only completion, no EC-PPL launch, no metrics, no completed
implementation-audit pair, and no claim-supporting evidence exists from this
retry.

### Option C Lightning-Managed DDP Retry: 2026-07-09

- Status: `implementation_audit_observed_only_incomplete_interrupted`.
- Approval source: `research/decision.md`, section
  `Experiment Execution Approval: Option C Lightning-Managed DDP Retry`.
- Rationale:
  - The prior DDP retry failed because the legacy `--dist` dataloader sampler
    switch created `DistributedSampler` before a default process group existed.
  - This retry omits `--dist` and relies on Lightning-managed DDP through
    `--gpus 0 1`.
- Claim boundary:
  - This is an incomplete implementation-audit execution record only.
  - It is not a completed observed-only run, not an EC-PPL run, not a
    reproduction, and not claim-supporting evidence.
  - Partial metrics below cannot support or reject the hypothesis.

Pre-launch A100 co-existence check:

- `2026-07-09T01:19:02Z`:

```text
3, NVIDIA A100-PCIE-40GB, 0 %, 423 MiB, 40960 MiB
4, NVIDIA A100-PCIE-40GB, 0 %, 423 MiB, 40960 MiB
```

PyTorch visibility check:

```text
2
0 NVIDIA A100-PCIE-40GB 39.38
1 NVIDIA A100-PCIE-40GB 39.38
```

#### Observed-Only Lightning-Managed DDP

- Condition: `observed_only`.
- Start UTC: `2026-07-09T01:19:27Z` output directory creation time.
- End UTC: unknown; process absent by `2026-07-09T08:22:10Z`.
- Exit code: unavailable because the supervising unified exec session was
  interrupted and no wrapper stdout with `EXIT_CODE` was recoverable.
- Final status: `incomplete_interrupted_before_epoch_30`.
- Config: `configs/VisualGenome/EGTR_PredCls_ObservedOnly.py`.
- Output directory:
  `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_audit_20260709`.
- Log path:
  `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_audit_20260709/run.log`.
- Command:

```bash
CUDA_VISIBLE_DEVICES=0,1 conda run -n hsg python3 train.py \
  --method EGTR \
  --dataname VisualGenome \
  --config_file configs/VisualGenome/EGTR_PredCls_ObservedOnly.py \
  --eval_mode predcls \
  --seed 13 \
  --epoch 30 \
  --gpus 0 1 \
  --output_dir outputs \
  --ex_name ecppl_predcls_observed_only_seed13_lightning_ddp_audit_20260709
```

Post-launch A100 check within two minutes:

- `2026-07-09T01:19:27Z`:

```text
3, NVIDIA A100-PCIE-40GB, 0 %, 423 MiB, 40960 MiB
4, NVIDIA A100-PCIE-40GB, 0 %, 423 MiB, 40960 MiB
```

- Startup evidence:
  - `metadata.json` records `gpu_count: 2` and two
    `NVIDIA A100-PCIE-40GB` devices.
  - `run.log` records `GPU 0,1: NVIDIA A100-PCIE-40GB` and `gpus: [0, 1]`.
  - `metrics.csv` is actively growing with training-step metrics.
  - `src/exp.py` resolves multi-device GPU training to
    `ddp_find_unused_parameters_true`; the saved config records legacy
    `distributed: false`, consistent with omitting `--dist`.
- Live status snapshots:
  - `2026-07-09T01:36:59Z`: A100 id `3` at `38642/40960 MiB`,
    A100 id `4` at `24723/40960 MiB`, metrics reached step `1020`.
  - `2026-07-09T01:52:35Z`: A100 id `3` at `38642/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`, metrics reached step `2016`.
  - `2026-07-09T02:03:08Z`: A100 id `3` at `38642/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`, metrics reached step `2654`.
  - `2026-07-09T03:20:30Z`: A100 id `3` at `38722/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`, metrics reached epoch `0`, step
    `7214`.
  - `2026-07-09T04:01:49Z`: A100 id `3` at `38722/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`, metrics reached epoch `1`, step
    `7568`, confirming the run crossed the first epoch boundary.
  - `2026-07-09T05:02:44Z`: A100 id `3` at `38722/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`, metrics reached epoch `1`, step
    `11426`.
  - `2026-07-09T05:05:07Z`: A100 id `3` at `38722/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`, metrics reached epoch `1`, step
    `11573`; `metrics.csv` continued growing.
  - `2026-07-09T05:35:45Z`: A100 id `3` at `38722/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`, metrics reached epoch `1`, step
    `13517`; `last.ckpt` still corresponded to epoch `0`.
  - `2026-07-09T05:56:21Z`: A100 id `3` at `38722/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`, metrics reached epoch `1`, step
    `14429`; checkpoint artifacts had not yet refreshed beyond epoch `0`.
  - `2026-07-09T06:16:54Z`: A100 id `3` at `38722/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`; metrics remained at epoch `1`, step
    `14429`, consistent with epoch-end validation/checkpointing still in
    progress.
  - `2026-07-09T06:48:09Z`: A100 id `3` at `27513/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`, both at roughly full utilization;
    metrics reached epoch `2`, step `15878`.
  - `2026-07-09T06:49:46Z`: A100 id `3` at `27513/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`, both at full utilization; metrics
    reached epoch `2`, step `15999`.
  - `2026-07-09T07:27:01Z`: A100 id `3` at `27513/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`; metrics reached epoch `2`, step
    `19264`. No EC-PPL Lightning-managed DDP output directory was present.
  - `2026-07-09T07:57:48Z`: A100 id `3` at `27515/40960 MiB`,
    A100 id `4` at `26965/40960 MiB`; metrics reached epoch `2`, step
    `21644`. No EC-PPL Lightning-managed DDP output directory was present.
  - `2026-07-09T08:22:10Z`: no matching train process remained; A100 ids `3`
    and `4` were both idle at `423/40960 MiB`.
- Intermediate artifacts:
  - `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_audit_20260709/checkpoints/best-epoch=00-val_loss=1.728.ckpt`
  - `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_audit_20260709/checkpoints/last.ckpt`
  - `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_audit_20260709/checkpoints/best.ckpt`
- Intermediate implementation-audit metrics only:
  - Validation rows present: `2`.
  - Last validation row: epoch `1`, step `14429`,
    `val_loss=1.8269001245498657`,
    `predcls_R@100=0.3889802396297455`,
    `predcls_mR@100=0.26157137751579285`.
  - Last training row: epoch `2`, step `21644`,
    `train_loss_step=1.998816728591919`.
- Current interpretation:
  - The run has passed the previous DDP process-group initialization blocker.
  - It reached epoch `2` but did not complete the approved 30-epoch
    observed-only audit.
  - There is no completed observed-only status and no completed paired EC-PPL
    audit metric.
  - Because observed-only did not complete successfully, EC-PPL was not
    launched under this approval.

#### EC-PPL Lightning-Managed DDP

- Condition: `ecppl`.
- Status: `not_run_methodology_blocked`.
- Boundary:
  - Do not launch EC-PPL until observed-only completes successfully and the
    EC-PPL methodology consistency block is resolved.
  - Current EC-PPL/control posterior artifacts are blocked by
    `outputs/q_vprs/ecppl/methodology_consistency_audit.json`.
  - `outputs/q_vprs/ecppl/protocol_check.json` and
    `outputs/q_vprs/ecppl/artifact_collection.json` have been marked
    `ok=false` by Research Lead override because the previous checks did not
    cover instance identity preservation or posterior/candidate/text-control
    semantics.

#### Observed-Only Recovery Lightning-Managed DDP

- Condition: `observed_only`.
- Status: `implementation_audit_observed_only_recovery_running`.
- Launch UTC: `2026-07-09T08:34:28Z` from output directory creation time.
- Reason:
  - The previous observed-only DDP audit ended incomplete/interrupted before
    epoch `30`.
  - Recoverable checkpoints from that run all record epoch `0` / global step
    `7215`, so the recovery resumes from that point rather than from the last
    uncheckpointed epoch `2` training row.
- Command shape:

```bash
CUDA_VISIBLE_DEVICES=0,1 PYTHONUNBUFFERED=1 \
  conda run --no-capture-output -n hsg python3 train.py \
    --method EGTR \
    --dataname VisualGenome \
    --config_file configs/VisualGenome/EGTR_PredCls_ObservedOnly.py \
    --eval_mode predcls \
    --seed 13 \
    --epoch 30 \
    --gpus 0 1 \
    --ckpt_path outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_audit_20260709/checkpoints/last.ckpt \
    --output_dir outputs \
    --ex_name ecppl_predcls_observed_only_seed13_lightning_ddp_resume_epoch0_audit_20260709
```

- Durable supervision files:
  - PID file:
    `outputs/launch_logs/ecppl_predcls_observed_only_seed13_lightning_ddp_resume_epoch0_audit_20260709.pid`.
  - stdout/stderr log:
    `outputs/launch_logs/ecppl_predcls_observed_only_seed13_lightning_ddp_resume_epoch0_audit_20260709.stdout.log`.
  - launcher log:
    `outputs/launch_logs/ecppl_predcls_observed_only_seed13_lightning_ddp_resume_epoch0_audit_20260709.launcher.log`.
  - exit-code file, created only after process exit:
    `outputs/launch_logs/ecppl_predcls_observed_only_seed13_lightning_ddp_resume_epoch0_audit_20260709.exit`.
- Output directory:
  `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_resume_epoch0_audit_20260709`.
- Startup evidence:
  - `CUDA_VISIBLE_DEVICES=0,1` exposed two process-local
    `NVIDIA A100-PCIE-40GB` devices.
  - stdout records `Initializing distributed: GLOBAL_RANK: 0, MEMBER: 1/2`.
  - stdout records `Restored all states from the checkpoint at
    outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_audit_20260709/checkpoints/last.ckpt`.
- First health snapshot:
  - UTC: `2026-07-09T08:38:05Z`.
  - Physical A100 id `3`: `27451/40960 MiB`, `48%` utilization.
  - Physical A100 id `4`: `23941/40960 MiB`, `81%` utilization.
  - `metrics.csv` reached epoch `1` / step `7444`.
  - No exit-code file existed at the snapshot time.
- Second health snapshot:
  - UTC: `2026-07-09T08:47:29Z`.
  - Physical A100 id `3`: `27451/40960 MiB`, `100%` utilization.
  - Physical A100 id `4`: `24723/40960 MiB`, `100%` utilization.
  - `metrics.csv` reached epoch `1` / step `8130`.
  - No exit-code file existed at the snapshot time.
- Third health snapshot:
  - UTC: `2026-07-09T08:50:45Z`.
  - Physical A100 id `3`: `27451/40960 MiB`, `81%` utilization.
  - Physical A100 id `4`: `25523/40960 MiB`, `84%` utilization.
  - `metrics.csv` reached epoch `1` / step `8361`.
  - No exit-code file existed at the snapshot time.
- Fourth health snapshot:
  - UTC: `2026-07-09T09:18:22Z`.
  - Physical A100 id `3`: `27451/40960 MiB`, `64%` utilization.
  - Physical A100 id `4`: `26865/40960 MiB`, `84%` utilization.
  - `metrics.csv` reached epoch `1` / step `10793`.
  - No exit-code file existed at the snapshot time.
- Fifth health snapshot:
  - UTC: `2026-07-09T09:21:50Z`.
  - Physical A100 id `3`: `27451/40960 MiB`, `62%` utilization.
  - Physical A100 id `4`: `26865/40960 MiB`, `80%` utilization.
  - `metrics.csv` reached epoch `1` / step `11114`.
  - No exit-code file existed at the snapshot time.
- Sixth health snapshot:
  - UTC: `2026-07-09T09:32:44Z`.
  - Physical A100 id `3`: `27451/40960 MiB`, `80%` utilization.
  - Physical A100 id `4`: `26865/40960 MiB`, `79%` utilization.
  - `metrics.csv` reached epoch `1` / step `12076`.
  - No exit-code file existed at the snapshot time.
- Claim boundary:
  - This recovery remains `implementation_audit`.
  - EC-PPL remains gated until this observed-only recovery completes
    successfully.
  - No hypothesis support, weakening, or rejection may be inferred from the
    recovery startup or intermediate metrics.

## EG-PLR V2 Artifact Readiness Audit

- Date: 2026-07-09.
- Status: `artifact_protocol_ready`, not training/evaluation evidence.
- Artifact root: `outputs/q_vprs/eg_plr/`.
- Generated train candidate rows: `1,578,210`.
- Generated visual evidence rows: `1,578,210`.
- Generated partial-label rows per condition: `1,578,210`.
- Conditions with partial-label artifacts:
  - `eg_plr`
  - `candidate_negative`
  - `prior_only`
  - `text_only`
  - `visual_ablation`
- Hidden proxy diagnostic rows: `37,140`; diagnostic-only, not GT/evaluator
  input.
- Artifact collection:
  - Path: `outputs/q_vprs/eg_plr/artifact_collection.json`.
  - `ok=true`.
- Protocol check:
  - Path: `outputs/q_vprs/eg_plr/protocol_check.json`.
  - `ok=true`.
- Candidate identity checksum shared by candidate, visual, full partial-label,
  and control partial-label manifests:
  `585414530f5fd0f891f318e8e1c9f6aab9b5aa84967020729e9b7634b762ac57`.
- Full EG-PLR target policy:
  `soft_target=e_vr; negative_weight=1-e_vr`.
- Evidence-score sanity:
  - `soft_target` min: `0.35933759808540344`.
  - `soft_target` max: `0.5383318588137627`.
  - `soft_target` mean: `0.44417295704381454`.
  - Mean absolute delta from text-only: `0.5520973884187459`.
  - Mean absolute delta from prior-only: `0.4192834339401562`.
- Claim boundary:
  - This does not test the hypothesis.
  - This does not support, weaken, or reject the EG-PLR performance claim.
  - No SGG metric, baseline result, mR/R gain, reproduction claim, or official
    benchmark claim follows from this artifact-readiness audit.
  - Experiment Runner remains blocked until checkpoint/load diagnostics and a
    separate run approval are recorded.

## EG-PLR V2 Checkpoint Load Diagnostics

- Date: 2026-07-09.
- Status: `checkpoint_load_diagnostics_passed`, not training/evaluation
  evidence.
- Diagnostic artifact:
  `outputs/q_vprs/eg_plr/checkpoint_load_diagnostics.json`.
- Archive SHA256 verified:
  `39e9f9ee9ff755ad4233f68a30333f8da756db3f2d95a236e3e1b5e142d5d2fe`.
- Resolved checkpoint SHA256 verified:
  `8926640facecd2784160c221c048dd4209df7d623ceb3c9eda289a11cb1f84d5`.
- CPU-only EGTR load smoke passed with `missing=0`, `unexpected=0`.
- `rel_dist` shape `[50]`, sum-abs `1.0`; `triplet_dist` shape
  `[151,151,50]`, sum-abs `13485808.0`.
- Six condition configs share the same checkpoint SHA and compatible
  partial-label weighting flags.
- Claim boundary:
  - This does not test the hypothesis.
  - This does not support performance claims.
  - This is not official EGTR PredCls reproduction evidence.
- Runner status:
  `blocked_by_active_gpu_jobs_and_pending_run_approval`.

## EG-PLR V2 Run-Gate Resource Snapshot

- Snapshot UTC: 2026-07-09T12:15:07Z.
- Purpose: resource/gate audit only; no EG-PLR training or evaluation was
  launched.
- A100 co-existence check:
  - Physical A100 id `3`: `28002/40960 MiB`, `100%` utilization.
  - Physical A100 id `4`: `26865/40960 MiB`, `100%` utilization.
  - Both A100s fail the recorded free-VRAM threshold of at least `25 GB`.
- Active blocking jobs:
  - Observed-only EGTR PredCls audit:
    `ecppl_predcls_observed_only_seed13_lightning_ddp_resume_epoch0_audit_20260709`.
  - PENet SGDet evaluation:
    `PENet_pr84base_official_sgdet_full_vg_no_overlap_union_relu`.
- Observed-only audit status:
  - Metrics path:
    `outputs/runs/egtr/2026-07-09_ecppl_predcls_observed_only_seed13_lightning_ddp_resume_epoch0_audit_20260709/lightning/metrics.csv`.
  - Latest inspected training row was around epoch `2`, step `19661`.
  - Checkpoints present: `best-epoch=01-val_loss=1.924.ckpt` and
    `last.ckpt`.
  - Exit-code file absent at snapshot time.
- Gate status:
  - `eg_plr_v2_artifacts_protocol_checkpoint=ready`.
  - `eg_plr_v2_training_launch=blocked_by_resource_policy_and_pending_run_approval`.
  - `claim_supporting_training=not_started`.

## EG-PLR V2 Run-Gate Protocol Recheck

- Recheck UTC: 2026-07-09T12:17:14Z.
- Scope: non-training protocol and launch-shape audit.
- Commands:
  - `conda run -n hsg python3 tools/analysis/collect_eg_plr_artifact_manifest.py --root outputs/q_vprs/eg_plr`
  - `conda run -n hsg python3 tools/analysis/check_eg_plr_protocol.py --run-plan outputs/q_vprs/eg_plr/run_plan.json`
- Results:
  - Artifact collection: `ok=true`.
  - Protocol check: `ok=true`, failures `[]`.
  - Run plan schema: `eg_plr_predcls_run_plan_v1`.
  - Experiment ID: `EG-PLR-PredCls-VG-001`.
  - Conditions: observed-only, EG-PLR, candidate-negative, prior-only,
    text-only, visual-ablation.
  - Seeds: `[13, 42, 2026]`.
  - Maximum epochs: `30`.
- Launch-shape audit:
  - Fresh EG-PLR/observed-only fine-tuning should use the config-level
    `egtr_pretrained_path=outputs/pretrained/egtr/egtr_vg.tar.gz`.
  - Do not pass the EGTR tar archive as `--ckpt_path` for fresh training;
    `--ckpt_path` is reserved for Lightning `.ckpt` resume or compatible
    `.pth/.pt` external loading paths.
  - Current run plan and configs retain `claim_supporting_execution=false` and
    `evidence_label=implementation_audit` as safety labels until a separate
    full-matrix launch approval is recorded.
- Non-executing launch queue:
  - `outputs/q_vprs/eg_plr/experiment_runner_launch_queue.json`.
  - Status: `prepared_not_launched`.
  - Matrix size: six conditions x three seeds = `18` planned runs.
- Claim boundary:
  - This recheck does not train, evaluate, or support/reject the hypothesis.

## EG-PLR Grounded VLM Relation Representation Feasibility Probe

- Date: 2026-07-09.
- Status: `prompt_pipeline_passed_model_download_incomplete`.
- Scope:
  - Isolated feasibility only.
  - No VG labels, ground truth, evaluator semantics, metrics, or training
    artifacts were changed.
- Added tool:
  - `tools/analysis/probe_vlm_relation_teacher_feasibility.py`.
- Prompt-only artifact:
  - `outputs/q_vprs/eg_plr/vlm_teacher_feasibility_prompt_only/manifest.json`.
  - Generated 2 real VG relation probes and pair-marked images.
  - Example marked image:
    `outputs/q_vprs/eg_plr/vlm_teacher_feasibility_prompt_only/marked_images/498334_rel0_s1_o0_q31.jpg`.
- Grounded VLM smoke attempt:
  - Model requested: `Qwen/Qwen2.5-VL-3B-Instruct`.
  - Device policy: physical GPU `0` only via `CUDA_VISIBLE_DEVICES=0`; A100s
    were not used.
  - Runtime dependencies `accelerate` and `qwen-vl-utils` import successfully.
  - The model did not reach inference during this probe because Hugging Face
    weight download remained incomplete. Cache snapshot showed about `904 MB`
    under `models--Qwen--Qwen2.5-VL-3B-Instruct` with incomplete blobs.
- Heatmap design:
  - The script supports a future `--heatmap` mode after model loading.
  - Heatmap values are intended as occlusion score drops:
    `support_score(original) - support_score(masked_patch)`.
  - This is diagnostic visualization, not standalone claim-supporting evidence.
- Claim boundary:
  - This probe supports data-interface feasibility only.
  - It does not show usable VLM relation representation, SGG training effectiveness, or
    benchmark improvement.

## EG-PLR VLM Relation Representation Diagnostic Attempt

- Date: 2026-07-09.
- Status: `diagnostic_incomplete_model_download_timeout`.
- Scope:
  - Agent-led bounded feasibility diagnostic only.
  - This is not full training, not a benchmark evaluation, not a VLM
    distillation route, and not claim-supporting evidence.
  - No Visual Genome labels, ground truth, evaluator semantics, baseline
    metrics, or model training code were changed.

### Resource And Cache Snapshot

- Pre-run UTC: `2026-07-09T15:28:10Z`.
- Physical GPU snapshot:

```text
0, NVIDIA GeForce RTX 2080 Ti, 0 %, 157 MiB, 11264 MiB
1, NVIDIA GeForce RTX 2080 Ti, 0 %, 157 MiB, 11264 MiB
2, NVIDIA GeForce RTX 2080 Ti, 0 %, 157 MiB, 11264 MiB
3, NVIDIA A100-PCIE-40GB, 100 %, 28002 MiB, 40960 MiB
4, NVIDIA A100-PCIE-40GB, 100 %, 26865 MiB, 40960 MiB
5, NVIDIA GeForce RTX 2080 Ti, 0 %, 157 MiB, 11264 MiB
6, NVIDIA GeForce RTX 2080 Ti, 0 %, 157 MiB, 11264 MiB
```

- CUDA visibility correction:
  - `CUDA_VISIBLE_DEVICES=0` exposes `NVIDIA A100-PCIE-40GB` in this
    container, so it was not used.
  - `CUDA_VISIBLE_DEVICES=2` exposes `NVIDIA GeForce RTX 2080 Ti` with
    `10.75 GiB`; this was used to satisfy the physical GPU `0` only policy.
- Pre-run Qwen cache:
  - Path: `/root/.cache/huggingface/hub/models--Qwen--Qwen2.5-VL-3B-Instruct`.
  - Size: `904M`.
  - Incomplete blobs: `2`.

### Prompt-Only Sanity

- Command:

```bash
/root/miniconda3/bin/conda run -n hsg python tools/analysis/probe_vlm_relation_teacher_feasibility.py \
  --output-dir outputs/q_vprs/eg_plr/vlm_relation_representation_prompt_sanity_20260709 \
  --max-instances 2 \
  --candidate-predicates "on,near,riding,wearing,holding,under,behind,painted on" \
  --max-image-side 640
```

- Status: `passed_prompt_only`.
- Exit code: `0`.
- Manifest:
  `outputs/q_vprs/eg_plr/vlm_relation_representation_prompt_sanity_20260709/manifest.json`.
- Manifest status: `prompt_only`.
- Prompt count: `2`.
- Model predictions: `0`.
- Artifacts:
  - `outputs/q_vprs/eg_plr/vlm_relation_representation_prompt_sanity_20260709/vlm_relation_teacher_probe_prompts.jsonl`
  - `outputs/q_vprs/eg_plr/vlm_relation_representation_prompt_sanity_20260709/marked_images/`

### Bounded Qwen-VL Model Attempt

- Command:

```bash
CUDA_VISIBLE_DEVICES=2 timeout --kill-after=30s 600s \
  /root/miniconda3/bin/conda run --no-capture-output -n hsg python \
  tools/analysis/probe_vlm_relation_teacher_feasibility.py \
  --output-dir outputs/q_vprs/eg_plr/vlm_relation_representation_qwen_diagnostic \
  --max-instances 4 \
  --candidate-predicates "on,near,riding,wearing,holding,under,behind,painted on" \
  --model-name Qwen/Qwen2.5-VL-3B-Instruct \
  --device cuda:0 \
  --max-image-side 640 \
  --max-new-tokens 64 \
  --run-model \
  --heatmap \
  --heatmap-grid 2 \
  --heatmap-max-probes 1
```

- Start UTC: `2026-07-09T15:28:57Z`.
- End UTC: `2026-07-09T15:38:57Z`.
- Exit code: `124` from the bounded `timeout`.
- Output directory:
  `outputs/q_vprs/eg_plr/vlm_relation_representation_qwen_diagnostic`.
- Manifest status: `manifest_missing`.
- Model predictions: `0`.
- Heatmap count: `0`.
- Generated before timeout:
  - `outputs/q_vprs/eg_plr/vlm_relation_representation_qwen_diagnostic/vlm_relation_teacher_probe_prompts.jsonl`
  - `outputs/q_vprs/eg_plr/vlm_relation_representation_qwen_diagnostic/marked_images/`
- Failure reason:
  - The run remained in Hugging Face model download and did not reach model
    loading or inference before the 600-second timeout.
  - Qwen cache grew from `904M` to `2.0G` and still contained `4` incomplete
    blobs at `2026-07-09T15:39:11Z`.
  - Physical GPU `0` remained idle at `157/11264 MiB`; no VLM inference reached
    the RTX 2080 Ti.

### Diagnostic Interpretation

- Feasibility result: `incomplete`.
- Success condition was not met:
  - `manifest.status == "model_completed"`: false, manifest missing.
  - `num_model_predictions > 0`: false, no predictions JSONL was produced.
  - Occlusion heatmap exists: false.
- Claim boundary:
  - This attempt only confirms that prompt construction and pair-marked image
    generation still work.
  - It does not demonstrate VLM relation representation quality, relation
    evidence localization, VLM usefulness, SGG training benefit, benchmark
    improvement, or hypothesis support/rejection.

## EG-PLR Small-VLM Relation Representation Fallback Diagnostic

- Date: 2026-07-09.
- Status: `diagnostic_model_completed_blip_vqa_base`.
- Scope:
  - Bounded fallback diagnostic only.
  - No training, no benchmark evaluation, no teacher distillation, no training
    target, and no claim-supporting evidence.
  - No Visual Genome labels, ground truth, evaluator semantics, baseline
    metrics, or model training code were changed.
- Model selection:
  - SmolVLM was not attempted in this immediate fallback after Research Lead's
    status nudge allowed preferring BLIP first if simpler/faster.
  - Attempted model: `Salesforce/blip-vqa-base`.
  - Recorded metadata SHA from Research Lead context:
    `787b3d35d57e49572baabd22884b3d5a05acf072`.

### Resource Snapshot

- UTC: `2026-07-09T15:45:04Z`.
- Physical GPU snapshot:

```text
0, NVIDIA GeForce RTX 2080 Ti, 0 %, 157 MiB, 11264 MiB
1, NVIDIA GeForce RTX 2080 Ti, 0 %, 157 MiB, 11264 MiB
2, NVIDIA GeForce RTX 2080 Ti, 0 %, 157 MiB, 11264 MiB
3, NVIDIA A100-PCIE-40GB, 72 %, 28004 MiB, 40960 MiB
4, NVIDIA A100-PCIE-40GB, 70 %, 26865 MiB, 40960 MiB
5, NVIDIA GeForce RTX 2080 Ti, 0 %, 157 MiB, 11264 MiB
6, NVIDIA GeForce RTX 2080 Ti, 0 %, 157 MiB, 11264 MiB
```

- CUDA visibility:
  - `CUDA_VISIBLE_DEVICES=0` exposes `NVIDIA A100-PCIE-40GB`; not used.
  - `CUDA_VISIBLE_DEVICES=2` exposes `NVIDIA GeForce RTX 2080 Ti`
    process-local `cuda:0`; used for this fallback attempt.
- Pre-run cache status:
  - `HuggingFaceTB/SmolVLM-500M-Instruct`: cache missing.
  - `Salesforce/blip-vqa-base`: cache missing.

### Prompt Sanity

- Command:

```bash
/root/miniconda3/bin/conda run -n hsg python tools/analysis/probe_vlm_relation_teacher_feasibility.py \
  --output-dir outputs/q_vprs/eg_plr/vlm_relation_representation_fallback_prompt_sanity_20260709 \
  --max-instances 2 \
  --candidate-predicates "on,near,riding,wearing,holding,under,behind,painted on" \
  --max-image-side 512
```

- Status: `passed_prompt_only`.
- Exit code: `0`.
- Manifest:
  `outputs/q_vprs/eg_plr/vlm_relation_representation_fallback_prompt_sanity_20260709/manifest.json`.
- Prompt count: `2`.

### BLIP-VQA Fallback Run

- Provenance script:
  `outputs/q_vprs/eg_plr/vlm_relation_representation_fallback_diagnostic_20260709/run_blip_vqa_fallback.py`.
- Command:

```bash
CUDA_VISIBLE_DEVICES=2 timeout --kill-after=20s 600s \
  /root/miniconda3/bin/conda run --no-capture-output -n hsg python \
  outputs/q_vprs/eg_plr/vlm_relation_representation_fallback_diagnostic_20260709/run_blip_vqa_fallback.py \
  --prompt-jsonl outputs/q_vprs/eg_plr/vlm_relation_representation_fallback_prompt_sanity_20260709/vlm_relation_teacher_probe_prompts.jsonl \
  --output-dir outputs/q_vprs/eg_plr/vlm_relation_representation_fallback_diagnostic_20260709 \
  --model-name Salesforce/blip-vqa-base \
  --device cuda:0 \
  --max-probes 2 \
  --max-new-tokens 12 \
  --max-seconds 540
```

- Start UTC: `2026-07-09T15:49:13Z`.
- End UTC: `2026-07-09T15:56:14Z`.
- Exit code: `0`.
- Manifest:
  `outputs/q_vprs/eg_plr/vlm_relation_representation_fallback_diagnostic_20260709/manifest.json`.
- Manifest status: `model_completed`.
- Predictions:
  `outputs/q_vprs/eg_plr/vlm_relation_representation_fallback_diagnostic_20260709/predictions.jsonl`.
- Prediction count: `2`.
- Heatmap count: `0`; heatmap was skipped for this smallest bounded run.
- Post-run BLIP cache:
  - Size: `1.5G`.
  - Incomplete blobs: `0`.
- Final GPU check:
  - Physical GPU `0`: `0 %`, `157/11264 MiB`.
  - No fallback model process remained.

### Prediction Summary

- Probe 1:
  - Image `498334`, subject `boy`, object `arm`, observed predicate `has`,
    candidate `on`.
  - Raw response: `yes`.
  - Parsed answer: `yes`; confidence unavailable.
- Probe 2:
  - Image `498334`, subject `boy`, object `arm`, observed predicate `has`,
    candidate `near`.
  - Raw response: `yes`.
  - Parsed answer: `yes`; confidence unavailable.

### Diagnostic Interpretation

- Feasibility result: `model_inference_feasible_for_blip_vqa_base`.
- This only shows that a small VQA model can be downloaded, loaded, prompted
  with pair-marked VG images, and can produce short responses for two probes.
- It does not establish relation representation quality, relation evidence
  localization, robustness to object-pair priors, role-swap sensitivity,
  VLM usefulness, SGG training benefit, benchmark improvement, or
  hypothesis support/rejection.

## EG-PLR Method Stage Assessment: Visual Evidence Verifier Gap

- Date: 2026-07-09.
- Status: `method_stage_assessment_not_experiment_result`.
- Basis:
  - Current EG-PLR artifacts and protocol checks support a train-safe
    partial-label recovery pipeline.
  - The current frozen CLIP patch-pooling visual evidence line is already
    reviewed as too weak for a strong visual-verification claim.
  - Qwen2.5-VL did not reach inference because model download timed out.
  - BLIP-VQA fallback reached inference on two pair-marked probes, but produced
    only two unconstrained short answers and no heatmap or controls.
- Assessment:
  - Feasibility of the partial-label supervision framework: medium-high.
  - Current visual evidence strength: insufficient for AAAI-level claim.
  - Current text/predicate relation modeling: insufficient as the main evidence
    source.
  - Main gap: a predicate-aware relation evidence verifier that can show visual
    fact sensitivity rather than language compatibility or object-pair prior.
- Required before claim-supporting full-matrix interpretation:
  - factual versus relation-breaking score drop;
  - relation-preserving stability;
  - full verifier greater than prior-only, text-only, visual-ablation, and
    candidate-negative controls;
  - hidden-positive ranking improvement;
  - head/body/tail and object-pair-frequency breakdowns;
  - completed PredCls observed-only, full EG-PLR, and control metrics under the
    approved protocol.
- Claim boundary:
  - This section is a Research Lead/user-synthesis stage assessment grounded in
    the current result ledger, not a new experiment.
  - It does not support or reject the EG-PLR hypothesis by itself.
  - It blocks using the current weak CLIP/VLM-probe evidence as the visual
    verifier centerpiece for an AAAI claim.

## EG-PLR Route Boundary Audit

- Date: 2026-07-09.
- Status: `route_boundary_recorded_no_execution`.
- Scope:
  - Documentation and artifact-boundary audit only.
  - No full training, VLM inference, evaluator change, VG label change, or model
    code change was launched by this audit.
- Semantic-granule branch:
  - The original deterministic Triplet-Conditioned Multi-Granule offline probe
    is superseded by the active EG-PLR route.
  - Search check found no current `semantic_granule` deliverables under
    `data/VisualGenome`, `tools/analysis`, `docs`, or `outputs`.
  - The active claim-supporting verifier must not be deterministic semantic
    granule rules, handcrafted conflict edges, object-pair priors, or predicate
    text embedding distance.
- Active route:
  - EG-PLR remains missing Visual Genome relation-label recovery as
    partial/multi-label learning plus relation-instance visual evidence
    verification.
  - Grounded VLM scoring and occlusion/patch-deletion heatmaps are approved only
    as future-gated relation-representation diagnostics.
- Diagnostic run packet:
  - A grounded VLM diagnostic run packet is recorded in `research/decision.md`.
  - Packet status: `prepared_not_launched`.
  - Predicate-name sanity check passed for `on`, `near`, `riding`, `wearing`,
    `holding`, `under`, `behind`, and `painted on` in VG `rel.json`.
- Claim boundary:
  - This audit does not support or reject the EG-PLR hypothesis.
  - It does not provide VLM relation-representation quality, heatmap localization, SGG
    benchmark, or reproduction evidence.
  - Any future VLM diagnostic interpretation requires completed model
    inference, parseable predictions, generated score-drop heatmaps, and the
    residual/control checks recorded in `research/decision.md`.

## EG-PLR Research Goal Reset: First-Principle Verifier Route

- Date: 2026-07-09.
- Status: `strategic_reset_not_experiment_result`.
- Basis:
  - Current artifacts establish partial-label pipeline readiness better than
    visual relation evidence quality.
  - Current VLM/BLIP probes do not establish relation representation quality.
  - Current CLIP patch-pooling evidence is a weak proxy and cannot carry the
    paper's visual-evidence claim.
  - The approved narrow verifier diagnostic implementation gate is useful for
    identity preservation, split safety, and shortcut detection, but it is not a
    publishable method by itself.
- Stage conclusion:
  - The active paper goal is first-principle predicate-aware relation evidence
    verification plus evidence-gated partial-label recovery.
  - The next decisive research action is Stage A method definition: specify a
    strong verifier mechanism whose score is relation-instance visual evidence,
    not object-pair prior, text similarity, CLIP compatibility, or prompt output.
  - The verifier must be validated before full training with factual/breaking,
    preserving, wrong-box/random-box/swapped-role, negative-predicate,
    prior/text/visual-ablation, hidden-positive ranking, head/body/tail, and
    object-pair-frequency diagnostics.
- Claim boundary:
  - This reset does not report benchmark performance.
  - It does not approve full training or baseline reproduction claims.
  - It blocks treating a narrow checker implementation as the main research
    contribution.
