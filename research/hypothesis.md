# Hypothesis

## Hypothesis ID

EG-PLR-PredCls-VG-001

## Linked Idea

`research/idea.md`

## SGG Problem

Visual Genome Scene Graph Generation is trained with incomplete predicate
annotations. In PredCls relation classification, an annotated object pair
`(subject, observed predicate, object)` may have additional valid but
unannotated predicates. Treating every unobserved predicate for that relation
instance as an equally trustworthy negative can over-penalize co-valid missing
relations and reduce recovery of under-annotated body and tail predicates.

The paper claim targeted by this hypothesis is evidence-guided partial-label
recovery for closed-set VG SGG: recover plausible missing relation labels as
partial/multi-label supervision only when relation-conditioned visual evidence
supports the candidate in the current subject-object instance. The claim is
about long-tail robustness under incomplete relation annotation, with secondary
evidence about predicate bias and visual-evidence dependence.

## Target Failure Mode

Observed-only supervision creates false-negative pressure on co-valid
unobserved predicates. The expected failure pattern is:

- visually supported but unannotated predicates are ranked below frequent
  observed predicates for the same relation instance;
- tail and body predicates receive stronger relative suppression than head
  predicates;
- plausible candidate predicates proposed from text, object-pair statistics, or
  semantic similarity may be visually unsupported hallucinations unless
  relation-conditioned visual evidence is checked;
- weak visual proxies, such as frozen CLIP patch-pooling or prompt-only VLM
  probing, may look predicate-aware while actually responding to object
  appearance, language priors, box markings, or global image context;
- any apparent improvement from partial-label candidates may be explainable by
  object-pair co-occurrence or text similarity unless visual-evidence controls
  are used.

## Task Setting

- Task: PredCls first.
- Later stress tests: SGCls and SGDet only after the PredCls evidence chain is
  supported.
- Dataset: Visual Genome.
- Labels and evaluator: unchanged Visual Genome labels and unchanged evaluator
  semantics.
- Baseline comparison target: observed-only SGG training/evaluation under the
  same data split, evaluator, model family, training budget, and checkpoint
  provenance.
- Target predicate frequency band: body and tail predicates are primary; head
  predicates are monitored for degradation; zero-shot predicate combinations
  are diagnostic only unless the later experiment specification defines a
  reliable zero-shot split.

## Testable Hypothesis

If unobserved candidate predicates are modeled as latent partial-label
candidates and verified by a learned or foundation-assisted predicate-aware
relation evidence verifier,

```text
e_vr(s, o, p_obs, q, I) =
  verifier score when candidate predicate q queries
  subject/object/union/context/geometry evidence for this relation instance
soft latent-positive target = e_vr
negative reliability weight = 1 - e_vr
```

then PredCls training on Visual Genome will reduce false-negative suppression
for visually supported missing predicates. Compared with observed-only
training, the method should improve body/tail predicate recovery and hidden
predicate ranking without collapsing standard overall SGG metrics or relying
only on object-pair co-occurrence or semantic/text similarity.

The method has two required parts:

- missing VG relation-label recovery as partial/multi-label learning over
  unobserved candidate predicates;
- predicate-aware relation evidence verification before evidence-gated
  partial-label recovery. Candidate predicate `q` must condition the verifier's
  query over subject, object, union, context, and geometry tokens before the
  candidate is used as soft supervision.

The first concrete verifier candidate is `PARE-V`, a predicate-query relation
evidence verifier trained as positive-unlabeled evidence learning rather than
closed-world predicate classification. For verifier training, observed
`(relation instance, observed predicate)` pairs are factual positives.
Unobserved predicates for the same relation instance are not used as negatives.
Reliable negative or lower-margin training signal comes from
relation-breaking counterfactuals for the same observed predicate: mismatched
union/context tokens, wrong boxes, role-corrupted pairs, or other approved
perturbations that remove relation evidence while preserving the queried
predicate identity. Relation-preserving perturbations provide stability
constraints. This is the mechanism intended to avoid training the verifier from
the same false-negative assumption that EG-PLR is trying to fix.

