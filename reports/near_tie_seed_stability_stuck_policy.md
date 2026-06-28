# Near-Tie Seed-Stability Stuck Job Policy Note

Date: 2026-06-24

## What Happened

The approved near-tie seed-stability run started from
`reports/near_tie_seed_stability_targets.csv` with two additional seeds
(`123`, `2026`) for 43 target rows, for 86 jobs total.

Progress before interruption:

- Completed jobs: 64 / 86
- Last completed job:
  - `expanded_global RF w20_s5/chelbowmin10/bandelbowmin3 seed=2026`
- Interrupted job:
  - `expanded_global RF w20_s5/chelbowmin10/bandk3 seed=123`
- Progress status recorded as:
  - `stuck_timeout_killed`
- Progress file:
  - `reports/near_tie_seed_stability_actual_progress.csv`
- Log file:
  - `reports/near_tie_seed_stability_actual_run.log`

## Why It Was Stopped

Prior RF stability jobs in this batch took roughly 33-39 minutes each. The
interrupted RF job ran for more than 12 hours without producing its expected
summary CSV. The log grew to approximately 4.7GB and consisted of repeated
scikit-learn parallel warnings, with no completed summary output.

This was treated as an execution failure/stuck job rather than ordinary slow
training. The process was killed after user approval.

## Leakage / Scientific Policy Status

- Held-out final test remained skipped.
- No model-selection rule, metric, label definition, split logic, preprocessing
  behavior, feature definition, or clinical assumption was changed.
- The interrupted job should not be counted as a completed stability result.
- Existing completed stability rows remain valid train-CV outputs.

## Before Resuming

Do not blindly rerun from job 65, because the same RF target may hang again and
recreate a multi-GB warning log.

Approved next-step policy:

1. Quarantine the stuck target:
   `expanded_global RF w20_s5/chelbowmin10/bandk3 seed=123`.
2. Also quarantine the paired `seed=2026` job for the same target for symmetry,
   so the target is not partially represented in stability summaries.
3. Continue remaining non-quarantined jobs from job index 65 with
   `--skip-target-indices 32`.
4. Add a hard wall-time timeout of 300 minutes per job. This is based on prior
   local runs: the longest previous model-wise/stability jobs were below five
   hours, and normal RF jobs in this batch were about 33-39 minutes.
5. If any future job exceeds 300 minutes, record `timeout_killed`, continue the
   batch, and treat that target as an execution-feasibility risk rather than a
   performance result.
6. If RF stability is still needed for this quarantined target, rerun it later under a
   separate timeout-controlled RF-specific plan, with warning suppression and a
   hard wall-time limit.

Resume command shape:

```bash
.venv/bin/python scripts/run_near_tie_seed_stability_targets.py \
  --batch-start 65 \
  --skip-target-indices 32 \
  --timeout-minutes 300 \
  --log reports/near_tie_seed_stability_resume_timeout300.log \
  --progress reports/near_tie_seed_stability_actual_progress.csv
```

## Current Interpretation

The stuck RF row is an execution feasibility issue. It should be reported as a
runtime/reproducibility risk for that specific target, not as evidence that the
model performs poorly or well.

The paired `seed=2026` job for target 32 is not a model failure; it is skipped
only because the target-level stability check is quarantined after seed 123
became infeasible.

## Large Log Handling

The 4.7GB log from the interrupted run mostly contains repeated sklearn
parallel warnings after the stuck job started. The useful information is
already captured in:

- `reports/near_tie_seed_stability_actual_progress.csv`
- this policy note
- the saved summary CSVs for completed jobs

The large raw log can be truncated after this note is saved, because it is not
expected to add meaningful root-cause information beyond the repeated warning
pattern and it creates disk/reproducibility risk.
