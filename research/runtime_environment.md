# Runtime Environment

This file is shared context for all OpenSGG research agents. Read it before
planning implementation, running experiments, interpreting results, or reviewing
reproducibility.

## Snapshot

- Snapshot date: 2026-07-08
- Workspace: `/workspace/Item_code/OpenSGG`
- OS: Linux `5a1140644e82` `3.10.0-693.el7.x86_64`
- Platform from Python: `Linux-3.10.0-693.el7.x86_64-x86_64-with-glibc2.35`
- Active shell conda environment: `base`
- Active shell Python: `/root/miniconda3/bin/python`
- Active shell Python version: `3.13.12`
- `CUDA_VISIBLE_DEVICES`: unset

## Required Research Command Environment

Use the `hsg` conda environment for OpenSGG Python/PyTorch commands unless a
specific reproduction document requires another environment.

```bash
conda run -n hsg python3 <script-or-command>
```

Observed `hsg` environment:

- Python: `3.10.8`
- Python executable: `/root/miniconda3/envs/hsg/bin/python`
- PyTorch: `2.5.1+cu121`
- PyTorch CUDA: `12.1`
- `torch.cuda.is_available()`: `True`
- `torch.cuda.device_count()`: `7`

Available conda environments:

| Environment | Path | Notes |
| --- | --- | --- |
| `base` | `/root/miniconda3` | Active shell environment; do not use for SGG experiments by default. |
| `hsg` | `/root/miniconda3/envs/hsg` | Default OpenSGG research environment. |
| `egtr` | `/root/miniconda3/envs/egtr` | EGTR-specific environment; use only when the experiment or reproduction spec requires it. |
| `tde_official` | `/root/miniconda3/envs/tde_official` | TDE official environment; use only for TDE-specific reproduction work. |

Observed `egtr` environment:

- Python: `3.10.20`
- Python executable: `/root/miniconda3/envs/egtr/bin/python`
- PyTorch: `2.5.1+cu121`
- PyTorch CUDA: `12.1`
- `torch.cuda.is_available()`: `True`
- `torch.cuda.device_count()`: `7`

## GPU Hardware

`nvidia-smi` reports:

- Driver: `550.163.01`
- CUDA runtime reported by driver: `12.4`
- Physical GPUs:
  - GPU 0: NVIDIA GeForce RTX 2080 Ti, 11264 MiB
  - GPU 1: NVIDIA GeForce RTX 2080 Ti, 11264 MiB
  - GPU 2: NVIDIA GeForce RTX 2080 Ti, 11264 MiB
  - GPU 3: NVIDIA A100-PCIE-40GB, 40960 MiB
  - GPU 4: NVIDIA A100-PCIE-40GB, 40960 MiB
  - GPU 5: NVIDIA GeForce RTX 2080 Ti, 11264 MiB
  - GPU 6: NVIDIA GeForce RTX 2080 Ti, 11264 MiB

PyTorch device order in `hsg` was observed as:

| PyTorch / CUDA index | `nvidia-smi` index | Device name | VRAM | Usage rule |
| --- | --- | --- | --- | --- |
| 0 | 3 | NVIDIA A100-PCIE-40GB | 40 GB | Follow A100 policy below |
| 1 | 4 | NVIDIA A100-PCIE-40GB | 40 GB | Follow A100 policy below |
| 2 | 0 | NVIDIA GeForce RTX 2080 Ti | 11 GB | Free to use if available |
| 3 | 1 | NVIDIA GeForce RTX 2080 Ti | 11 GB | Free to use if available |
| 4 | 2 | NVIDIA GeForce RTX 2080 Ti | 11 GB | Free to use if available |
| 5 | 5 | NVIDIA GeForce RTX 2080 Ti | 11 GB | Free to use if available |
| 6 | 6 | NVIDIA GeForce RTX 2080 Ti | 11 GB | Free to use if available |

Important: `nvidia-smi` physical GPU order and PyTorch device order may differ.
Experiment Runner must record both the command environment and the selected
device ids for each run.

## A100 Usage Policy

A100 devices are CUDA/PyTorch indices `0` and `1` inside the container,
corresponding to `nvidia-smi` indices `3` and `4`.

- Weekdays 09:00-18:00: require explicit user approval before launching A100
  jobs, and still run the co-existence check below.
- Weeknights 18:00-09:00 and weekends: A100s may be used if the co-existence
  check passes.
- Other users' processes may appear as `[Not Found]` inside the Docker
  container; use GPU utilization and memory as the safety signal.

Co-existence check:

```bash
nvidia-smi --query-gpu=index,utilization.gpu,memory.used,memory.total --format=csv,noheader | grep -E "^3,|^4,"
```

Use an A100 only when free VRAM is at least 25 GB. If GPU utilization is below
5% and free VRAM is at least 25 GB, treat it as idle. If utilization is at
least 5% but free VRAM is still at least 25 GB, co-existence is allowed only if
the planned job fits without memory pressure. If free VRAM is below 25 GB, do
not use that A100.

Multi-GPU rule:

- If both A100s pass the check, dual-A100 DDP is allowed.
- If only one A100 passes, use the free A100 as a single-GPU job.
- If neither A100 passes, fall back to RTX 2080 Ti devices.

After launching an A100 job, re-check within 2 minutes. If another user's
utilization or memory footprint changes sharply, kill the job immediately.

## CPU And Memory

- CPU architecture: `x86_64`
- CPU model: Intel Xeon Gold 5218 CPU @ 2.30GHz
- CPU count: 64 logical CPUs
- Sockets: 2
- Cores per socket: 16
- Threads per core: 2
- NUMA nodes: 2
- System memory: 502 GiB total
- Swap: 8.0 GiB total

## Agent Requirements

- All agents must read this file before making environment-sensitive decisions.
- Experiment Planner must choose feasible budgets with this hardware in mind.
- Coding Agent must not assume GPU count, memory, CUDA version, or conda
  environment without checking this file.
- Experiment Runner must copy the relevant environment snapshot into
  `research/results.md` for every run.
- Experiment Runner must follow the A100 usage policy before starting GPU jobs.
- Result Analyst and Reviewer Agent must treat environment mismatch as a
  reproducibility risk.
