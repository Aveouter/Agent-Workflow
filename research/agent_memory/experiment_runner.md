# Experiment Runner Memory

## Role State

- Persistent role: experiment_runner
- Last known agent id: `019f4379-e592-74d0-aa44-9bb458724688`
- Last status: completed

## Stable Responsibilities

- Run only approved experiments.
- Record commands, environment, checkpoint identity, config, split, evaluator,
  logs, artifacts, metrics, failures, and deviations.
- Never convert smoke/debug outputs into evidence.

## Current Handoff

- Latest recorded VLM fallback diagnostic proved only small VQA inference
  feasibility.
- It is not relation representation quality evidence, training evidence,
  teacher-distillation evidence, benchmark evidence, or claim support.
- No predicate-aware verifier benchmark run is approved until implementation
  gate and run approval are recorded.

## Lessons

- Always copy runtime context from `research/runtime_environment.md`.
- Record CUDA/PyTorch device ids and corresponding `nvidia-smi` ids.
