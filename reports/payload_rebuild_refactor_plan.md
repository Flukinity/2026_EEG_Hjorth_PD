# Payload Rebuild Refactor Plan

This plan is for refactoring payload rebuild internals without changing scientific behavior. It is not approval to change preprocessing, feature extraction, split, label, metric, threshold, or clinical assumptions.

## Goal

Make the payload rebuild code easier to review and safer to maintain while preserving byte-level or schema-level behavior for the same inputs and arguments.

## Current Scope

Primary scripts:

- `scripts/rebuild_paper_payload.py`
- `scripts/rebuild_expanded_iowa_train_payload.py`
- `scripts/make_swapped_expanded_payload.py`
- `scripts/upgrade_payload_schema.py`

Supporting code:

- `src/eeg_pd_hjorth/payload.py`
- `scripts/pipeline_cli_args.py`

## Current Behavior To Preserve

### `rebuild_paper_payload.py`

- Reads UNM/Jim and Iowa MATLAB files.
- Uses `UNM_FILENAMES` and `UnmVariant`.
- Normalizes channel name `pz` to `cpz` while reading MATLAB channel labels.
- Finds sorted common channels between UNM/Jim and Iowa.
- Excludes `cpz` by default unless `--include-cpz` is set.
- Drops subjects with any selected channel shorter than `min_required_len`.
- Treats condition index 0 as `PD`, all other conditions as `HC`.
- Truncates each subject to the shortest selected channel length.
- Applies MNE FIR bandpass filter to each subject before scaling.
- Applies site-wise global robust scaling across all channels and samples in each site.
- Writes train as UNM/Jim and test as Iowa.
- Preserves legacy `X_jim` and `X_iowa` aliases through `make_payload`.

### `rebuild_expanded_iowa_train_payload.py`

- Reads `master_df.pkl`.
- Selects balanced subject IDs separately for `jim` and `iowa` sessions.
- Uses the first label per subject.
- Maps labels containing `PD` to `PD`; all others to `HC`.
- Uses common valid non-metadata channels across selected subjects.
- Sorts rows by `time`.
- Multiplies Iowa rows by `--iowa-input-scale` and Jim rows by `--jim-input-scale`.
- Applies MNE FIR bandpass filter before scaling.
- Applies site-wise channel-wise robust scaling.
- Writes train as Iowa and test as Jim/UNM.
- Preserves legacy aliases through `make_payload`.

### `make_swapped_expanded_payload.py`

- Reads an existing payload with `X_iowa/y_iowa` and `X_jim/y_jim`.
- Creates a new payload with Iowa as train and Jim/UNM as test.
- Does not recompute preprocessing.

### `upgrade_payload_schema.py`

- Loads an older payload.
- Calls `normalize_payload`.
- Sets `schema_version = 2`.
- Optionally overwrites dataset/site metadata.
- Preserves legacy aliases.

## Non-Negotiable No-Change Areas

Do not change these without explicit user approval:

- Raw data source selection.
- UNM variant choice.
- Subject inclusion/exclusion rules.
- PD/HC label mapping.
- Train/test direction.
- Channel inclusion/exclusion.
- Channel sorting/order.
- Unit scaling.
- Filter type, cutoff, parameters, or order.
- Scaling order.
- Scaling formula, axis, or site boundary.
- Payload key names or legacy aliases.
- Dataset version strings used by downstream scripts.

## Important Refactor Risk

The two rebuild scripts use different scaling definitions:

- Paper payload: site-wise global robust scaling over all channels and samples.
- Expanded payload: site-wise channel-wise robust scaling.

Do not merge these into one generic function unless the mode is explicit and before/after validation proves identical outputs.

## Proposed Phases

### Phase 0. Baseline Snapshot

Create read-only snapshot utilities before changing internals.

Recommended snapshot fields:

- Payload top-level keys.
- `schema_version`, `dataset_version`, `fs`.
- `train_site`, `test_site`.
- Number of train/test subjects.
- Label counts.
- Common channel count and ordered channel list hash.
- Per-subject shapes.
- Per-split median/min/max sample lengths.
- First few subject/channel summary stats after preprocessing.
- Optional full SHA-256 hash for small output files only.

Validation command style:

```bash
.venv/bin/python scripts/audit_raw_payload.py <payload>
```

If a new snapshot script is added, it must be read-only.

### Phase 1. Extract Pure Diagnostics Only

Allowed changes:

- Move `summarize_split` and `summarize_site_stage` style printing into a helper module.
- Add type hints/docstrings.
- Keep printed values and payload output unchanged where feasible.

Validation:

- `py_compile`
- `--help` check
- Snapshot of rebuilt payload before/after if rebuild is run.

### Phase 2. Extract Payload-Independent Helpers

Allowed changes:

- Move safe list/metadata helpers such as metadata column constants.
- Move label count formatting.
- Move common payload save/load wrappers only if output protocol and path handling remain unchanged.

Not allowed in this phase:

- Filtering helpers.
- Scaling helpers.
- Subject selection helpers.
- Label mapping helpers.