Semantic or text embedding retrieval is only a high-recall candidate proposal
mechanism or a text-only control. It is not the main method, not the main
contribution, and not by itself evidence that a missing relation is visually
present. The current hypothesis does not claim a learned posterior, calibrated
probability, or `P(q is reliable)`. Any probability or calibration claim would
require a future calibration gate with split-safe calibration data and explicit
reliability metrics.

Frozen CLIP patch-pooling is a weak visual-proxy baseline, not proof of
relation evidence quality. Grounded VLM prompt probing is only a feasibility
trial for whether a foundation model contains useful relation-instance
representations; it is not the method, not a teacher-distillation route, and
not a training target. The current BLIP fallback proves only that small VQA
inference can run on pair-marked images for a tiny probe, not that the VLM has
usable relation representation quality. Occlusion or patch-deletion score-drop
heatmaps may diagnose whether a verifier responds to spatial relation evidence,
but they cannot replace PredCls metrics, controls, or relation-conditioned
visual evidence ablations unless a later Research Lead gate explicitly approves
that use.

The hypothesis does not claim official reproduction of external methods, does
not change Visual Genome labels or metric semantics, and does not assert
open-vocabulary SGG.

## Observable Metrics

- Primary metric: PredCls mean Recall@50 and mean Recall@100 on Visual Genome,
  reported overall and separately for head/body/tail predicate bands.
- Secondary metrics: PredCls Recall@50 and Recall@100 overall; per-band
  Recall@50/100 for head/body/tail predicates; head predicate degradation
  relative to the observed-only baseline.
- Candidate proposal diagnostics: candidate coverage and candidate recall for
  body/tail predicates, reported separately from final method performance.
- Latent predicate ranking diagnostics: rank or top-k hit rate of held-out or
  proxy hidden-positive predicates for the same relation instance, when the
  experiment specification defines the proxy without changing VG ground truth
  labels.
- Predicate bias diagnostics: change in prediction mass or top-k frequency
  share assigned to head predicates versus body/tail predicates.
- Evidence-control diagnostics: performance or ranking change when
  relation-conditioned visual evidence is ablated, replaced by prior-only
  evidence, replaced by text-only semantic scores, or converted into a
  candidate-negative control.
- Verifier diagnostics: factual candidate score greater than
  relation-breaking counterfactual score; stability under relation-preserving
  perturbations; residual signal beyond prior-only and text-only scores;
  sensitivity to wrong boxes, randomized boxes, swapped subject/object roles,
  and negative or contradictory candidate predicates; hidden-positive ranking
  or top-k hit rate by head/body/tail band.
- Future-gated VLM relation-representation probes only if separately approved:
  pair-marked VLM support scores and occlusion or patch-deletion score-drop
  summaries can be compared against the verifier for diagnostic analysis, but
  they are not training targets or primary effect-size metrics for the current
  hypothesis.
- Future-gated calibration diagnostics only if separately approved:
  reliability-bin accuracy, expected calibration error, or Brier score for
  candidate evidence scores under a split-safe calibration protocol.

## Minimum Effect Size

The smallest effect considered meaningful for an AAAI-style SGG claim is:

- Primary metric threshold: at least +1.0 absolute point in overall PredCls
  mR@100 versus the observed-only baseline, with no more than -0.5 absolute
  point drop in overall PredCls R@100.
- Long-tail threshold: at least +2.0 absolute points in tail PredCls mR@100 or
  at least +1.5 absolute points in body+tail averaged PredCls mR@100.
- Ranking threshold: at least +5% relative improvement in hidden-positive
  proxy top-k hit rate or an equivalent pre-registered latent predicate ranking
  diagnostic.
- Evidence-verification threshold: the full relation-conditioned visual
  evidence variant must exceed prior-only, text-only, visual-ablation, and
  candidate-negative controls by at least +0.5 absolute mR@100 or by a
  pre-registered improvement on the latent predicate ranking diagnostic.
- Verifier factuality threshold: factual relation instances should exceed
  relation-breaking counterfactuals by at least +0.10 absolute mean verifier
  score, with the positive gap present for body/tail predicates and not only
  head predicates.
