from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from pipeline_model_registry import MODEL_WISE_TYPES, models_without_native_importance


@dataclass(frozen=True)
class DatasetCase:
    name: str
    base_tag: str
    raw_payload: str
    base_features: str


DATASETS = {
    "expanded": DatasetCase(
        name="expanded",
        base_tag="expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz",
        raw_payload="data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl",
        base_features=(
            "data/processed/"
            "unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz.pkl"
        ),
    ),
    "original": DatasetCase(
        name="original",
        base_tag="0p3_30hz_0_30hz",
        raw_payload="data/processed/paper_raw_standardized_data_0p3_30.pkl",
        base_features="data/processed/unified_features_cut_bands_0p3_30hz_0_30hz.pkl",
    ),
}

MODEL_SET_BY_TYPE = {
    "LogReg": "logreg",
    "LDA": "lda",
    "GNB": "gnb",
    "KNN": "knn",
    "SVM": "svm",
    "RF": "rf",
    "ExtraTrees": "extratrees",
    "LGBM": "lgbm",
    "XGB": "xgb",
    "CatBoost": "catboost",
}

WINDOW_MODES = ("auto", "w30_s15", "w40_s20", "w60_s60")
CHANNEL_RULES = {
    "chcum60min10": {
        "mode": "cumulative",
        "cumulative": "0.60",
        "min_n": "10",
    },
    "chcum80min10": {
        "mode": "cumulative",
        "cumulative": "0.80",
        "min_n": "10",
    },
    "chelbowmin10": {
        "mode": "elbow_min10",
        "cumulative": "0.80",
        "min_n": "10",
    },
}
BAND_RULES = {
    "bandelbowmin3": None,
    "bandk3": "3",
    "bandk4": "4",
    "bandall": "999",
}