Validation:

- Unit/smoke tests for helper return values.
- No rebuild required unless behavior-sensitive code is touched.

### Phase 3. Extract Paper-Specific Helpers

Allowed changes:

- Move MATLAB channel-name loading.
- Move MATLAB subject extraction.
- Keep `pz` to `cpz` normalization, condition-label mapping, short-subject dropping, truncation, and channel indexing identical.

Validation:

- Run extraction on the same raw inputs before/after and compare:
  - subject counts,
  - labels,
  - channel list,
  - per-subject shapes,
  - numeric arrays with `np.array_equal` before filtering/scaling if feasible.

Approval needed:

- Any change to `min_required_len`, condition handling, CPz handling, or channel order.

### Phase 4. Extract Expanded-Specific Helpers

Allowed changes:

- Move balanced subject ID selection.
- Move common valid channel detection.
- Move site row assembly.
- Keep `RandomState(seed)`, session matching, label mapping, metadata columns, row sort, and unit-scale multiplication identical.

Validation:

- Compare selected subject IDs, labels, channel list, row counts, per-subject shapes, and raw unit-aligned summary stats before/after.

Approval needed:

- Any change to balancing, session matching, subject label selection, metadata columns, or unit scaling.

### Phase 5. Extract Filtering And Scaling With Explicit Modes

This is the riskiest acceptable refactor phase.

Allowed only after Phases 0-4 are validated:

- Extract an MNE FIR filter wrapper if arguments and dtype conversions are identical.
- Extract scaling functions with explicit names:
  - `site_robust_scale_global`
  - `site_robust_scale_by_channel`

Do not replace one scaling mode with the other.

Validation:

- For representative payload rebuilds, compare output payload snapshots.
- For numeric arrays, prefer exact equality. If MNE/numpy introduces unavoidable tiny differences, require documented max absolute difference and user approval before accepting.

### Phase 6. Optional Tests

Lightweight tests that do not require expensive training:

- Test `make_payload`/`normalize_payload` alias behavior.
- Test label mapping on toy inputs.
- Test scaling helpers on small arrays, including zero-IQR behavior.
- Test channel-list preservation on toy inputs.
- Test payload snapshot function on a tiny fake payload.

Do not add tests that require raw data unless they are explicitly marked local/integration and skipped by default.

## Recommended Validation Targets

For paper-like payload:

- Baseline output: `data/processed/paper_raw_standardized_data_0p3_30.pkl`
- Rebuild check output should use a temporary path such as:
  - `data/processed/_refactor_check_paper_raw_standardized_data_0p3_30.pkl`

For expanded Iowa-train payload:

- Baseline output: `data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30.pkl`
- Rebuild check output should use a temporary path such as:
  - `data/processed/_refactor_check_expanded_iowa_train_jim_test_raw_rebuilt_0p3_30.pkl`

Do not overwrite canonical payloads during refactor validation.

## Approval Gates

Ask the user before:

- Running full payload rebuilds if they are slow or memory-heavy.
- Accepting any numeric difference in rebuilt payload arrays.
- Changing filter/scaling/subject selection/label logic.
- Deleting temporary validation payloads.
- Moving notebook cells or deleting historical code.

## First Proposed Batch

Batch P0:

1. Add a read-only payload snapshot script.
2. Run it on existing canonical payloads if present.
3. Save snapshot JSON files under `reports/payload_snapshots/`.
4. Do not modify rebuild internals yet.

Status: completed for the current baseline payloads:

- `reports/payload_snapshots/paper_raw_standardized_data_0p3_30.json`
- `reports/payload_snapshots/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30.json`
- `reports/payload_snapshots/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.json`

Batch P1:

1. Extract only diagnostic summary helpers.
2. Verify `py_compile`, `check_cli_help`, `check_pipeline_sanity`.
3. If rebuild validation is approved, rebuild to temporary outputs and compare snapshots.

Batch P2:

1. Extract paper-specific MATLAB read/extract helpers.
2. Rebuild paper payload to a temporary output.
3. Compare snapshot and selected numeric invariants.

Batch P3:

1. Extract expanded-specific subject/channel/site assembly helpers.
2. Rebuild expanded payload to a temporary output.
3. Compare snapshot and selected numeric invariants.

Batch P4:

1. Extract explicit filter/scaling helpers.
2. Rebuild both payloads to temporary outputs.
3. Compare snapshots and array-level equality.

Status: completed as Batch 39. Paper snapshot matched exactly after excluding the expected `payload_path` field. Expanded snapshot matched within tolerance after excluding `payload_path` and `notes`; the only observed numeric snapshot-stat difference was `1.52587890625e-05` in `/train/first_subject/max`.

## Stop Conditions

Stop and report if:

- Any baseline snapshot differs unexpectedly.
- Any selected subject IDs differ.
- Any label counts differ.
- Any channel order differs.
- Any per-subject shape differs.
- Any numeric payload array differs after a supposed behavior-preserving refactor.
- Any refactor would change preprocessing, filtering, scaling, split, or label behavior.
