from __future__ import annotations

import argparse
import json
import os
import pickle
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)
MPL_CACHE_DIR = PROJECT_ROOT / ".cache" / "matplotlib"
MPL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPL_CACHE_DIR))

from eeg_pd_hjorth.payload import normalize_payload


DEFAULT_PAYLOADS = {
    "original_paper_sitewise": PROJECT_ROOT / "data/processed/paper_raw_standardized_data_0p3_30.pkl",
    "expanded_iowa_train_sitewise": PROJECT_ROOT
    / "data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30_uv_aligned.pkl",
}

DEFAULT_FEATURE_DBS = {
    "original_paper_2hz": PROJECT_ROOT / "data/processed/unified_features_cut_bands_0p3_30hz_0_30hz.pkl",
    "expanded_iowa_train_2hz": PROJECT_ROOT
    / "data/processed/unified_features_cut_bands_expanded_iowa_train_jim_test_uv_aligned_0p3_30_0_30hz.pkl",
}


@dataclass(frozen=True)
class ProtocolView:
    name: str
    description: str
    uses_heldout_distribution: bool
    x_train: list[np.ndarray]
    x_test: list[np.ndarray]


def finite_values(arr: np.ndarray) -> np.ndarray:
    values = np.asarray(arr, dtype=np.float64).ravel()
    return values[np.isfinite(values)]


def robust_stats(values: np.ndarray) -> tuple[float, float]:
    if values.size == 0:
        return 0.0, 1.0
    median = float(np.median(values))
    q25, q75 = np.percentile(values, [25, 75])
    iqr = float(q75 - q25)
    if not np.isfinite(iqr) or iqr == 0.0:
        iqr = 1.0
    return median, iqr


def fit_global_robust(subjects: list[np.ndarray]) -> tuple[float, float]:
    values = np.concatenate([finite_values(subject) for subject in subjects if finite_values(subject).size])
    return robust_stats(values)


def transform_global(subjects: list[np.ndarray], median: float, iqr: float) -> list[np.ndarray]:
    return [((np.asarray(subject, dtype=np.float64) - median) / iqr).astype(np.float32) for subject in subjects]


