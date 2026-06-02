# Expanded GB3 Step 0-2 Audit

This audit follows `reports/expanded_gb3_pipeline_order_plan.md`. It uses saved
artifacts and train-CV summaries only for tuning interpretation. Held-out test
columns may exist in old summary files, but they are not used here for
selection.

## Step 0. Artifact Audit

Payload snapshot:

- `reports/payload_snapshots/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.json`

Current artifact read:

- Dataset condition: expanded Iowa-train / Jim-UNM-test.
- Raw payload: `data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl`.
- Notes in snapshot: MNE FIR 0.3-30 Hz filter, then site-wise channel-wise
  robust scaling.
- Unit alignment in snapshot: Iowa input scale `1e6`, Jim input scale `1`.
- Sampling rate: 500 Hz.
- Common channels: 59.
- Train site: Iowa expanded rebuilt.
- Train subjects: 98, with HC=49 and PD=49.
- Held-out test site: Jim/UNM expanded rebuilt.
- Held-out test subjects: 56, with HC=28 and PD=28.
- Train sample length range: 60,280 to 171,350, median 75,700.
- Test sample length range: 36,501 to 302,001, median 97,001.

Step 0 status:

- Artifact metadata is internally consistent for the expanded GB3 tuning pass.
- No preprocessing, label, split, feature, metric, or threshold changes were
  made in this audit.

## Step 1. Window/Step Review

Available saved Step 1 files are already tied to recursive drop conditions.
Therefore they are useful diagnostics, but they are not a pure no-drop upstream
window/step sweep.

Saved train-CV summaries:

| Condition | Top config | Mean CV | Mean gap | Mean selection score | Mean segments/subject |
| --- | --- | ---: | ---: | ---: | ---: |
| recdrop4, k3 | `w50_s50` | 0.7869 | 0.2131 | 0.7096 | 2.8061 |
| recdrop5, k3 | `w60_s45` | 0.7892 | 0.2108 | 0.7128 | 2.8265 |
| recdrop6, k3 | `w60_s45` | 0.7960 | 0.2040 | 0.7219 | 2.8265 |
| recdrop7, k3 | `w60_s45` | 0.7997 | 0.2003 | 0.7269 | 2.8265 |

Interpretation:

- `w60_s45` is stable across recdrop5/6/7 saved diagnostics.
- `w60_s45` also avoids the very dense small-step regime.
- Because Step 1 files are drop-conditioned, `w60_s45` is a strong candidate
  for the next pass but should be described as supported by saved diagnostics,
  not as a newly rerun pure upstream sweep.

## Step 2. Adversarial Drop Review

Recursive adversarial channel order:

- `P1`, `P2`, `P3`, `POz`, `P5`, `P4`, `Fp1`

Relevant adversarial site AUC from saved recursive diagnostics:

- Before round 5 drop, mean AUC was about 0.694.
- Before round 6 drop, mean AUC was about 0.638.
- Before round 7 drop, mean AUC was about 0.628.
- Final saved per-config AUC after recursive drop7 included `w60_s45` AUC
  around 0.551.

Train-CV drop comparison from saved summaries:

| Condition | Config | Channels selected | Bands | Best candidate val | Best candidate gap | Ensemble CV | Ensemble CV std |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| recdrop4, k3 | `w50_s50` | 33 | 6-8, 22-24, 4-6 Hz | 0.7763 | 0.0783 | 0.7658 | 0.1024 |
| recdrop5, k3 | `w60_s45` | 29 | 6-8, 4-6, 24-26 Hz | 0.7963 | 0.0226 | 0.7963 | 0.1577 |
| recdrop6, k3 | `w60_s45` | 31 | 6-8, 4-6, 24-26 Hz | 0.7853 | 0.0311 | 0.7853 | 0.1166 |
| recdrop7, k3 | `w60_s45` | 30 | 6-8, 4-6, 24-26 Hz | 0.7853 | 0.0311 | 0.7653 | 0.1504 |

Interpretation:

- Using train-CV only, recdrop5 is the best mean-CV candidate among the saved
  k3 drop summaries, but its ensemble CV standard deviation is high.
- recdrop6 has slightly lower mean CV but lower CV standard deviation and still
  low candidate gap.
- recdrop5 and recdrop6 are the sensible next candidates for controlled
  channel/band comparison.
- recdrop7 looks less attractive for GB3 under train-CV because it does not
  improve mean CV and removes more channels.

## Important Pipeline Issue Found

The existing `feature_subset_sweep.py` assumes the feature DB still contains a
full ordered band axis. Many available recdrop5/recdrop6 feature DBs are already
band-cut downstream files. Running that sweep directly on a band-cut file can
mislabel the band axis and produce a logically different comparison.

Action needed before Step 3:

- Use an all-band feature DB for channel/band sweeps, or rebuild all-band
  drop-specific features from the approved raw payload.
- Do not run channel/band sweeps on already band-cut files unless the script is
  made aware of the selected original band names.

## Next Recommended Action

Do a controlled Step 3/4 comparison for recdrop5 vs recdrop6:

1. Rebuild or locate all-band drop-specific feature DBs for recdrop5 and
   recdrop6.
2. Compare channel rules under `w60_s45`.
3. Compare band counts/rules only after channel rule is fixed.
4. Then proceed to GB3 hyperparameter tuning with `gate_additive` primary and
   `multiplicative` sensitivity.
