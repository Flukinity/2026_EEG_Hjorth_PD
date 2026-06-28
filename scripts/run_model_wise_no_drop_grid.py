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
    "expanded_legacy": DatasetCase(
        name="expanded",
        base_tag="expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz",
        raw_payload="data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl",
        base_features=(
            "data/processed/"
            "unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz.pkl"
        ),
    ),
    "expanded_global_qc": DatasetCase(
        name="expanded_global_rescue_qcfail",
        base_tag="expanded_trainfit_global_0p3_30_0_30hz_rescueqc_qcfail_excluded",
        raw_payload="data/processed/expanded_iowa_train_jim_test_raw_trainfit_global_0p3_30_uv_aligned_qcfail_excluded.pkl",
        base_features=(
            "data/processed/"
            "unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_rescueqc_sos_qcfail_excluded.pkl"
        ),
    ),
    "expanded_channel_qc": DatasetCase(
        name="expanded_channel_rescue_qcfail",
        base_tag="expanded_trainfit_channel_0p3_30_0_30hz_rescueqc_qcfail_excluded",
        raw_payload="data/processed/expanded_iowa_train_jim_test_raw_trainfit_channel_0p3_30_uv_aligned_qcfail_excluded.pkl",
        base_features=(
            "data/processed/"
            "unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_rescueqc_sos_qcfail_excluded.pkl"
        ),
    ),
    "expglob_qc": DatasetCase(
        name="expglob_rescue_qcfail",
        base_tag="expglob_rescue_qcfail",
        raw_payload="data/processed/expanded_iowa_train_jim_test_raw_trainfit_global_0p3_30_uv_aligned_qcfail_excluded.pkl",
        base_features=(
            "data/processed/"
            "unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_rescueqc_sos_qcfail_excluded.pkl"
        ),
    ),
    "expchan_qc": DatasetCase(
        name="expchan_rescue_qcfail",
        base_tag="expchan_rescue_qcfail",
        raw_payload="data/processed/expanded_iowa_train_jim_test_raw_trainfit_channel_0p3_30_uv_aligned_qcfail_excluded.pkl",
        base_features=(
            "data/processed/"
            "unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_rescueqc_sos_qcfail_excluded.pkl"
        ),
    ),
    "original_legacy": DatasetCase(
        name="original",
        base_tag="0p3_30hz_0_30hz",
        raw_payload="data/processed/paper_raw_standardized_data_0p3_30.pkl",
        base_features="data/processed/unified_features_cut_bands_0p3_30hz_0_30hz.pkl",
    ),
    "paper_global_qc": DatasetCase(
        name="paper_global_mildqc",
        base_tag="paper_trainfit_global_0p3_30_0_30hz_mildqc",
        raw_payload="data/processed/paper_raw_trainfit_global_0p3_30.pkl",
        base_features="data/processed/unified_features_cut_bands_paper_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl",
    ),
    "paper_channel_qc": DatasetCase(
        name="paper_channel_mildqc",
        base_tag="paper_trainfit_channel_0p3_30_0_30hz_mildqc",
        raw_payload="data/processed/paper_raw_trainfit_channel_0p3_30.pkl",
        base_features="data/processed/unified_features_cut_bands_paper_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl",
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

WINDOW_MODES = ("auto", "w20_s5", "w20_s10", "w20_s15", "w30_s15", "w40_s20", "w60_s60")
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
    param_profile: str,
    candidate_selection_rule: str,
    candidate_min_val_acc: float,
    candidate_max_gap: float,
    candidate_min_train_acc: float,
    candidate_gap_scale: float,
    candidate_val_std_scale: float,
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
        f"{param_profile}_{candidate_selection_rule}_n{n_candidates}_seed{base_seed}{suffix}"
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
        param_profile,
        "--boosting-rounds",
        "500",
        "--early",
        "45",
        "--ens-num",
        str(ens_num),
        "--overfit-penalty-weight",
        "0.58",
        "--candidate-selection-rule",
        candidate_selection_rule,
        "--candidate-min-val-acc",
        str(candidate_min_val_acc),
        "--candidate-max-gap",
        str(candidate_max_gap),
        "--candidate-min-train-acc",
        str(candidate_min_train_acc),
        "--candidate-gap-scale",
        str(candidate_gap_scale),
        "--candidate-val-std-scale",
        str(candidate_val_std_scale),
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
    parser.add_argument(
        "--datasets",
        default="expanded_global_qc",
        help=(
            "Comma-separated dataset cases. Formal QC-aligned cases include "
            "expanded_global_qc, expanded_channel_qc, expglob_qc, expchan_qc, "
            "paper_global_qc, paper_channel_qc. "
            "Legacy cases are expanded_legacy and original_legacy."
        ),
    )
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
    parser.add_argument("--n-candidates", type=int, default=60)
    parser.add_argument("--base-seed", type=int, default=42)
    parser.add_argument("--ens-num", type=int, default=3)
    parser.add_argument(
        "--param-profile",
        choices=["current", "mild_relax", "moderate_relax", "bounded_mild", "literature_bounded", "all6_regularized"],
        default="literature_bounded",
    )
    parser.add_argument(
        "--candidate-selection-rule",
        choices=["additive_current", "gate_additive", "multiplicative", "gate_ba_parsimony"],
        default="gate_ba_parsimony",
    )
    parser.add_argument("--candidate-min-val-acc", type=float, default=0.76)
    parser.add_argument("--candidate-max-gap", type=float, default=0.12)
    parser.add_argument("--candidate-min-train-acc", type=float, default=0.84)
    parser.add_argument("--candidate-gap-scale", type=float, default=0.30)
    parser.add_argument("--candidate-val-std-scale", type=float, default=0.20)
    parser.add_argument("--tag-suffix", default="")
    parser.add_argument(
        "--batch-start",
        type=int,
        default=0,
        help=(
            "Zero-based start index into the requested dataset/model/window/channel/band grid. "
            "Use with --batch-size to run long grids in durable chunks without changing policy."
        ),
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=0,
        help="Number of grid combinations to run from --batch-start. 0 means run the full requested grid.",
    )
    args = parser.parse_args()
    if args.batch_start < 0:
        raise ValueError("--batch-start must be >= 0")
    if args.batch_size < 0:
        raise ValueError("--batch-size must be >= 0")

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

    grid_items = [
        (dataset_name, model_type, window_mode, channel_rule, band_rule)
        for dataset_name in datasets
        for model_type in models
        for window_mode in window_modes
        for channel_rule in channel_rules
        for band_rule in band_rules
    ]
    total_items = len(grid_items)
    if args.batch_size:
        batch_stop = min(args.batch_start + args.batch_size, total_items)
    else:
        batch_stop = total_items
    selected_items = grid_items[args.batch_start:batch_stop]
    print(
        f"Requested grid combinations: {total_items}; running indices "
        f"[{args.batch_start}, {batch_stop}) = {len(selected_items)} combinations.",
        flush=True,
    )

    for absolute_idx, (dataset_name, model_type, window_mode, channel_rule, band_rule) in enumerate(
        selected_items, start=args.batch_start
    ):
        dataset = DATASETS[dataset_name]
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
                param_profile=args.param_profile,
                candidate_selection_rule=args.candidate_selection_rule,
                candidate_min_val_acc=args.candidate_min_val_acc,
                candidate_max_gap=args.candidate_max_gap,
                candidate_min_train_acc=args.candidate_min_train_acc,
                candidate_gap_scale=args.candidate_gap_scale,
                candidate_val_std_scale=args.candidate_val_std_scale,
                tag_suffix=args.tag_suffix,
            )
        except ValueError as exc:
            raise SystemExit(str(exc)) from None
        if not args.dry_run and (PROJECT_ROOT / summary_path).exists():
            print(f"Skipping completed model-wise batch [{absolute_idx}]: {summary_path}", flush=True)
            continue
        print("\n" + "#" * 100, flush=True)
        print(
            f"Model-wise no-drop train-CV [{absolute_idx}/{total_items}]: {dataset.name}, {model_type}, "
            f"{window_mode}/{channel_rule}/{band_rule}, n_candidates={args.n_candidates}, "
            f"seed={args.base_seed}",
            flush=True,
        )
        print(" ".join(cmd), flush=True)
        if not args.dry_run:
            subprocess.run(cmd, cwd=PROJECT_ROOT, check=True, env=env)


if __name__ == "__main__":
    main()