def fit_channel_robust(subjects: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    concat = np.concatenate([np.asarray(subject, dtype=np.float64) for subject in subjects], axis=1)
    med = np.nanmedian(concat, axis=1, keepdims=True)
    q75, q25 = np.nanpercentile(concat, [75, 25], axis=1)
    iqr = (q75 - q25).reshape(-1, 1)
    iqr[~np.isfinite(iqr)] = 1.0
    iqr[iqr == 0.0] = 1.0
    return med, iqr


def transform_channel(subjects: list[np.ndarray], med: np.ndarray, iqr: np.ndarray) -> list[np.ndarray]:
    return [((np.asarray(subject, dtype=np.float64) - med) / iqr).astype(np.float32) for subject in subjects]


def sample_subject(subject: np.ndarray, *, max_samples: int | None) -> np.ndarray:
    arr = np.asarray(subject)
    if max_samples is None or arr.ndim < 2 or arr.shape[1] <= max_samples:
        return arr
    idx = np.linspace(0, arr.shape[1] - 1, max_samples).astype(int)
    return arr[:, idx]


def limit_subjects(subjects: list[np.ndarray], *, max_subjects: int | None, max_samples: int | None) -> list[np.ndarray]:
    selected = subjects if max_subjects is None else subjects[:max_subjects]
    return [sample_subject(subject, max_samples=max_samples) for subject in selected]


def split_label_counts(labels: np.ndarray) -> dict[str, int]:
    values, counts = np.unique([str(v).upper() for v in labels], return_counts=True)
    return {str(value): int(count) for value, count in zip(values, counts)}


def summarize_subject(subject: np.ndarray) -> dict[str, float]:
    arr = np.asarray(subject, dtype=np.float64)
    values = finite_values(arr)
    if values.size == 0:
        return {
            "finite_fraction": 0.0,
            "mean": np.nan,
            "std": np.nan,
            "median": np.nan,
            "iqr": np.nan,
            "mad": np.nan,
            "abs_median": np.nan,
            "abs_q95": np.nan,
            "min": np.nan,
            "max": np.nan,
        }
    q25, q75 = np.percentile(values, [25, 75])
    return {
        "finite_fraction": float(np.mean(np.isfinite(arr))),
        "mean": float(np.mean(values)),
        "std": float(np.std(values)),
        "median": float(np.median(values)),
        "iqr": float(q75 - q25),
        "mad": float(np.median(np.abs(values - np.median(values)))),
        "abs_median": float(np.median(np.abs(values))),
        "abs_q95": float(np.percentile(np.abs(values), 95)),
        "min": float(np.min(values)),
        "max": float(np.max(values)),
    }


def channel_summary_rows(
    subjects: list[np.ndarray],
    *,
    dataset: str,
    protocol: str,
    split: str,
    site: str,
    channels: list[str],
) -> list[dict[str, Any]]:
    if not subjects:
        return []
    concat = np.concatenate([np.asarray(subject, dtype=np.float64) for subject in subjects], axis=1)
    rows = []
    for idx in range(concat.shape[0]):
        values = concat[idx, :]
        finite = values[np.isfinite(values)]
        if finite.size == 0:
            continue
        q25, q75 = np.percentile(finite, [25, 75])
        rows.append(
            {
                "dataset": dataset,
                "protocol": protocol,
                "split": split,
                "site": site,
                "channel_index_1based": idx + 1,
                "channel": channels[idx] if idx < len(channels) else f"Channel_{idx + 1}",
                "median": float(np.median(finite)),
                "iqr": float(q75 - q25),
                "std": float(np.std(finite)),
                "abs_median": float(np.median(np.abs(finite))),
                "abs_q95": float(np.percentile(np.abs(finite), 95)),
            }
        )
    return rows


def subject_summary_frame(
    subjects: list[np.ndarray],
    labels: np.ndarray,
    *,
    dataset: str,
    protocol: str,
    split: str,
    site: str,
) -> pd.DataFrame:
    rows = []
    for idx, subject in enumerate(subjects):
        row: dict[str, Any] = {
            "dataset": dataset,
            "protocol": protocol,
            "split": split,
            "site": site,
            "subject_index": idx,
            "label": str(labels[idx]).upper() if idx < len(labels) else "",
            "n_channels": int(np.asarray(subject).shape[0]) if np.asarray(subject).ndim >= 1 else np.nan,
            "n_samples": int(np.asarray(subject).shape[1]) if np.asarray(subject).ndim >= 2 else np.nan,
        }
        row.update(summarize_subject(subject))
        rows.append(row)
    return pd.DataFrame(rows)


def make_protocol_views(
    x_train: list[np.ndarray],
    x_test: list[np.ndarray],
) -> list[ProtocolView]:
    trainfit_global_median, trainfit_global_iqr = fit_global_robust(x_train)
    trainfit_ch_median, trainfit_ch_iqr = fit_channel_robust(x_train)
    return [
        ProtocolView(
            name="stored_payload",
            description=(
                "As stored in the payload. Current known payloads are post-filter "
                "site-wise robust-scaled artifacts, so held-out-site distribution "
                "may already have been used before this diagnostic."
            ),
            uses_heldout_distribution=True,
            x_train=x_train,
            x_test=x_test,
        ),
        ProtocolView(
            name="diagnostic_trainfit_global_rescale",
            description=(
                "Diagnostic-only global robust rescaling fitted on stored train split "
                "and applied to stored test split. This is not a substitute for a true "
                "unscaled-filtered train-fitted primary artifact."
            ),
            uses_heldout_distribution=False,
            x_train=transform_global(x_train, trainfit_global_median, trainfit_global_iqr),
            x_test=transform_global(x_test, trainfit_global_median, trainfit_global_iqr),
        ),
        ProtocolView(
            name="diagnostic_trainfit_channel_rescale",
            description=(
                "Diagnostic-only channel-wise robust rescaling fitted on stored train "
                "split and applied to stored test split. This is not a substitute for "
                "a true unscaled-filtered train-fitted primary artifact."
            ),
            uses_heldout_distribution=False,
            x_train=transform_channel(x_train, trainfit_ch_median, trainfit_ch_iqr),
            x_test=transform_channel(x_test, trainfit_ch_median, trainfit_ch_iqr),
        ),
    ]


def site_classifier_summary(df: pd.DataFrame, *, feature_cols: list[str]) -> dict[str, Any]:
    if df["site"].nunique() != 2 or len(df) < 8:
        return {"available": False, "reason": "requires exactly two sites and at least 8 subjects"}
    try:
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import balanced_accuracy_score, roc_auc_score
        from sklearn.model_selection import StratifiedKFold, cross_val_predict
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import RobustScaler
    except Exception as exc:  # pragma: no cover - environment dependent
        return {"available": False, "reason": f"sklearn unavailable: {exc}"}

    x = df[feature_cols].replace([np.inf, -np.inf], np.nan).fillna(0.0).to_numpy()
    y = (df["split"].to_numpy() == "test").astype(int)
    min_class = int(np.bincount(y).min())
    n_splits = max(2, min(5, min_class))
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    model = make_pipeline(
        RobustScaler(),
        LogisticRegression(max_iter=5000, class_weight="balanced", solver="liblinear"),
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        proba = cross_val_predict(model, x, y, cv=cv, method="predict_proba")[:, 1]
    pred = (proba >= 0.5).astype(int)
    return {
        "available": True,
        "n_subjects": int(len(y)),
        "n_splits": int(n_splits),
        "site_auc_test_vs_train": float(roc_auc_score(y, proba)),
        "site_balanced_accuracy": float(balanced_accuracy_score(y, pred)),
        "note": "Predicts split/site from subject-level distribution summaries; disease labels are not used.",
    }


def save_payload_plots(subject_df: pd.DataFrame, *, dataset: str, output_dir: Path) -> None:
    try:
        import matplotlib.pyplot as plt
    except Exception:
        return
    metrics = ["median", "iqr", "abs_median", "abs_q95"]
    for metric in metrics:
        fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=False)
        for ax, (protocol, group) in zip(axes, subject_df.groupby("protocol", sort=False)):
            plot_data = [
                group.loc[group["split"] == "train", metric].dropna().to_numpy(),
                group.loc[group["split"] == "test", metric].dropna().to_numpy(),
            ]
            ax.boxplot(plot_data, labels=["train", "test"], showfliers=False)
            ax.set_title(protocol, fontsize=9)
            ax.set_ylabel(metric)
        fig.suptitle(f"{dataset}: subject-level {metric} by scaling view")
        fig.tight_layout()
        fig.savefig(output_dir / f"{dataset}_payload_{metric}_boxplot.png", dpi=160)
        plt.close(fig)


def save_feature_auc_plot(feature_meta: dict[str, Any], *, output_dir: Path) -> None:
    try:
        import matplotlib.pyplot as plt
    except Exception:
        return
    rows = [metric for metric in feature_meta.get("site_classifier", []) if metric.get("available")]
    if not rows:
        return
    configs = [str(row["config"]) for row in rows]
    aucs = [float(row["site_auc_test_vs_train"]) for row in rows]
    fig, ax = plt.subplots(figsize=(max(6, len(configs) * 1.4), 4))
    ax.bar(configs, aucs, color="#4c78a8")
    ax.axhline(0.5, color="black", linewidth=1, linestyle="--")
    ax.set_ylim(0.0, 1.0)
    ax.set_ylabel("Site-classification AUC")
    ax.set_title(f"{feature_meta['dataset']}: feature-level site separability")
    ax.tick_params(axis="x", rotation=35)
    fig.tight_layout()
    fig.savefig(output_dir / f"{feature_meta['dataset']}_feature_site_auc.png", dpi=160)
    plt.close(fig)


def summarize_payload(
    dataset: str,
    path: Path,
    *,
    output_dir: Path,
    max_subjects: int | None,
    max_samples_per_subject: int | None,
    make_plots: bool,
) -> dict[str, Any]:
    with path.open("rb") as f:
        payload = normalize_payload(pickle.load(f))
    y_train = np.asarray(payload["y_train"])
    y_test = np.asarray(payload["y_test"])
    x_train = limit_subjects(list(payload["X_train"]), max_subjects=max_subjects, max_samples=max_samples_per_subject)
    x_test = limit_subjects(list(payload["X_test"]), max_subjects=max_subjects, max_samples=max_samples_per_subject)
    y_train_limited = y_train[: len(x_train)]
    y_test_limited = y_test[: len(x_test)]
    channels = [str(ch) for ch in payload.get("common_channels", [])]

    protocol_rows = []
    channel_rows: list[dict[str, Any]] = []
    protocol_meta = []
    site_metrics = []
    for view in make_protocol_views(x_train, x_test):
        protocol_meta.append(
            {
                "dataset": dataset,
                "protocol": view.name,
                "description": view.description,
                "uses_heldout_distribution": view.uses_heldout_distribution,
            }
        )
        train_df = subject_summary_frame(
            view.x_train,
            y_train_limited,
            dataset=dataset,
            protocol=view.name,
            split="train",
            site=str(payload.get("train_site", "train")),
        )
        test_df = subject_summary_frame(
            view.x_test,
            y_test_limited,
            dataset=dataset,
            protocol=view.name,
            split="test",
            site=str(payload.get("test_site", "test")),
        )
        combined = pd.concat([train_df, test_df], ignore_index=True)
        protocol_rows.append(combined)
        channel_rows.extend(
            channel_summary_rows(
                view.x_train,
                dataset=dataset,
                protocol=view.name,
                split="train",
                site=str(payload.get("train_site", "train")),
                channels=channels,
            )
        )
        channel_rows.extend(
            channel_summary_rows(
                view.x_test,
                dataset=dataset,
                protocol=view.name,
                split="test",
                site=str(payload.get("test_site", "test")),
                channels=channels,
            )
        )
        site_summary = site_classifier_summary(
            combined,
            feature_cols=["mean", "std", "median", "iqr", "mad", "abs_median", "abs_q95", "min", "max"],
        )
        site_summary.update({"dataset": dataset, "protocol": view.name})
        site_metrics.append(site_summary)

    subject_df = pd.concat(protocol_rows, ignore_index=True)
    subject_csv = output_dir / f"{dataset}_payload_subject_summary.csv"
    channel_csv = output_dir / f"{dataset}_payload_channel_summary.csv"
    subject_df.to_csv(subject_csv, index=False)
    pd.DataFrame(channel_rows).to_csv(channel_csv, index=False)
    if make_plots:
        save_payload_plots(subject_df, dataset=dataset, output_dir=output_dir)
    meta = {
        "dataset": dataset,
        "payload_path": str(path),
        "dataset_version": payload.get("dataset_version"),
        "fs": payload.get("fs"),
        "notes": payload.get("notes"),
        "common_channels": len(channels),
        "train_site": payload.get("train_site"),
        "test_site": payload.get("test_site"),
        "train_subjects_used": len(x_train),
        "test_subjects_used": len(x_test),
        "train_label_counts": split_label_counts(y_train_limited),
        "test_label_counts": split_label_counts(y_test_limited),
        "protocols": protocol_meta,
        "site_classifier": site_metrics,
        "limitations": [
            "If this payload was already site-wise scaled, diagnostic train-fitted rescaling is not equivalent to rebuilding from unscaled filtered signals.",
            "Held-out-site distribution diagnostics are descriptive only and must not be used to tune the held-out final test.",
        ],
    }
    meta_json = output_dir / f"{dataset}_payload_diagnostic_meta.json"
    meta_json.write_text(json.dumps(meta, indent=2, sort_keys=True), encoding="utf-8")
    return meta


def infer_feature_shape(arr: np.ndarray, *, n_channels: int | None) -> dict[str, Any]:
    n_features = int(arr.shape[1]) if arr.ndim == 2 else int(arr.size)
    out: dict[str, Any] = {"n_features": n_features}
    if n_channels and n_features % (n_channels * 3) == 0:
        out["inferred_bands"] = int(n_features // (n_channels * 3))
    return out


def summarize_feature_subject(arr: np.ndarray) -> dict[str, float]:
    values = finite_values(arr)
    if values.size == 0:
        return {"segments": 0, "features": 0}
    q25, q75 = np.percentile(values, [25, 75])
    return {
        "segments": int(arr.shape[0]) if arr.ndim >= 1 else 0,
        "features": int(arr.shape[1]) if arr.ndim >= 2 else 0,
        "mean": float(np.mean(values)),
        "std": float(np.std(values)),
        "median": float(np.median(values)),
        "iqr": float(q75 - q25),
        "abs_median": float(np.median(np.abs(values))),
        "abs_q95": float(np.percentile(np.abs(values), 95)),
    }


def summarize_feature_db(
    dataset: str,
    path: Path,
    *,
    output_dir: Path,
    max_configs: int | None,
    max_subjects: int | None,
    make_plots: bool,
) -> dict[str, Any]:
    with path.open("rb") as f:
        db = pickle.load(f)
    channels = [str(ch) for ch in db.get("common_channels", [])]
    config_keys = [key for key in db.keys() if isinstance(db.get(key), dict) and {"jim", "iowa"} <= set(db[key].keys())]
    config_keys = sorted(config_keys)
    if max_configs is not None:
        config_keys = config_keys[:max_configs]

    rows = []
    config_meta = []
    for key in config_keys:
        split_map = {"train": "jim", "test": "iowa"}
        for split, legacy_key in split_map.items():
            subjects = list(db[key][legacy_key])
            if max_subjects is not None:
                subjects = subjects[:max_subjects]
            for idx, arr in enumerate(subjects):
                arr = np.asarray(arr)
                row: dict[str, Any] = {
                    "dataset": dataset,
                    "config": key,
                    "split": split,
                    "site": split,
                    "subject_index": idx,
                }
                row.update(summarize_feature_subject(arr))
                rows.append(row)
        first = np.asarray(db[key]["jim"][0]) if db[key]["jim"] else np.asarray([])
        meta = {"dataset": dataset, "config": key}
        meta.update(infer_feature_shape(first, n_channels=len(channels) or None))
        config_meta.append(meta)

    summary_df = pd.DataFrame(rows)
    summary_csv = output_dir / f"{dataset}_feature_subject_summary.csv"
    meta_csv = output_dir / f"{dataset}_feature_config_meta.csv"
    summary_df.to_csv(summary_csv, index=False)
    pd.DataFrame(config_meta).to_csv(meta_csv, index=False)
    site_metrics = []
    if not summary_df.empty:
        for config, group in summary_df.groupby("config"):
            metric = site_classifier_summary(
                group,
                feature_cols=["mean", "std", "median", "iqr", "abs_median", "abs_q95"],
            )
            metric.update({"dataset": dataset, "config": config})
            site_metrics.append(metric)
    meta = {
        "dataset": dataset,
        "feature_db_path": str(path),
        "common_channels": len(channels),
        "configs_used": config_keys,
        "site_classifier": site_metrics,
        "limitations": [
            "Feature DBs inherit the preprocessing protocol of their source payload.",
            "Feature-level site-classification diagnostics are descriptive domain-shift checks only.",
        ],
    }
    meta_json = output_dir / f"{dataset}_feature_diagnostic_meta.json"
    meta_json.write_text(json.dumps(meta, indent=2, sort_keys=True), encoding="utf-8")
    if make_plots:
        save_feature_auc_plot(meta, output_dir=output_dir)
    return meta


def write_decision_memo(payload_meta: list[dict[str, Any]], feature_meta: list[dict[str, Any]], output_dir: Path) -> None:
    lines = [
        "# Scaling Diagnostic Decision Memo",
        "",
        "Status: generated from saved artifacts. This memo does not freeze the final preprocessing protocol.",
        "",
        "## Key Interpretation",
        "",
        "- Current saved primary payloads appear to be post-filter site-wise robust-scaled artifacts.",
        "- Therefore, they are best treated as transductive/retrospective harmonized sensitivity if held-out-site statistics were used.",
        "- The diagnostic train-fitted rescaling views in this report are computed from already-saved payload values and are not a replacement for rebuilding a true unscaled-filtered train-fitted primary artifact.",
        "- A formal primary train-fitted robust-scaling protocol should be implemented from unscaled filtered signals, with fit-provenance logging.",
        "",
        "## Payload Diagnostics",
        "",
    ]
    for meta in payload_meta:
        lines.extend(
            [
                f"### {meta['dataset']}",
                "",
                f"- Payload: `{meta['payload_path']}`",
                f"- Dataset version: `{meta.get('dataset_version')}`",
                f"- Notes: {meta.get('notes')}",
                f"- Train site: {meta.get('train_site')} / subjects used: {meta.get('train_subjects_used')}",
                f"- Test site: {meta.get('test_site')} / subjects used: {meta.get('test_subjects_used')}",
                f"- Label counts train/test: {meta.get('train_label_counts')} / {meta.get('test_label_counts')}",
                "",
                "Site-classification diagnostics:",
                "",
            ]
        )
        for metric in meta.get("site_classifier", []):
            if metric.get("available"):
                lines.append(
                    f"- `{metric['protocol']}`: site AUC={metric['site_auc_test_vs_train']:.3f}, "
                    f"balanced accuracy={metric['site_balanced_accuracy']:.3f}"
                )
            else:
                lines.append(f"- `{metric.get('protocol')}`: unavailable ({metric.get('reason')})")
        lines.append("")

    lines.extend(
        [
            "## Feature Diagnostics",
            "",
        ]
    )
    for meta in feature_meta:
        lines.extend(
            [
                f"### {meta['dataset']}",
                "",
                f"- Feature DB: `{meta['feature_db_path']}`",
                f"- Configs summarized: {', '.join(meta.get('configs_used', []))}",
                "",
            ]
        )
        for metric in meta.get("site_classifier", []):
            if metric.get("available"):
                lines.append(
                    f"- `{metric['config']}`: site AUC={metric['site_auc_test_vs_train']:.3f}, "
                    f"balanced accuracy={metric['site_balanced_accuracy']:.3f}"
                )
        lines.append("")

    lines.extend(
        [
            "## Recommended Next Step",
            "",
            "1. Add or rebuild an unscaled-filtered intermediate artifact if it is not already available.",
            "2. Implement a true train-fitted robust-scaling payload builder that fits scaler statistics on train subjects/sites only and applies them unchanged to held-out test.",
            "3. Save scaler fit provenance: fit split, fit site, fit subject count, held-out exclusion flag, median/IQR scope.",
            "4. Keep existing site-wise scaled artifacts as transductive sensitivity.",
            "5. Do not run formal model training until this preprocessing decision is recorded in the plan docs.",
            "",
        ]
    )
    (output_dir / "decision_memo.md").write_text("\n".join(lines), encoding="utf-8")


def parse_named_paths(values: list[str]) -> dict[str, Path]:
    out = {}
    for value in values:
        if "=" not in value:
            raise ValueError(f"Expected NAME=PATH, got {value!r}")
        name, path = value.split("=", 1)
        out[name] = Path(path)
    return out


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate leakage-aware scaling and site-shift diagnostics from saved EEG-PD artifacts."
    )
    parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "reports/scaling_diagnostics")
    parser.add_argument("--payload", action="append", default=[], help="Named payload as NAME=PATH. Defaults are used if omitted.")
    parser.add_argument("--skip-payloads", action="store_true", help="Do not load payloads.")
    parser.add_argument(
        "--feature-db",
        action="append",
        default=[],
        help="Named unified feature DB as NAME=PATH. Defaults are used if omitted.",
    )
    parser.add_argument("--skip-feature-dbs", action="store_true", help="Do not load unified feature DBs.")
    parser.add_argument("--max-subjects", type=int, default=None, help="Optional subject cap per split for smoke runs.")
    parser.add_argument(
        "--max-samples-per-subject",
        type=int,
        default=25000,
        help="Optional evenly spaced sample cap per subject for signal summaries.",
    )
    parser.add_argument("--max-feature-configs", type=int, default=3, help="Cap feature DB configs summarized.")
    parser.add_argument(
        "--make-plots",
        action="store_true",
        help="Also write matplotlib PNG plots. Off by default because some sandboxed environments lack writable font caches.",
    )
    return parser.parse_args()


