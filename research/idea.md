# Idea

## Short Name

Evidence-Guided Partial Label Recovery for SGG

## Research Motivation

Scene Graph Generation on Visual Genome is commonly trained as relation
classification under incomplete relation annotations. For an annotated triplet
`(subject, observed predicate, object)`, many unannotated predicates for the
same object pair may be valid but missing. Treating every unobserved predicate
as an equally reliable negative can suppress visually plausible latent
relations and harm long-tail predicate recovery.

The core research concern has two parts:

1. recover missing relation labels in a partial/multi-label learning direction;
2. verify candidate relations with relation-conditioned visual evidence instead
   of trusting semantic similarity or object-pair co-occurrence.

A retrieved or semantically similar predicate may be a true latent relation, a
visually unsupported hallucination, or a conflict with the observed relation.
The training signal should therefore depend on whether the unobserved predicate
is supported by visual evidence in the current subject-object relation
instance.

## Proposed Innovation

Model each unobserved candidate predicate as a latent partial label candidate
rather than as an automatic hard negative. The method should first propose
plausible missing predicates, then verify whether each candidate has
relation-conditioned visual evidence before using it as soft multi-label
supervision.

For an observed triplet:

```text
(s, p_obs, o)
```

and an unobserved candidate predicate `q`, estimate an evidence reliability
score:

```text
r_evr(s, o, p_obs, q, I) = visual evidence reliability for q in this relation instance
w_neg = 1 - r_evr
```

The intended supervision is continuous:

```text
soft latent-positive target  = r_evr
negative reliability weight = w_neg
```

This is not a hand-written compatibility rule system. The method should be
framed as evidence-guided partial-label recovery. Semantic embeddings may be
used to propose candidates or define text-only controls, but the main claim is
not predicate-only embedding margin learning.

The visual-evidence direction is now paper-agnostic: relation candidates should
be proposed first and then verified by relation-instance evidence. The target
setting is closed-set Visual Genome SGG with incomplete labels, where the
verifier decides whether a retrieved latent predicate is safe to recover as
partial supervision.

## First-Principle Paper Objective

The research objective is not to make a narrow diagnostic artifact pass. The
paper-level objective is to define and validate a relation evidence
representation for SGG missing-predicate recovery.

The first-principle premise is:

```text
predicate evidence is not object appearance;
predicate evidence is the visual state of a subject-object interaction
conditioned on a candidate predicate query.
```

For a candidate predicate `q`, the verifier should ask what evidence in the
current relation instance would make `q` true. This evidence can come from:

- subject tokens and object tokens;
- union-region tokens and local interaction regions;
- scene/context tokens when the relation needs context;
- relative geometry and optional depth, mask, pose, or part cues;
- candidate-conditioned token interactions rather than a fixed union feature.

The target method should therefore be:

```text
predicate-query relation evidence extraction
  -> relation-instance evidence score
  -> evidence-gated partial-label recovery
```

not:

```text
object-pair prior
  -> text similarity
  -> deterministic promote/suppress rule
```

The approved narrow verifier-diagnostic artifact/checker is only an engineering
guardrail for provenance, split safety, identity preservation, and shortcut
detection. It is not the strategic research target and must not substitute for
designing a stronger predicate-aware visual verifier.

## Visual Relation Representation Probe

The current frozen CLIP patch-pooling verifier is an implementation audit
baseline, not a strong visual-evidence mechanism. A grounded VLM is only an
exploratory probe here: mark the subject and object boxes in the image, ask
whether candidate predicate `q` is visually supported for that marked pair, and
test whether the VLM response or score-drop behavior contains an effective
relation representation signal. This is not the proposed method, not an
approved VLM-distillation route, and not a training target.

For interpretability, the desired visualization is not a raw attention map.
The preferred diagnostic is an occlusion or patch-deletion heatmap where a
region is considered evidence only if masking it lowers the candidate relation
support score. Heatmaps may help explain or debug the verifier, but they are
not sufficient claim evidence without quantitative controls.

## Target SGG Setting

- Task: PredCls first, with SGCls/SGDet treated as later stress tests only
  after the PredCls evidence chain is validated.
- Dataset: Visual Genome.
- Candidate baseline: observed-only SGG training/evaluation under unchanged
  VG labels and evaluator semantics. Any external baseline must be described as
  checkpoint-backed, implementation-audit, or deferred reproduction according
  to `AGENTS.md`.

## Expected Mechanism

The method should reduce the damage caused by false negatives in incomplete VG
annotations. A visually and semantically reliable unobserved predicate should
receive weaker negative pressure or soft positive support, while visually
unsupported or conflicting candidates should remain reliable negatives.

Expected behavior:

- relation candidates are proposed with high recall, not with final precision;
- visually supported candidates are promoted as soft latent labels only for the
  specific relation instance;
- candidates without relation-conditioned visual support remain negatives or
  low-confidence labels;
- hidden or co-valid predicates for the same object pair should rank higher;
- tail/body predicates should benefit more than head predicates if they are
  under-annotated;
- standard SGG metrics should not collapse;
- gains should not be explainable by object-pair co-occurrence alone;
- visual evidence controls should matter.

## Core Visual Evidence Gap

