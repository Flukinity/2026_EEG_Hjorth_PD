from __future__ import annotations

import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from pipeline_cli_args import parse_saved_ensemble_eval_args
from pipeline_io import load_pickle
from pipeline_runtime import configure_runtime
from pipeline_saved_ensemble_eval import (
    SUMMARY_SORT_COLUMNS,
    build_default_variants,
    params_from_candidate_table,
    run_variant,
)

configure_runtime()


def main() -> None:
    args = parse_saved_ensemble_eval_args()
    if not args.allow_final_test:
        raise RuntimeError(
            "This legacy saved-ensemble evaluator evaluates the held-out final test. "
            "Use train-CV-only scripts during tuning/model selection, or add "
            "--allow-final-test only after the full pipeline is frozen."
        )
    root = args.processed_dir
    candidate_df = pd.read_csv(root / f"step4_candidate_scores_{args.tag}.csv")
    params_by_model = params_from_candidate_table(candidate_df)

    variants = build_default_variants()
    rows = []
    for variant in variants:
        print(f"Running ensemble variant: {variant['name']}", flush=True)
        rows.append(run_variant(args, candidate_df, params_by_model, variant))
    summary = pd.DataFrame(rows).sort_values(SUMMARY_SORT_COLUMNS, ascending=False)
    output_tag = args.output_tag or args.tag
    out = root / f"ensemble_variant_summary_{output_tag}.csv"
    summary.to_csv(out, index=False)
    print("\nEnsemble variant summary")
    print(summary.to_string(index=False), flush=True)
    print(f"\nSaved: {out}", flush=True)


if __name__ == "__main__":
    main()