def existing_paths(paths: dict[str, Path]) -> dict[str, Path]:
    return {name: path for name, path in paths.items() if path.exists()}


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    payloads = {} if args.skip_payloads else (parse_named_paths(args.payload) if args.payload else existing_paths(DEFAULT_PAYLOADS))
    feature_dbs = (
        {}
        if args.skip_feature_dbs
        else (parse_named_paths(args.feature_db) if args.feature_db else existing_paths(DEFAULT_FEATURE_DBS))
    )

    payload_meta = []
    for name, path in payloads.items():
        print(f"[payload] {name}: {path}", flush=True)
        payload_meta.append(
            summarize_payload(
                name,
                path,
                output_dir=args.output_dir,
                max_subjects=args.max_subjects,
                max_samples_per_subject=args.max_samples_per_subject,
                make_plots=args.make_plots,
            )
        )

    feature_meta = []
    for name, path in feature_dbs.items():
        print(f"[feature-db] {name}: {path}", flush=True)
        feature_meta.append(
            summarize_feature_db(
                name,
                path,
                output_dir=args.output_dir,
                max_configs=args.max_feature_configs,
                max_subjects=args.max_subjects,
                make_plots=args.make_plots,
            )
        )

    run_meta = {
        "payloads": {name: str(path) for name, path in payloads.items()},
        "feature_dbs": {name: str(path) for name, path in feature_dbs.items()},
        "max_subjects": args.max_subjects,
        "max_samples_per_subject": args.max_samples_per_subject,
        "max_feature_configs": args.max_feature_configs,
        "make_plots": bool(args.make_plots),
        "policy_note": "Held-out-site diagnostics are descriptive only; do not use them for tuning.",
    }
    (args.output_dir / "run_meta.json").write_text(json.dumps(run_meta, indent=2, sort_keys=True), encoding="utf-8")
    write_decision_memo(payload_meta, feature_meta, args.output_dir)
    print(f"Saved diagnostics to {args.output_dir}")


if __name__ == "__main__":
    main()
