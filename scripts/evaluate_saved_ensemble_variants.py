from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from pipeline_io import load_pickle
from pipeline_saved_ensemble_eval import (
    SUMMARY_SORT_COLUMNS,
    build_default_variants,
    params_from_candidate_table,
    run_variant,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate ensemble variants from saved candidate scores without rerunning hyperparameter search.")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--raw-payload", type=Path, default=Path("data/processed/paper_raw_standardized_data_0p3_30.pkl"))
    parser.add_argument("--tag", default="0p3_30hz_0_30hz_drop7_cfg_w40_s20_full")
    parser.add_argument("--output-tag", default="", help="Optional output tag to avoid overwriting baseline variant files.")
    parser.add_argument("--feature-tag", default="0p3_30hz_0_30hz_drop7_cfg_w40_s20_q25")
    parser.add_argument("--config", default="w40_s20")
    parser.add_argument("--boosting-rounds", type=int, default=500)
    parser.add_argument("--early", type=int, default=45)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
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
