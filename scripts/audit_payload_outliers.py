from __future__ import annotations

import argparse
import json
import pickle
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import normalize_payload


DEFAULT_PAYLOADS = {
    "original_global": PROJECT_ROOT / "data/processed/paper_raw_trainfit_global_0p3_30.pkl",
    "original_channel": PROJECT_ROOT / "data/processed/paper_raw_trainfit_channel_0p3_30.pkl",
    "expanded_global": PROJECT_ROOT
    / "data/processed/expanded_iowa_train_jim_test_raw_trainfit_global_0p3_30_uv_aligned.pkl",
    "expanded_channel": PROJECT_ROOT
    / "data/processed/expanded_iowa_train_jim_test_raw_trainfit_channel_0p3_30_uv_aligned.pkl",
}


def parse_payload_arg(value: str) -> tuple[str, Path]:
    if "=" not in value:
        raise argparse.ArgumentTypeError("Payload must be NAME=PATH")
    name, path = value.split("=", 1)
    return name.strip(), Path(path).expanduser()


def finite_stats(values: np.ndarray) -> dict[str, float]:
    finite = np.asarray(values, dtype=np.float64)
    finite = finite[np.isfinite(finite)]
    if finite.size == 0:
        return {
            "finite_fraction": 0.0,
            "mean": np.nan,
            "std": np.nan,
            "median": np.nan,
            "iqr": np.nan,
            "abs_q95": np.nan,
            "min": np.nan,
            "max": np.nan,
        }
    q25, q75 = np.percentile(finite, [25, 75])
    return {
        "finite_fraction": float(finite.size / np.asarray(values).size),
        "mean": float(np.mean(finite)),
        "std": float(np.std(finite)),
        "median": float(np.median(finite)),
        "iqr": float(q75 - q25),
        "abs_q95": float(np.percentile(np.abs(finite), 95)),
        "min": float(np.min(finite)),
        "max": float(np.max(finite)),
    }


def subject_ids(payload: dict[str, Any], split: str, n_subjects: int) -> list[str]:
    provenance = payload.get("scaler_fit_provenance", {})
    ids = provenance.get(f"{split}_subject_ids")
    if ids and len(ids) == n_subjects:
        return [str(value) for value in ids]
    return [f"{split}_{idx:03d}" for idx in range(n_subjects)]


