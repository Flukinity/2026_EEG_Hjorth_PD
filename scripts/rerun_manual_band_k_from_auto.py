from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import label_to_binary, normalize_payload

from pipeline_io import load_pickle
from pipeline_manual_band_rerun import run_one
from pipeline_model_registry import set_enabled_models
from pipeline_tagging import parse_list


SUMMARY_SORT_COLUMNS = ["ensemble_cv_acc", "test_acc"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rerun model tuning/test using auto analysis but manual band top-k choices.")
    parser.add_argument("--processed-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--raw-payload", type=Path, default=Path("data/processed/paper_raw_standardized_data_0p3_30.pkl"))
    parser.add_argument("--base-tag", default="0p3_30hz_0_30hz")
    parser.add_argument("--model-set", choices=["gb3", "all6"], default="gb3")
    parser.add_argument("--source-run-tag", default="auto")
    parser.add_argument("--output-run-tag", default="manualk")
    parser.add_argument("--drop-modes", default="drop4,drop6,drop7")
    parser.add_argument("--manual-band-k", default="drop4:4,drop6:3,drop7:3")
    parser.add_argument("--config-overrides", default="", help="Optional per-drop config override, e.g. drop7:w40_s20.")
    parser.add_argument("--min-bands", type=int, default=3)
    parser.add_argument("--n-candidates", type=int, default=50)
    parser.add_argument("--base-seed", type=int, default=42)
    parser.add_argument("--boosting-rounds", type=int, default=500)
    parser.add_argument("--early", type=int, default=45)
    parser.add_argument("--ens-num", type=int, default=5)
    parser.add_argument("--overfit-penalty-weight", type=float, default=0.58)
    parser.add_argument("--ensemble-min-val-delta", type=float, default=0.08)
    parser.add_argument("--ensemble-max-gap", type=float, default=0.24)
    parser.add_argument("--ensemble-max-per-model-type", type=int, default=2)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    set_enabled_models(args.model_set)
    raw_payload = normalize_payload(load_pickle(args.raw_payload))
    y_train = label_to_binary(raw_payload["y_train"])
    y_test = label_to_binary(raw_payload["y_test"])
    results = [run_one(args, mode, y_train, y_test) for mode in parse_list(args.drop_modes)]
    summary = pd.DataFrame(results).sort_values(SUMMARY_SORT_COLUMNS, ascending=False)
    summary_path = args.processed_dir / f"drop_compare_summary_{args.base_tag}_{args.output_run_tag}.csv"
    summary.to_csv(summary_path, index=False)
    print("\nManual-k comparison summary", flush=True)
    print(summary.to_string(index=False), flush=True)
    print(f"\nSaved: {summary_path}", flush=True)


if __name__ == "__main__":
    main()
