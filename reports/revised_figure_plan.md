# Revised Figure Plan

Last updated: 2026-06-10

This plan replaces the previous group-based `(2 + 2 + 2 + 1) x 2` idea. It
should be implemented only after the model-wise train-CV pipelines are frozen.

## Rationale

The final experiment should not choose window/step, channels, or bands for
artificial model groups. Each classifier should receive its own train-CV-only
pipeline selection. Figures should therefore emphasize:

- model-wise selected configurations;
- family-colored comparison tables;
- selected window/channel/band patterns across models;
- final per-model performance ranking.

## Proposed Structure

Use one figure block per dataset condition.

### Original / Paper-Like Dataset

1. Model-wise window/step heatmap or summary matrix.
2. Model-wise channel-count and band-count selection summary.
3. Per-model train-CV performance ranking table.
4. Optional within-model ensemble / cross-model ensemble sensitivity table if
   explicitly run.

### Expanded Dataset

5. Model-wise window/step heatmap or summary matrix.
6. Model-wise channel-count and band-count selection summary.
7. Per-model train-CV performance ranking table.
8. Optional within-model ensemble / cross-model ensemble sensitivity table if
   explicitly run.

### Final Held-Out Evaluation

After freeze approval only:

9. Original dataset held-out evaluation table for frozen per-model candidates.
10. Expanded dataset held-out evaluation table for frozen per-model candidates.

## Implementation Notes

- Do not generate held-out-test figures until all model-wise selections are
  frozen.
- Plot model families by color rather than by separate forced groups:
  - Linear/discriminant: LogReg, shrinkage LDA.
  - Probabilistic/instance-based: GaussianNB, KNN.
  - Kernel: SVM.
  - Bagged/randomized trees: RF, ExtraTrees.
  - Boosted trees: LGBM, XGB, CatBoost.
- If a cross-model ensemble is run, label it as secondary/sensitivity rather
  than the primary model-selection result.
- Legacy Figure 1-10 scripts/captions should not be reused without updating
  source paths, labels, and assumptions.
