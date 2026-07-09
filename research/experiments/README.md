# Experiments

Each gated experiment or diagnostic should get a directory here.

Recommended structure:

```text
research/experiments/<experiment-id>/
├── protocol.md
├── run_manifest.md
├── results/
└── analysis.md
```

Rules:

- `protocol.md` must be written before a run is treated as confirmatory.
- Exploratory runs must be labeled exploratory.
- Raw model outputs, logs, and large artifacts should stay under the approved
  project output directories and be referenced from `run_manifest.md`.
- Do not store checkpoints in this directory.
