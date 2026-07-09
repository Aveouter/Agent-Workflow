# OpenSGG Agent Instructions

These instructions apply to all AI agents working in this repository. Codex is
the primary supported agent. Claude Code may reuse the same workflow through
`reproduction/agents/claude_code.md`, but if the two systems conflict, follow
this file and the files under `reproduction/`.

## Environment and Hardware Notes

These environment notes mirror the local `CLAUDE.md` hardware record. They are
operational constraints only; they do not override the research gates,
reproduction standard, or claim boundaries below.

- Conda environment for PyTorch/GPU work: `hsg`
  (`/root/miniconda3/envs/hsg`).
- For interactive shells, activate with `conda activate hsg`; for scripted
  agent commands, prefer `conda run -n hsg python3 <script.py> ...`.
- Default base Python is `/root/miniconda3/bin/python3`; the local
  `CLAUDE.md` record notes PyTorch `2.12.0+cu130` there, with CUDA unavailable
  because the driver is too old for that build. Do not use base Python for GPU
  conclusions unless verified.
- `hsg` environment record: PyTorch `2.5.1+cu121`, CUDA available, 7 GPUs,
  NVIDIA driver `550.163.01`, CUDA `12.4`.
- System record: 64 CPU cores, 502 GB RAM.

### GPU Mapping

CUDA device indices differ from `nvidia-smi` indices. Verify before GPU work:

```bash
conda run -n hsg python3 -c "import torch; [print(f'cuda:{i} -> {torch.cuda.get_device_name(i)}') for i in range(torch.cuda.device_count())]"
```

| CUDA idx | nvidia-smi idx | GPU | VRAM | Usage rule |
|---:|---:|---|---:|---|
| 0 | 3 | NVIDIA A100-PCIE-40GB | 40 GB | A100 policy below |
| 1 | 4 | NVIDIA A100-PCIE-40GB | 40 GB | A100 policy below |
| 2 | 0 | NVIDIA GeForce RTX 2080 Ti | 11 GB | Free to use |
| 3 | 1 | NVIDIA GeForce RTX 2080 Ti | 11 GB | Free to use |
| 4 | 2 | NVIDIA GeForce RTX 2080 Ti | 11 GB | Free to use |
| 5 | 5 | NVIDIA GeForce RTX 2080 Ti | 11 GB | Free to use |
| 6 | 6 | NVIDIA GeForce RTX 2080 Ti | 11 GB | Free to use |

### A100 Usage Policy

A100 devices are CUDA `0` and `1` inside the container, corresponding to
`nvidia-smi` indices `3` and `4`.

- Weekdays 09:00-18:00: require explicit user approval before launching A100
  jobs, and still run the co-existence check below.
- Weeknights 18:00-09:00 and weekends: A100s may be used if the co-existence
  check passes.
- We run inside a Docker container. Other users' processes may appear as
  `[Not Found]`; use GPU utilization and memory as the safety signal.

Co-existence check:

```bash
nvidia-smi --query-gpu=index,utilization.gpu,memory.used,memory.total --format=csv,noheader | grep -E "^3,|^4,"
```

Use an A100 only when free VRAM is at least 25 GB. If GPU utilization is below
5% and free VRAM is at least 25 GB, treat it as idle. If utilization is at
least 5% but free VRAM is still at least 25 GB, co-existence is allowed only if
the planned job fits without memory pressure. If free VRAM is below 25 GB, do
not use that A100.

The 25 GB threshold is the recorded FlowSG dual-A100 minimum for `bs=4` DDP.
Single-GPU jobs can require about 30 GB; smaller experiments should still size
their memory budget explicitly.

Multi-GPU rule:

- If both A100s pass the check, dual-A100 DDP is allowed.
- If only one A100 passes, use the free A100 as a single-GPU job.
- If neither A100 passes, fall back to RTX 2080 Ti devices.

After launching an A100 job, re-check within 2 minutes. If another user's
utilization or memory footprint changes sharply, kill the job immediately.

```bash
nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader | grep -E "^3,|^4,"
```

## SGG Research Agent Workflow

This repository uses a Codex-based research workflow for Scene Graph Generation
(SGG). The goal is to turn research ideas into falsifiable, reproducible
experiments before implementation begins.

The authoritative workflow state is recorded in `research/decision.md`.
Persistent subagent continuity and handoffs are recorded in
`research/agent_roster.md`.
Runtime, conda, Python, CUDA, GPU, CPU, and memory context is recorded in
`research/runtime_environment.md`.
Shared research state is recorded in `research/research_state.yaml`,
`research/research_log.md`, and `research/findings.md`. Per-role long-term
memory is recorded under `research/agent_memory/`.

