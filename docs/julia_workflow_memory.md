# Julia Workflow Memory

Purpose: project-local memory for using Julia in this EEG/Hjorth/GSP project
without re-learning the same setup every session.

This file supplements `AGENTS.md`, `docs/decisions.md`, and active reports. It
does not define scientific policy.

## Why Julia Is Being Considered

- Immediate Hjorth pipeline: reduce RAM pressure during large continuous-signal
  preprocessing and feature artifact generation.
- Next project phase: graph signal processing from raw EEG may benefit from
  Julia's numerical-array performance and graph/signal-processing ecosystem.
- Python remains the orchestration, sklearn modeling, evaluation, and report
  layer unless explicitly changed.

## Current Recommendation

1. Keep the current Python feature builder as the reference implementation.
2. Add streaming/chunked Python improvements first when the goal is only RAM
   reduction.
3. Use Julia as a prototype artifact builder only after the Python output
   contract is frozen.
4. Promote Julia only if parity checks pass and peak RAM/runtime improve.

## Scientific Boundaries

Julia code must not change:

- labels;
- subject/site split logic;
- filter settings;
- artifact-QC policy;
- train/test fitting boundaries;
- Hjorth formulas;
- feature layout order;
- model selection logic;
- metric definitions.

If any of these would change, stop and ask the user.

## Output Contract For Julia Prototypes

Preferred Julia output should be Python-readable:

- dense feature arrays per config/split/subject;
- retained-window masks;
- QC summaries as CSV/Arrow-compatible tables;
- thresholds/scaler provenance as JSON;
- layout metadata: bands, channels, Hjorth or GSP feature order, window/step
  config, split labels, fit provenance.

For compatibility with existing Python modeling scripts, a Python adapter may
convert Julia artifacts into the existing `unified_features_cut_bands_*.pkl`
contract.

## Julia Performance Rules To Reuse

- Put performance-critical code inside functions.
- Avoid untyped globals.
- Use concrete element types, usually `Float32` or `Float64`.
- Preallocate output arrays when output size is known.
- Process subject-by-subject or config-by-config instead of materializing all
  intermediate windows.
- Use views/in-place operations where safe.
- Measure allocation as well as runtime.
- Keep file I/O streaming-friendly.

## Validation Checklist

Before using Julia output for real experiments:

1. Synthetic tiny payload parity check against Python.
2. One real-subject smoke check.
3. Compare retained-window counts.
4. Compare feature matrix shapes.
5. Compare feature layout order.
6. Compare numeric values within a documented tolerance.
7. Confirm no held-out test data were used for fit operations.
8. Record config, seed, Julia version, package versions, and artifact paths.

## Current Prototype Files

- `julia/hjorth_features.jl`
  - standard-library-only Hjorth feature prototype;
  - reads a numeric CSV matrix with channels as rows and samples as columns;
  - writes flattened `(channel, Hjorth)` feature rows.
- `scripts/check_julia_hjorth_parity.py`
  - creates a synthetic payload;
  - runs the Julia script if `julia` is available;
  - compares output to `eeg_pd_hjorth.features.compute_hjorth_params`.
- `scripts/check_julia_real_recording_smoke.py`
  - reads one real EEG recording through the existing Python raw reader;
  - writes a small channel-by-sample CSV slice;
  - runs the Julia Hjorth prototype;
  - compares output to the Python Hjorth reference.
- `scripts/build_unified_features_from_payload.py --hjorth-backend julia`
  - experimental feature-builder integration;
  - Python still handles payload loading, filtering, QC masks, feature DB
    assembly, and pickle output;
  - Julia computes window-level Hjorth rows for each filtered
    subject/band/config slice.

Current environment note:

- Julia was installed via Homebrew cask on 2026-06-13.
- Verified runtime: `julia version 1.12.6`.
- Synthetic parity check passed:
  `Julia/Python Hjorth parity OK: shape=(7, 12), max_abs_diff=1.110e-15`.
- Parity artifacts were written under `/private/tmp/eeg_hjorth_julia_parity`.
- Real-recording smoke passed on `data/interim/raw/PD1811.vhdr`:
  channels=8, samples=5000, fs=500, shape=(17, 24),
  max_abs_diff=`6.548e-11`.
  Artifacts were written under `/private/tmp/eeg_hjorth_julia_real_smoke`.
- Feature-builder backend smoke passed on a tiny synthetic payload:
  Python backend and Julia backend produced identical feature DB arrays
  (`max_abs_diff=0.000e+00`) for one config and two 2-Hz bands.
- Feature-builder backend smoke with primary artifact QC also passed:
  `--artifact-qc-mode robust_window_qc_standard` plus Python/Julia Hjorth
  backends produced identical retained feature DB arrays and matching
  rejected-window reports (`max_abs_diff=0.000e+00`) on the tiny synthetic
  payload.
- Real-payload backend smoke script added:
  `scripts/check_julia_real_payload_backend_smoke.py` creates a tiny payload
  from real BrainVision recordings, runs Python and Julia feature-builder
  backends with `robust_window_qc_standard`, and compares feature DBs plus QC
  rejected-window reports. Smoke passed with `max_abs_diff=0.000e+00` under
  `/private/tmp/eeg_hjorth_real_payload_backend_smoke_30k`.
  The one-subject-per-split QC retention pattern from this smoke is not
  scientifically interpretable; it is a backend/parity check only.
- Caution from real-payload smoke: the current 0-2 Hz Chebyshev feature-filter
  path emitted an overflow warning when cast to float32. This did not break
  Python/Julia parity, but should be inspected before formal rebuilds rather
  than silently treated as harmless.
- Follow-up diagnostic showed the warning is specific to direct-form
  Cheby2/filtfilt in the 0-2 Hz bank: direct-form filtering produced nonfinite
  values and float32 overflow risk, while equivalent SOS filtering did not.
- User approved the SOS implementation switch. After changing
  `cheby2_bandpass_filter()` to `sosfiltfilt`, real-payload backend smoke
  passed with no feature-filter overflow warning and Python/Julia Hjorth
  backends still matched exactly (`max_abs_diff=0.000e+00`).
- Homebrew emitted a `pkgconf`/`pkg-config` link conflict warning during
  install, but Julia itself linked and ran successfully.

## Useful References

- Julia Performance Tips:
  https://docs.julialang.org/en/v1/manual/performance-tips/
- PythonCall / JuliaCall:
  https://juliapy.github.io/PythonCall.jl/stable/
- Arrow.jl:
  https://arrow.apache.org/julia/dev/manual/
- JLD2:
  https://juliaio.github.io/JLD2.jl/stable/