- Verifier preservation threshold: relation-preserving perturbations should
  keep the mean verifier score within 0.05 absolute points of the factual
  score, or preserve at least 80% of the factual top-k candidate ranking under
  the experiment specification's diagnostic definition.
- Verifier grounding threshold: wrong-box, randomized-box, swapped-role, and
  negative/contradictory-predicate probes should reduce verifier score by at
  least 0.08 absolute points on average, or produce at least +5% relative
  improvement in hidden-positive top-k ranking versus prior-only and text-only
  controls.
- Candidate proposal sufficiency: candidate proposal must have adequate
  body/tail coverage under the experiment specification; otherwise final
  conclusions must be coverage-limited even if training runs complete.

## Reject If

- Overall PredCls mR@100 improves by less than +1.0 absolute point.
- Tail PredCls mR@100 improves by less than +2.0 absolute points and body/tail
  averaged PredCls mR@100 improves by less than +1.5 absolute points.
- Overall PredCls R@100 drops by more than -0.5 absolute point.
- Head predicates improve while body/tail predicates do not, indicating the
  method mostly reinforces frequent predicate bias.
- Prior-only, text-only, visual-ablation, or candidate-negative controls match
  or exceed the full relation-conditioned visual evidence method within the
  evidence-verification threshold.
- Latent predicate ranking diagnostics fail to improve, even if standard VG
  recall metrics improve.
- The verifier shows no relation-breaking score drop, meaning factual and
  mismatched/removed-evidence candidates receive indistinguishable scores.
- Relation-preserving perturbations make verifier scores unstable beyond the
  preservation threshold.
- Wrong-box, randomized-box, swapped-role, or negative/contradictory-predicate
  probes do not reduce verifier scores relative to factual marked relations.
- Candidate proposal coverage is too weak for body/tail predicates to test the
  stated long-tail claim.
- The method relies on semantic/text embedding scores as the final evidence
  source rather than using relation-conditioned visual verification.
- Frozen CLIP patch-pooling, grounded VLM answers, BLIP yes/no outputs, prompt
  outputs, raw attention maps, or occlusion/patch-deletion heatmaps are used as
  claim-supporting relation evidence without a separate approved diagnostic
  gate and quantitative controls.
- Gains depend on changed labels, changed evaluator semantics, filtered
  failures, checkpoint/config/preprocessing mismatch, random-initialization
  baselines, tiny-slice smoke checks, or no-checkpoint runs.

## Expected Result

The expected result is a predicate-aware verifier that scores factual
relation-instance evidence above relation-breaking counterfactuals, remains
stable under relation-preserving perturbations, and retains residual signal
beyond object-pair priors and text-only predicate similarity. With that
verifier gating soft targets, the downstream expected result is a modest but
measurable PredCls mR improvement, driven mainly by body and tail predicates.
Visually supported unobserved predicates should move higher in the predicate
ranking for the same relation instance, while unsupported, conflicting, or
evidence-absent candidates should remain low-confidence negatives.

Standard overall Recall@50/100 should remain stable, and head predicate
performance should not materially collapse. Evidence controls should show that
relation-conditioned visual evidence contributes beyond object-pair
co-occurrence and beyond text-only semantic candidate scores.

## Known Confounders

- Model capacity: gains may come from additional parameters or training signal
  capacity rather than evidence-guided partial-label supervision.
- Training budget: longer training, different schedules, or different random
  seeds may explain improvements.
- Data leakage risk: hidden-positive proxies, candidate construction, or visual
  evidence artifacts may leak validation/test annotations or semantic labels
  unavailable during training.
- Evaluator or metric mismatch: unchanged VG evaluation may not reward recovery
  of valid but unannotated predicates.
- Checkpoint mismatch: comparisons are invalid if baseline and proposed method
  do not share aligned checkpoint provenance, configuration, preprocessing,
  inference flow, and evaluator semantics.
- Predicate frequency definitions: head/body/tail conclusions can change if the
  frequency bands are defined differently from the experiment specification.
- Object-pair prior leakage: evidence scores may mostly encode dataset
  co-occurrence priors rather than relation-conditioned visual evidence.