`tools/research/sgg_workflow.py` and `research/workflow_state.json` are legacy
diagnostic helpers only. They must not override `research/decision.md`.

The required research flow is:

```text
research/idea.md
-> research/hypothesis.md
-> hypothesis gate
-> research/experiment_spec.md
-> reviewer precheck
-> experiment gate
-> research/implementation_spec.md
-> implementation gate
-> code implementation
-> research/results.md
-> research/analysis.md
-> research/review.md
-> research/decision.md
```

Research ideas must not go directly into model code. A coding task is allowed
only after `research/hypothesis.md`, `research/experiment_spec.md`, and
`research/implementation_spec.md` have passed the required gates.

### Required Gates

Each gate must be recorded in `research/decision.md` before the workflow moves
forward. If any other file disagrees with `research/decision.md`, the decision
file wins and the other file must be treated as stale until repaired.

- Hypothesis gate: the hypothesis must name the SGG problem, target failure
  mode, task setting, target predicate frequency band, observable metrics,
  minimum effect size, rejection condition, expected result, known confounders,
  and possible failure reasons.
- Experiment gate: the experiment must be able to test the hypothesis with an
  explicit baseline, dataset split, checkpoint/config provenance, evaluator,
  metrics, ablations, long-tail analysis, predicate frequency analysis, and
  expected evidence.
- Reviewer precheck: the Reviewer Agent must review `research/experiment_spec.md`
  before implementation begins and record blocking issues in
  `research/review.md`.
- Implementation gate: `research/implementation_spec.md` must map each approved
  code change to an experiment requirement, allowed files, forbidden side
  effects, and verification checks. This gate must be approved by the Research
  Lead before Coding Agent edits code.

### Agent Roles

Codex agent role files live under `.codex/agents/`:

- `research_lead.md`: coordinates the research loop and decides whether to
  continue, revise, or stop; it must not write model code.
- `hypothesis_agent.md`: converts SGG ideas into testable hypotheses with
  failure modes, observable metrics, expected results, and possible failure
  reasons.
- `experiment_planner.md`: converts hypotheses into experiment designs with
  baselines, datasets, metrics, ablations, long-tail analysis, predicate
  frequency analysis, and expected evidence.
- `coding_agent.md`: implements only what `research/implementation_spec.md`
  authorizes; it must not invent research design or add unapproved modules.
- `experiment_runner.md`: runs experiments and records commands, environment,
  checkpoints, logs, and artifacts.
- `result_analyst.md`: judges whether results support the hypothesis using
  recorded metrics and evidence.
- `reviewer_agent.md`: reviews novelty, experimental design, reproducibility,
  and conclusion validity from an ICLR/NeurIPS/ACL reviewer stance.

### Persistent Subagent Policy

Use persistent subagents by default. The Research Lead Orchestrator should keep
one long-lived Codex subagent conversation per role instead of spawning a new
conversation every time the same role is needed.

The active role roster is tracked in `research/agent_roster.md`.

Rules:

- Before spawning a subagent, check `research/agent_roster.md` for an active
  agent with the same role.
- If an active same-role agent exists, continue that conversation with
  `send_input` instead of spawning a new one.
- Do not open a second subagent for the same role unless one of these is true:
  - the existing subagent is closed or cannot be resumed;
  - the existing subagent context is polluted and Research Lead records an
    abandon decision;
  - the new task is independent, parallel, and has a disjoint write scope;
  - the user explicitly asks for a fresh subagent.
- Reviewer precheck and final review should reuse the same `reviewer_agent`
  conversation when possible.
- Experiment spec revisions should reuse the same `experiment_planner`
  conversation when possible.
- The roster must record role, agent id or handle, status, current task, last
  input files, last output files, and handoff notes.
- When a subagent finishes a task, update `research/agent_roster.md` with the
  output file paths and the next expected owner.
- New or resumed subagents must reconstruct context from repository files, not
  from assumed chat memory. They must read `research/README.md`,
  `research/research_state.yaml`, `research/research_log.md`,
  `research/findings.md`, `research/runtime_environment.md`,
  `research/decision.md`, `research/review.md`, their role memory under
  `research/agent_memory/`, and their target input/output files before acting.
- Each role must start with a startup checklist and end with a handoff. The
  project-level skill at `.codex/skills/sgg-research-orchestrator/SKILL.md`
  defines the required checklist and handoff template.

This policy is a coordination rule for Codex conversations. If a runtime cannot
resume subagents, the Research Lead must mark the prior role entry as
`abandoned` in `research/agent_roster.md` and include handoff notes before
spawning a replacement.

