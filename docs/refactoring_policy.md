# Refactoring Policy

## Safe Refactors

These may be proposed and implemented when they are behavior-preserving:

- Move duplicated notebook code into shared utilities.
- Rename local variables for clarity without changing saved artifact names or public APIs.
- Add comments documenting non-obvious indexing, split aliases, or unit conversion.
- Add lightweight tests for existing behavior.
- Add command-line wrappers that reproduce existing notebook steps.
- Improve memory cleanup without changing outputs.
- Add documentation, templates, and checklists.

## Unsafe Refactors Requiring Approval

Ask before changing:

- Label definition or label parsing.
- Cohort inclusion/exclusion logic.
- Train/test split logic or patient grouping.
- Feature definition, Hjorth calculation, derivative scaling, band definitions, channel indexing, or window/step grid.
- Preprocessing order, scaler fit scope, filtering parameters, or unit assumptions.
- Metric definitions, threshold selection, voting strategy, or model-selection criteria.
- Any code path that could change reported results.
- Any shortcut that changes the research logic.

## Validation Required Before/After Refactoring

Before:

- Identify the behavior expected to remain unchanged.
- Identify affected files and artifacts.
- Run or define a lightweight baseline check.

After:

- Run relevant unit tests or smoke tests.
- Compare key output shapes, subject counts, label counts, feature layout, and metrics where feasible.
- Document any intentional differences.
- If results changed unexpectedly, stop and ask the user before continuing.

## Suggested Cadence

- Daily: collect maintainability issues without necessarily fixing them.
- Every 2-3 work sessions: propose small behavior-preserving refactors.
- After major results: freeze scripts for tables/figures.
- Before final reporting: run end-to-end reproducibility check.

