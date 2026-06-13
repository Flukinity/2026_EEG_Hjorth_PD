# Julia/Python Bilingual Preprocessing Plan

This is a planning note, not approval to rewrite the pipeline.

## Why Consider Julia

The memory-heavy part of this project is the continuous EEG preprocessing and
feature-artifact generation stage. Once Hjorth features are extracted, arrays
become much smaller and Python/scikit-learn is appropriate for model-wise
selection, evaluation, and reporting.

Julia may help if we implement streaming or chunked signal processing kernels
that avoid large pandas/DataFrame materialization. The goal would be lower peak
RAM, not a change in scientific behavior.

## Boundary Recommendation

Keep Python as the orchestration and modeling layer:

- payload registry and tags;
- split and leakage checks;
- model-wise CV and final evaluation;
- report generation.

Use Julia only as an optional artifact builder for:

- per-subject continuous signal processing;
- window-level artifact scoring;
- retained-window mask export;
- Hjorth feature matrix generation.

Do not use Julia to change:

- label definitions;
- split logic;
- frequency/filter policy;
- artifact-QC thresholds;
- train/test fitting boundaries;
- Hjorth formulas;
- feature layout;
- model selection or metrics.

## Interchange Format

Preferred output contract:

- feature DB in a Python-readable format;
- QC summaries as CSV/Parquet-like tables;
- thresholds/scaler metadata as JSON;
- feature layout metadata with bands, channels, Hjorth parameter order, and
  window/step config.

Use a format that both languages can read without custom object pickles when
possible. Candidate formats:

- Arrow/Feather for tabular metadata and QC reports;
- HDF5/JLD2 or NumPy-compatible binary artifacts for dense arrays;
- JSON for config/provenance.

For the immediate project, preserving compatibility with existing Python pickle
feature DBs may still be necessary. If Julia is added, generate a small Python
adapter that reads Julia artifacts and writes the existing feature DB contract.

## Julia Implementation Rules

Based on Julia official performance guidance:

- put performance-critical code inside functions;
- avoid untyped global variables;
- measure allocations, not only runtime;
- preallocate outputs when sizes are known;
- avoid abstractly typed containers;
- use views or in-place kernels where possible;
- process subject-by-subject or config-by-config rather than loading every
  intermediate into RAM.

## Validation Before Any Real Run

1. Freeze the current Python builder commit.
2. Create a tiny synthetic payload with known shape.
3. Run Python builder and Julia builder on the same input.
4. Compare:
   - retained window counts;
   - feature matrix shape;
   - feature layout order;
   - finite-value checks;
   - a numeric tolerance comparison for at least one band/window config.
5. Run one real-subject smoke comparison.
6. Only then run multi-subject feature generation.

## Suggested Phases

### Phase J0 - No Rewrite

Use the current Python builder with `--artifact-qc-mode
robust_window_qc_standard`. This is the safest immediate path.

### Phase J1 - Streaming Python First

Before adding Julia, reduce Python peak RAM by:

- building one config at a time;
- writing partial artifacts;
- avoiding pandas for dense signal arrays;
- deleting large arrays and running `gc.collect()` at known boundaries.

This may solve enough of the RAM problem without adding another language.

### Phase J2 - Julia Prototype

Prototype Julia only for a tiny artifact builder. Keep Python responsible for
validating output and writing the existing feature DB format.

### Phase J3 - Optional Formal Julia Builder

Promote Julia only if parity tests pass and peak RAM improves meaningfully.

## References

- Julia Performance Tips:
  https://docs.julialang.org/en/v1/manual/performance-tips/
- PythonCall / JuliaCall documentation:
  https://juliapy.github.io/PythonCall.jl/stable/
- Arrow.jl manual:
  https://arrow.apache.org/julia/dev/manual/
- JLD2 documentation:
  https://juliaio.github.io/JLD2.jl/stable/