### Research Loops

OpenSGG uses an autoresearch-inspired two-loop rhythm, constrained by the
research gates above.

- Inner loop: runs only after the relevant gate is approved. It executes a
  bounded protocol, records metrics and provenance, analyzes results, and
  returns to review and decision.
- Outer loop: synthesizes what was learned after reviews, failures, diagnostics,
  or result batches. It updates `research/findings.md`,
  `research/research_log.md`, and `research/research_state.yaml`, then decides
  whether to deepen, broaden, pivot, defer, or stop.

The loops do not override `research/decision.md`. They are a memory and
synthesis discipline, not permission to bypass gates.

### Research Guardrails

- An innovation point cannot enter code before it appears in
  `research/hypothesis.md` and `research/experiment_spec.md`.
- If an experiment cannot test the innovation point, return to
  `research/hypothesis.md` or `research/experiment_spec.md`.
- The Research Lead must record `Gate Status: approved` before any agent moves
  from hypothesis to experiment planning, from experiment planning to
  implementation spec, or from implementation spec to code.
- `research/decision.md` is the only authoritative gate record. Do not use
  `research/workflow_state.json` or script output to override it.
- The Coding Agent must not change the research design, add unapproved modules,
  alter datasets, alter labels, or redefine metrics.
- Every experiment must have explicit metrics and a comparison target.
- Every implementation, run, result analysis, and review must use
  `research/runtime_environment.md` as shared environment context.
- Every conclusion must be grounded in `research/results.md`.
- Do not change a research hypothesis just to make code run.
- For AAAI-style SGG paper work, evidence must separate overall performance
  from head/body/tail predicate behavior and must identify whether the claim is
  about model accuracy, long-tail robustness, predicate bias, calibration,
  compositional generalization, or reproducibility.
- Do not present random initialization, tiny-slice smoke checks, all-zero
  results, or no-checkpoint runs as baseline reproduction evidence.
- Baseline reproduction claims must also satisfy the reproduction standard
  below.

## Reproduction Standard

The project standard is baseline reproduction with evidence, not pipeline
demonstration.

An agent may call a baseline `reproduced` only when all of the following are
aligned with the original paper or official repository:

- method implementation
- checkpoint identity and provenance
- configuration and preprocessing
- inference flow
- evaluation protocol and metric semantics

OpenSGG implementations with the same method name are candidates only. They are
not automatically official reproductions.

## Forbidden Claims

Do not describe any of the following as reproduction success:

- random initialization runs
- tiny-slice evaluation that only proves the loop executes
- all-zero metrics
- partial checkpoint remapping
- approximate OpenSGG adapters without official-code parity
- changed labels, ground truth, evaluator semantics, or filtered failures
- no-checkpoint results; these must not be presented as baseline results

Use these labels instead:

- `pipeline_smoke_only`
- `implementation_audit`
- `checkpoint_unavailable`
- `protocol_mismatch`
- `deferred_reproduction`
- `not_reproduction_ready`

## Required Workflow Before Running a Baseline

1. Create or update a baseline issue from
   `reproduction/issues/baseline_reproduction_issue.md`.
2. Record decisions in `reproduction/adr/` when evidence is ambiguous or a
   method is deferred.
3. Fill the relevant templates in `reproduction/templates/`.
4. Verify checkpoint/config/evaluator compatibility before running metrics.
5. If alignment is missing, stop at audit/gap analysis. Do not manufacture a
   reproduction result from random init or a smoke run.

## PR Rules

A PR is appropriate only when it does one of the following:

- fixes code to match the paper or official repository
- adds checkpoint-backed evaluation with recorded provenance
- documents protocol alignment or a precise mismatch
- adds an audit/deferred status report with explicit evidence
- adds guardrails that prevent random-init/tiny-slice outputs from being
  mistaken for reproduction evidence

PR titles and bodies must not imply successful reproduction unless the evidence
meets the full standard above.

Before opening a PR, run:

```bash
python tools/reproduction/run_reproduction_guardrails.py

python tools/reproduction/check_reproduction_docs.py

python tools/reproduction/check_reproduction_claims.py \
  --changed-from origin/main \
  AGENTS.md reproduction <pr-body-or-release-note-files>
```

The documentation check verifies that the target baseline reports are present
and tracked. The claim script scans text files only. Include changed
Markdown/text docs, copied PR body text, release notes, and any other
claim-bearing files. It does not inspect GitHub metadata automatically. Passing
these checks does not prove reproduction. The aggregate guardrail script runs
the lightweight syntax, documentation, and claim-boundary checks without running
model evaluation or rewriting evidence JSON files.