The current method route has a solid partial-label recovery frame, but the
visual evidence module is not yet strong enough for an AAAI-level claim. A static
union feature, mean-pooled CLIP patch score, or visual-language compatibility
score is not sufficient to show relation evidence. The key missing mechanism is
a predicate-aware relation evidence verifier:

```text
candidate predicate q
  -> query subject/object/union/context tokens
  -> integrate geometry or optional depth/mask/pose cues
  -> output whether this relation instance visually supports q
```

The verifier must be tested before full training. It should show that factual
relation candidates score higher than relation-breaking counterfactuals, remain
stable under relation-preserving perturbations, and retain signal after
object-pair prior, text-only similarity, visual-ablation, and candidate-exposure
controls. Without this evidence, the method risks being interpreted as
partial-label reweighting with heuristic candidates and weak CLIP scores.

The desired upgraded method story is:

```text
learned predicate-aware relation evidence verifier
+ evidence-gated partial-label recovery
```

rather than:

```text
CLIP/text compatibility + partial-label reweighting
```

This verifier must be designed as the core contribution. A claim-supporting
version should include a concrete mechanism such as predicate-query
cross-attention over subject/object/union/context tokens, role-aware object-pair
conditioning, relation-breaking and relation-preserving counterfactual
objectives, and residual controls against text, object-pair frequency, and
candidate exposure. If available features cannot support those tests, the
method should be redesigned rather than narrowed into a weak proxy.

## Candidate Core Method: PARE-V

Working name: Predicate-Aware Relation Evidence Verifier, abbreviated
`PARE-V`.

`PARE-V` is a train-only relation evidence verifier used to produce
relation-instance evidence scores for EG-PLR. It is not a new rule table and it
does not train by declaring every unobserved predicate negative.

For each marked relation instance `i = (image, subject box, object box)` and
candidate predicate `q`, construct:

```text
x_i = subject/object/union/context visual tokens + role geometry
e_q = candidate predicate query embedding
z_iq = predicate-query evidence representation
s_iq = verifier score in [0, 1]
```

The preferred architecture is a small predicate-query cross-attention verifier:

```text
q_query = MLP(predicate_embedding(q), subject_role, object_role, geometry)
evidence_slots = CrossAttention(q_query, subject/object/union/context tokens)
z_iq = MLP(evidence_slots, geometry, role features)
s_iq = sigmoid(score_head(z_iq))
```

The relation evidence tokens should come from the current visual instance. Text
embeddings may initialize `predicate_embedding(q)` or support candidate
proposal, but the final score must depend on the visual tokens and must fail the
visual-ablation and prior/text residual controls if visual evidence is absent.

The verifier learning principle is positive-unlabeled plus counterfactual
evidence, not closed-world predicate classification:

- observed `(i, p_obs)` is a reliable factual positive for verifier training;
- unobserved `(i, q)` is unlabeled, not a negative;
- relation-breaking counterfactuals for `(i, p_obs)` are reliable negatives or
  margin-lower examples because the queried predicate is unchanged while the
  relation evidence is removed, mismatched, or role-corrupted;
- relation-preserving perturbations should keep the score stable.

This gives the method a more natural route than text-margin learning:

```text
learn what visual evidence supports predicate q
without using missing VG labels as negative labels for q
```

The downstream EG-PLR target remains:

```text
soft_target(i, q) = PARE-V(i, q)
negative_weight(i, q) = 1 - PARE-V(i, q)
```

but only after `PARE-V` passes the verifier diagnostic gate.

## Non-Goals

- Do not claim official reproduction of PE-Net, RA-SGG, RelTR, EGTR,
  or other baselines without checkpoint/config/evaluator parity.
- Do not change Visual Genome labels, ground truth, evaluator semantics, or
  failure filtering.
- Do not claim open-vocabulary SGG unless explicitly tested.
- Do not present random initialization, tiny-slice smoke checks, or no-checkpoint
  runs as baseline evidence.
- Do not frame the method as manually curated rules or hard
  promote/suppress/ignore decisions.
- Do not frame predicate/text embedding distance as the main method. It is only
  a candidate-proposal or control signal unless visual relation evidence is
  shown to matter.
- Do not treat grounded VLM answers, prompt outputs, or heatmaps as
  claim-supporting evidence until the hypothesis, experiment spec, reviewer
  precheck, and Research Lead decision explicitly approve that use.

## Risks

- The reliability posterior may be a good offline verifier but a poor training
  signal.
- Learned visual features may still encode dataset co-occurrence priors.
- A weak verifier may simply reproduce language/object-pair priors instead of
  relation-conditioned visual evidence.
- Candidate-conditioned visual verification may be too weak, too expensive, or
  too noisy unless the verifier is trained and validated with strong controls.
- Hidden-positive proxies may not equal truly visible missing relations.
- Continuous partial-label targets may soften predicate ranking and hurt
  standard SGG metrics.
- Reviewer novelty may be challenged by RA-SGG-style partial annotation,
  PE-Net-style predicate prototypes, ReLIC-style semantic consistency, or
  generic evidence-verification methods unless the claim boundary is precise.
- The method may help hidden predicate-set recovery but fail to improve
  standard mR/R under the usual VG evaluation protocol.