def iter_split_rows(
    *,
    dataset: str,
    split: str,
    site: str,
    subjects: list[np.ndarray],
    labels: np.ndarray,
    channels: list[str],
    subject_id_values: list[str],
    max_samples_per_subject: int | None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    subject_rows: list[dict[str, Any]] = []
    channel_rows: list[dict[str, Any]] = []
    for subject_idx, subject in enumerate(subjects):
        arr = np.asarray(subject, dtype=np.float64)
        if max_samples_per_subject is not None and arr.ndim >= 2 and arr.shape[1] > max_samples_per_subject:
            sample_idx = np.linspace(0, arr.shape[1] - 1, max_samples_per_subject).astype(int)
            arr_for_stats = arr[:, sample_idx]
        else:
            arr_for_stats = arr
        subject_row: dict[str, Any] = {
            "dataset": dataset,
            "split": split,
            "site": site,
            "subject_index": subject_idx,
            "subject_id": subject_id_values[subject_idx],
            "label": str(labels[subject_idx]).upper() if subject_idx < len(labels) else "",
            "n_channels": int(arr.shape[0]) if arr.ndim >= 1 else np.nan,
            "n_samples": int(arr.shape[1]) if arr.ndim >= 2 else np.nan,
            "sampled_n_samples": int(arr_for_stats.shape[1]) if arr_for_stats.ndim >= 2 else np.nan,
        }
        subject_row.update(finite_stats(arr_for_stats))
        subject_rows.append(subject_row)
        if arr_for_stats.ndim < 2:
            continue
        for ch_idx in range(arr_for_stats.shape[0]):
            channel_row: dict[str, Any] = {
                "dataset": dataset,
                "split": split,
                "site": site,
                "subject_index": subject_idx,
                "subject_id": subject_id_values[subject_idx],
                "label": str(labels[subject_idx]).upper() if subject_idx < len(labels) else "",
                "channel_index_1based": ch_idx + 1,
                "channel": channels[ch_idx] if ch_idx < len(channels) else f"Channel_{ch_idx + 1}",
            }
            channel_row.update(finite_stats(arr_for_stats[ch_idx, :]))
            channel_rows.append(channel_row)
    return subject_rows, channel_rows


def audit_payload(
    name: str,
    path: Path,
    *,
    max_samples_per_subject: int | None,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    with path.open("rb") as f:
        payload = normalize_payload(pickle.load(f))
    channels = [str(ch) for ch in payload.get("common_channels", [])]
    train_x = list(payload["X_train"])
    test_x = list(payload["X_test"])
    train_y = np.asarray(payload["y_train"])
    test_y = np.asarray(payload["y_test"])
    train_ids = subject_ids(payload, "train", len(train_x))
    test_ids = subject_ids(payload, "test", len(test_x))
    subject_rows: list[dict[str, Any]] = []
    channel_rows: list[dict[str, Any]] = []
    for split, site, subjects, labels, ids in [
        ("train", str(payload.get("train_site", "train")), train_x, train_y, train_ids),
        ("test", str(payload.get("test_site", "test")), test_x, test_y, test_ids),
    ]:
        split_subject_rows, split_channel_rows = iter_split_rows(
            dataset=name,
            split=split,
            site=site,
            subjects=subjects,
            labels=labels,
            channels=channels,
            subject_id_values=ids,
            max_samples_per_subject=max_samples_per_subject,
        )
        subject_rows.extend(split_subject_rows)
        channel_rows.extend(split_channel_rows)
    meta = {
        "dataset": name,
        "payload": str(path),
        "dataset_version": payload.get("dataset_version"),
        "scaling_protocol": payload.get("scaling_protocol"),
        "scaling_scope": payload.get("scaling_scope"),
        "train_site": payload.get("train_site"),
        "test_site": payload.get("test_site"),
        "n_channels": len(channels),
        "n_train_subjects": len(train_x),
        "n_test_subjects": len(test_x),
        "max_samples_per_subject": max_samples_per_subject,
        "note": "Outlier audit only. This script does not remove subjects, channels, or samples.",
    }
    return pd.DataFrame(subject_rows), pd.DataFrame(channel_rows), meta


def write_summary(
    *,
    output_dir: Path,
    metas: list[dict[str, Any]],
    subject_df: pd.DataFrame,
    channel_df: pd.DataFrame,
    top_n: int,
) -> None:
    lines = [
        "# Payload Outlier Audit",
        "",
        "Status: diagnostic only. No exclusion, filtering, or model behavior was changed.",
        "",
        "## Payloads",
        "",
    ]
    for meta in metas:
        lines.extend(
            [
                f"### {meta['dataset']}",
                "",
                f"- Payload: `{meta['payload']}`",
                f"- Version: `{meta.get('dataset_version')}`",
                f"- Scaling: `{meta.get('scaling_protocol')}` / `{meta.get('scaling_scope')}`",
                f"- Train/test subjects: {meta['n_train_subjects']} / {meta['n_test_subjects']}",
                "",
            ]
        )
    lines.extend(["## Top Subject Outliers by Standard Deviation", ""])
    subject_cols = ["dataset", "split", "subject_index", "subject_id", "label", "std", "abs_q95", "min", "max"]
    lines.extend(markdown_table(subject_df.sort_values("std", ascending=False).head(top_n)[subject_cols]))
    lines.extend(["", "## Top Subject-Channel Outliers by Standard Deviation", ""])
    channel_cols = [
        "dataset",
        "split",
        "subject_index",
        "subject_id",
        "label",
        "channel_index_1based",
        "channel",
        "std",
        "abs_q95",
        "min",
        "max",
    ]
    lines.extend(markdown_table(channel_df.sort_values("std", ascending=False).head(top_n)[channel_cols]))
    lines.extend(
        [
            "",
            "## Interpretation Guardrails",
            "",
            "- Large outliers should be reviewed as artifact/data-quality candidates, not automatically removed.",
            "- Any exclusion, clipping, or artifact-rejection rule would change preprocessing logic and needs user approval before training.",
            "- These diagnostics do not use disease classification performance or held-out test labels for model selection.",
            "",
        ]
    )
    (output_dir / "outlier_audit_summary.md").write_text("\n".join(lines), encoding="utf-8")


def markdown_value(value: Any) -> str:
    if pd.isna(value):
        return ""
    if isinstance(value, float):
        return f"{value:.4g}"
    return str(value)


def markdown_table(df: pd.DataFrame) -> list[str]:
    cols = [str(col) for col in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(markdown_value(row[col]) for col in df.columns) + " |")
    return lines


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit train-fitted EEG payloads for subject/channel outliers.")
    parser.add_argument("--output-dir", type=Path, default=Path("reports/payload_outlier_audit"))
    parser.add_argument("--payload", action="append", type=parse_payload_arg, default=None, help="NAME=PATH")
    parser.add_argument("--max-samples-per-subject", type=int, default=10_000)
    parser.add_argument("--top-n", type=int, default=20)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    payloads = dict(args.payload) if args.payload else DEFAULT_PAYLOADS
    subject_frames = []
    channel_frames = []
    metas = []
    for name, path in payloads.items():
        print(f"Auditing {name}: {path}", flush=True)
        subject_df, channel_df, meta = audit_payload(
            name,
            path,
            max_samples_per_subject=args.max_samples_per_subject,
        )
        subject_frames.append(subject_df)
        channel_frames.append(channel_df)
        metas.append(meta)
        subject_df.to_csv(output_dir / f"{name}_subject_outliers.csv", index=False)
        channel_df.to_csv(output_dir / f"{name}_channel_outliers.csv", index=False)
    all_subjects = pd.concat(subject_frames, ignore_index=True)
    all_channels = pd.concat(channel_frames, ignore_index=True)
    all_subjects.to_csv(output_dir / "all_subject_outliers.csv", index=False)
    all_channels.to_csv(output_dir / "all_channel_outliers.csv", index=False)
    (output_dir / "run_meta.json").write_text(json.dumps(metas, indent=2, sort_keys=True), encoding="utf-8")
    write_summary(output_dir=output_dir, metas=metas, subject_df=all_subjects, channel_df=all_channels, top_n=args.top_n)
    print(f"Saved outlier audit to {output_dir}")


if __name__ == "__main__":
    main()
