from __future__ import annotations

import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import label_to_binary, normalize_payload

from pipeline_cli_args import parse_manual_band_rerun_args
from pipeline_io import load_pickle
from pipeline_manual_band_rerun import run_one
from pipeline_model_registry import set_enabled_models
from pipeline_runtime import configure_runtime
from pipeline_tagging import parse_list

configure_runtime()

SUMMARY_SORT_COLUMNS = ["ensemble_cv_acc", "test_acc"]


def main() -> None:
    args = parse_manual_band_rerun_args()
    if not args.allow_final_test:
        raise RuntimeError(
            "This legacy manual-band rerun evaluates the held-out final test. "
            "Use train-CV-only scripts during tuning/model selection, or add "
            "--allow-final-test only after the full pipeline is frozen."
        )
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