- Text-control leakage: semantic/text embeddings may dominate candidate
  scoring and make the method look like text similarity rather than visual
  evidence verification.
- Verifier proxy confounding: frozen CLIP patch pooling, static union features,
  prompt-only VLM answers, box markings, or global context may explain evidence
  scores without proving predicate-aware relation facts.
- Grounded VLM feasibility confounding: Qwen download failure or BLIP's tiny
  two-probe yes/no fallback can show data-interface or small VQA inference
  feasibility without showing relation representation quality.
- Heatmap confounding: occlusion or patch-deletion maps may highlight object
  appearance, box boundaries, or background artifacts rather than the relation
  cue needed for the candidate predicate.
- Perturbation confounding: relation-breaking edits may also change object
  recognizability, while relation-preserving edits may accidentally remove the
  needed visual cue.
- Candidate quality: high-recall proposal may include hallucinated, mutually
  conflicting, or visually absent relations.
- Annotation incompleteness: proxy hidden positives may not equal truly visible
  missing relations.
- Calibration overclaim risk: deterministic evidence scores may be useful soft
  targets but are not calibrated probabilities unless a future calibration gate
  explicitly validates them.

## Possible Failure Reasons

- The predicate-aware verifier fails to learn or extract relation-instance
  evidence from subject/object/union/context/geometry tokens.
- PARE-V requires unobserved candidate predicates for the same relation
  instance to be treated as hard negatives during verifier training. That would
  reintroduce the closed-world false-negative assumption and invalidate the
  first-principle method.
- Relation-conditioned visual evidence is too noisy, too weak, or too
  language-prior dominated to serve as a training signal.
- Continuous partial-label targets soften predicate ranking and reduce standard
  VG recall, especially for frequent predicates.
- Tail predicates remain visually ambiguous or underrepresented, so reduced
  negative pressure does not produce measurable mR gains.
- Candidate predicates are dominated by semantic similarity or object-pair
  co-occurrence rather than image evidence.
- The method helps hidden predicate-set recovery but not the official VG mR/R
  metrics, limiting the strength of the SGG benchmark claim.
- Evidence scores over-promote compatible but visually unsupported predicates,
  increasing hallucination-like predictions.
- Candidate-conditioned visual verification may be too expensive, too indirect,
  or too weakly adapted to closed-set VG missing-label recovery.
- Factual versus relation-breaking, relation-preserving, wrong-box, or
  role-swap diagnostics may show that the verifier follows object identity,
  box artifacts, or text priors rather than relation evidence.
- VLM relation-representation probes may disagree with verifier scores, fail
  to produce parseable grounded answers, or generate no useful score-drop
  heatmaps; this blocks the VLM-probe route but does not by itself reject the
  learned/foundation-assisted verifier hypothesis.
- Reviewer novelty is weak unless experiments separate the claim from prior
  partial-annotation, predicate-prototype, semantic-consistency, and evidence
  verification methods.

## Revision History

- 2026-07-08: Converted `research/idea.md` into a falsifiable PredCls
  hypothesis with explicit metrics, effect sizes, rejection conditions,
  confounders, and failure reasons.
- 2026-07-09: Revised the hypothesis around evidence-guided partial-label
  recovery: missing VG relation-label recovery plus relation-conditioned visual
  evidence verification. Demoted semantic/text embedding retrieval to
  high-recall candidate proposal or text-only control, and gated probability or
  calibration language behind a future calibration decision.
- 2026-07-09: Added grounded VLM and occlusion/patch-deletion heatmap language
  as future-gated relation-representation diagnostics only, without promoting
  them to the current claim-supporting method, VLM-distillation route, or
  primary effect-size criteria.
- 2026-07-09: Recentered the hypothesis on a learned or foundation-assisted
  predicate-aware relation evidence verifier before evidence-gated
  partial-label recovery. Added factual-vs-breaking, preserving-stability,
  prior/text residual, wrong-box/role-swap, and hidden-positive verifier
  diagnostics, and clarified that current BLIP fallback proves only small VQA
  inference feasibility.