def parse_list(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def build_command(
    dataset: DatasetCase,
    model_type: str,
    window_mode: str,
    channel_rule: str,
    band_rule: str,
    *,
    n_candidates: int,
    base_seed: int,
    ens_num: int,
    tag_suffix: str,
) -> tuple[list[str], str]:
    if model_type in models_without_native_importance():
        raise ValueError(
            f"{model_type} requires the bounded train-CV feature-setting runner; "
            "do not run it through the native-importance path."
        )

    channel_config = CHANNEL_RULES[channel_rule]
    band_k = BAND_RULES[band_rule]
    suffix = f"_{tag_suffix}" if tag_suffix else ""
    model_set = MODEL_SET_BY_TYPE[model_type]
    run_tag = (
        f"modelwise_nodrop_balacc_{dataset.name}_{model_set}_{window_mode}_{channel_rule}_{band_rule}_"
        f"current_n{n_candidates}_seed{base_seed}{suffix}"
    )
    summary_path = (
        PROJECT_ROOT
        / "data"
        / "processed"
        / f"drop_compare_summary_{dataset.base_tag}_{run_tag}.csv"
    )
    cmd = [
        sys.executable,
        "-W",
        "ignore",
        str(PROJECT_ROOT / "scripts" / "run_drop_mode_comparison.py"),
        "--raw-payload",
        dataset.raw_payload,
        "--base-features",
        dataset.base_features,
        "--base-tag",
        dataset.base_tag,
        "--run-tag",
        run_tag,
        "--model-set",
        model_set,
        "--primary-metric",
        "balanced_accuracy",
        "--drop-modes",
        "none",
        "--channel-select-mode",
        channel_config["mode"],
        "--channel-cumulative",
        channel_config["cumulative"],
        "--channel-min-n",
        channel_config["min_n"],
        "--n-candidates",
        str(n_candidates),
        "--base-seed",
        str(base_seed),
        "--param-profile",
        "current",
        "--boosting-rounds",
        "500",
        "--early",
        "45",
        "--ens-num",
        str(ens_num),
        "--overfit-penalty-weight",
        "0.58",
        "--candidate-selection-rule",
        "gate_additive",
        "--candidate-min-val-acc",
        "0.76",
        "--candidate-max-gap",
        "0.12",
        "--candidate-min-train-acc",
        "0.84",
        "--candidate-gap-scale",
        "0.30",
        "--candidate-val-std-scale",
        "0.20",
        "--skip-final-test",
        "--ensemble-min-val-delta",
        "0.08",
        "--ensemble-max-gap",
        "0.12",
        "--ensemble-max-per-model-type",
        "0",
    ]
    if window_mode != "auto":
        cmd.extend(["--config-overrides", f"none:{window_mode}"])
    if band_k is not None:
        cmd.extend(["--manual-band-k", f"none:{band_k}"])
    return cmd, str(summary_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Run model-wise no-channel-drop train-CV batches for models that "
            "support the current native-importance feature-selection path."
        )
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--datasets", default="expanded", help="Comma-separated: expanded,original.")
    parser.add_argument(
        "--models",
        default="LogReg",
        help="Comma-separated model names, e.g. LogReg,LDA,SVM,RF,ExtraTrees,LGBM,XGB,CatBoost.",
    )
    parser.add_argument(
        "--windows",
        default="auto",
        help=(
            "Comma-separated window configs. Use 'auto' to run the existing Step1 "
            "window/step search over every config in the feature DB."
        ),
    )
    parser.add_argument("--channel-rules", default=",".join(CHANNEL_RULES), help="Comma-separated channel rules.")
    parser.add_argument("--band-rules", default=",".join(BAND_RULES), help="Comma-separated band rules.")
    parser.add_argument("--n-candidates", type=int, default=25)
    parser.add_argument("--base-seed", type=int, default=42)
    parser.add_argument("--ens-num", type=int, default=3)
    parser.add_argument("--tag-suffix", default="")
    args = parser.parse_args()

    datasets = parse_list(args.datasets)
    models = parse_list(args.models)
    window_modes = parse_list(args.windows)
    channel_rules = parse_list(args.channel_rules)
    band_rules = parse_list(args.band_rules)

    unknown_datasets = [item for item in datasets if item not in DATASETS]
    unknown_models = [item for item in models if item not in MODEL_WISE_TYPES]
    unknown_windows = [item for item in window_modes if item not in WINDOW_MODES]
    unknown_channel_rules = [item for item in channel_rules if item not in CHANNEL_RULES]
    unknown_band_rules = [item for item in band_rules if item not in BAND_RULES]
    if unknown_datasets or unknown_models or unknown_windows or unknown_channel_rules or unknown_band_rules:
        raise ValueError(
            "Unknown values: "
            f"datasets={unknown_datasets}, models={unknown_models}, windows={unknown_windows}, "
            f"channel_rules={unknown_channel_rules}, band_rules={unknown_band_rules}"
        )

    env = os.environ.copy()
    env["PYTHONWARNINGS"] = "ignore"
    env.setdefault("MPLCONFIGDIR", tempfile.gettempdir())

    for dataset_name in datasets:
        dataset = DATASETS[dataset_name]
        for model_type in models:
            for window_mode in window_modes:
                for channel_rule in channel_rules:
                    for band_rule in band_rules:
                        try:
                            cmd, summary_path = build_command(
                                dataset,
                                model_type,
                                window_mode,
                                channel_rule,
                                band_rule,
                                n_candidates=args.n_candidates,
                                base_seed=args.base_seed,
                                ens_num=args.ens_num,
                                tag_suffix=args.tag_suffix,
                            )
                        except ValueError as exc:
                            raise SystemExit(str(exc)) from None
                        if not args.dry_run and (PROJECT_ROOT / summary_path).exists():
                            print(f"Skipping completed model-wise batch: {summary_path}", flush=True)
                            continue
                        print("\n" + "#" * 100, flush=True)
                        print(
                            f"Model-wise no-drop train-CV: {dataset.name}, {model_type}, "
                            f"{window_mode}/{channel_rule}/{band_rule}, n_candidates={args.n_candidates}, "
                            f"seed={args.base_seed}",
                            flush=True,
                        )
                        print(" ".join(cmd), flush=True)
                        if not args.dry_run:
                            subprocess.run(cmd, cwd=PROJECT_ROOT, check=True, env=env)


if __name__ == "__main__":
    main()
