from __future__ import annotations

import argparse
import json
import os
import pickle
from pathlib import Path
from typing import Any, Literal

import numpy as np
import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)
MPL_CACHE_DIR = PROJECT_ROOT / ".cache" / "matplotlib"
MPL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(MPL_CACHE_DIR))

from eeg_pd_hjorth.config import UNM_FILENAMES, UnmVariant
from eeg_pd_hjorth.payload import SplitData, make_payload
from payload_expanded_selection import common_valid_channels, get_balanced_subject_ids
from payload_paper_mat import extract_subjects, get_channel_names
from payload_rebuild_helpers import summarize_site_stage, summarize_split
from payload_signal_processing import mne_bandpass_filter_expanded, mne_bandpass_filter_paper

ScalerScope = Literal["global", "channel"]


def fit_train_scaler(subjects: list[np.ndarray], *, scope: ScalerScope) -> dict[str, Any]:
    if scope == "global":
        values = np.concatenate([np.asarray(subject, dtype=np.float64).ravel() for subject in subjects])
        values = values[np.isfinite(values)]
        median = float(np.median(values))
        q25, q75 = np.percentile(values, [25, 75])
        iqr = float(q75 - q25) or 1.0
        return {
            "scope": scope,
            "median": median,
            "iqr": iqr,
            "fit_values": int(values.size),
            "median_abs_iqr": abs(iqr),
        }

    concat = np.concatenate([np.asarray(subject, dtype=np.float64) for subject in subjects], axis=1)
    med = np.nanmedian(concat, axis=1, keepdims=True)
    q75, q25 = np.nanpercentile(concat, [75, 25], axis=1)
    iqr = (q75 - q25).reshape(-1, 1)
    iqr[~np.isfinite(iqr)] = 1.0
    iqr[iqr == 0.0] = 1.0
    return {
        "scope": scope,
        "median": med.astype(np.float32),
        "iqr": iqr.astype(np.float32),
        "fit_values": int(concat.size),
        "median_abs_iqr": float(np.median(np.abs(iqr))),
        "min_abs_iqr": float(np.min(np.abs(iqr))),
        "max_abs_iqr": float(np.max(np.abs(iqr))),
    }


def apply_train_scaler(subjects: list[np.ndarray], scaler: dict[str, Any]) -> list[np.ndarray]:
    if scaler["scope"] == "global":
        median = float(scaler["median"])
        iqr = float(scaler["iqr"]) or 1.0
        return [((np.asarray(subject, dtype=np.float64) - median) / iqr).astype(np.float32) for subject in subjects]
    med = np.asarray(scaler["median"], dtype=np.float64)
    iqr = np.asarray(scaler["iqr"], dtype=np.float64)
    return [((np.asarray(subject, dtype=np.float64) - med) / iqr).astype(np.float32) for subject in subjects]


def serializable_scaler_summary(scaler: dict[str, Any]) -> dict[str, Any]:
    out = {key: value for key, value in scaler.items() if key not in {"median", "iqr"}}
    if scaler["scope"] == "global":
        out["median"] = float(scaler["median"])
        out["iqr"] = float(scaler["iqr"])
    else:
        med = np.asarray(scaler["median"], dtype=np.float64)
        iqr = np.asarray(scaler["iqr"], dtype=np.float64)
        out["median_summary"] = {
            "shape": list(med.shape),
            "median": float(np.median(med)),
            "min": float(np.min(med)),
            "max": float(np.max(med)),
        }
        out["iqr_summary"] = {
            "shape": list(iqr.shape),
            "median": float(np.median(iqr)),
            "min": float(np.min(iqr)),
            "max": float(np.max(iqr)),
        }
    return out


def stage_distribution_summary(subjects: list[np.ndarray]) -> dict[str, Any]:
    if not subjects:
        return {"n_subjects": 0}
    subject_rows = []
    for subject in subjects:
        arr = np.asarray(subject, dtype=np.float64)
        finite = arr[np.isfinite(arr)]
        if finite.size == 0:
            subject_rows.append(
                {
                    "n_channels": int(arr.shape[0]) if arr.ndim >= 1 else None,
                    "n_samples": int(arr.shape[1]) if arr.ndim >= 2 else None,
                    "finite_fraction": 0.0,
                }
            )
            continue
        q25, q75 = np.percentile(finite, [25, 75])
        subject_rows.append(
            {
                "n_channels": int(arr.shape[0]) if arr.ndim >= 1 else None,
                "n_samples": int(arr.shape[1]) if arr.ndim >= 2 else None,
                "finite_fraction": float(np.mean(np.isfinite(arr))),
                "median": float(np.median(finite)),
                "iqr": float(q75 - q25),
                "std": float(np.std(finite)),
                "abs_median": float(np.median(np.abs(finite))),
                "abs_q95": float(np.percentile(np.abs(finite), 95)),
            }
        )
    frame = pd.DataFrame(subject_rows)
    numeric_cols = [col for col in frame.columns if pd.api.types.is_numeric_dtype(frame[col])]
    summary = {
        "n_subjects": len(subjects),
        "n_channels_unique": sorted({int(np.asarray(subject).shape[0]) for subject in subjects}),
        "sample_length_min": int(min(np.asarray(subject).shape[1] for subject in subjects)),
        "sample_length_median": float(np.median([np.asarray(subject).shape[1] for subject in subjects])),
        "sample_length_max": int(max(np.asarray(subject).shape[1] for subject in subjects)),
        "subject_summary_median": {
            col: float(frame[col].median()) for col in numeric_cols if frame[col].notna().any()
        },
        "subject_summary_min": {
            col: float(frame[col].min()) for col in numeric_cols if frame[col].notna().any()
        },
        "subject_summary_max": {
            col: float(frame[col].max()) for col in numeric_cols if frame[col].notna().any()
        },
    }
    return summary


def add_scaling_metadata(
    payload: dict[str, Any],
    *,
    dataset: str,
    scope: ScalerScope,
    scaler: dict[str, Any],
    train_subject_ids: list[str] | None,
    test_subject_ids: list[str] | None,
    pre_scaling_diagnostics: dict[str, Any],
) -> dict[str, Any]:
    payload["scaling_protocol"] = "train_fitted_robust"
    payload["scaling_scope"] = scope
    payload["scaler_fit_provenance"] = {
        "dataset": dataset,
        "fit_split": "train",
        "fit_site": payload.get("train_site"),
        "applied_to": ["train", "test"],
        "heldout_excluded_from_fit": True,
        "train_subject_count": len(payload.get("X_train", [])),
        "test_subject_count": len(payload.get("X_test", [])),
        "train_subject_ids": train_subject_ids,
        "test_subject_ids": test_subject_ids,
        "scaler_summary": serializable_scaler_summary(scaler),
        "pre_scaling_diagnostics": pre_scaling_diagnostics,
    }
    return payload


def default_output(dataset: str, scope: ScalerScope) -> Path:
    if dataset == "original":
        return PROJECT_ROOT / "data/processed" / f"paper_raw_trainfit_{scope}_0p3_30.pkl"
    return PROJECT_ROOT / "data/processed" / f"expanded_iowa_train_jim_test_raw_trainfit_{scope}_0p3_30_uv_aligned.pkl"


def rebuild_original(args: argparse.Namespace) -> dict[str, Any]:
    raw_dir = args.raw_dir
    unm_variant = UnmVariant(args.unm_variant)
    train_path = raw_dir / UNM_FILENAMES[unm_variant]
    test_path = raw_dir / "IowaData.mat"
    names_train = get_channel_names(train_path)
    names_test = get_channel_names(test_path)
    common_channels = sorted(set(names_train) & set(names_test))
    if not args.include_cpz:
        common_channels = [ch for ch in common_channels if ch != "cpz"]

    print(f"Original train source: {train_path}")
    print(f"Original test source:  {test_path}")
    print(f"Common channels: {len(common_channels)}")
    if args.dry_run:
        return {
            "dataset": "original",
            "train_source": str(train_path),
            "test_source": str(test_path),
            "common_channels": len(common_channels),
            "dry_run": True,
        }

    x_train_raw, y_train = extract_subjects(
        train_path,
        names_train,
        common_channels,
        min_required_len=args.min_required_len,
    )
    x_test_raw, y_test = extract_subjects(
        test_path,
        names_test,
        common_channels,
        min_required_len=args.min_required_len,
    )
    x_train_filtered = [
        mne_bandpass_filter_paper(subject, fs=args.fs, low_hz=args.low_hz, high_hz=args.high_hz)
        for subject in x_train_raw
    ]
    x_test_filtered = [
        mne_bandpass_filter_paper(subject, fs=args.fs, low_hz=args.low_hz, high_hz=args.high_hz)
        for subject in x_test_raw
    ]
    pre_scaling_diagnostics = {
        "stage": "filtered_unscaled",
        "train": stage_distribution_summary(x_train_filtered),
        "test": stage_distribution_summary(x_test_filtered),
        "interpretation_note": (
            "These summaries are computed after unit/source loading and fixed filtering, "
            "before train-fitted robust scaling. They are intended to check whether "
            "microvolt alignment plus filtering leaves severe residual site shift."
        ),
    }
    scaler = fit_train_scaler(x_train_filtered, scope=args.scaler_scope)
    x_train = apply_train_scaler(x_train_filtered, scaler)
    x_test = apply_train_scaler(x_test_filtered, scaler)
    payload = make_payload(
        train=SplitData(x=x_train, y=y_train, site=f"UNM/Jim {unm_variant.value}", source=str(train_path)),
        test=SplitData(x=x_test, y=y_test, site="Iowa", source=str(test_path)),
        fs=args.fs,
        common_channels=common_channels,
        dataset_version=f"paper_{unm_variant.value}_trainfit_{args.scaler_scope}_0p3_30",
        notes=(
            f"Rebuilt from paper raw mat files with {args.low_hz}-{args.high_hz} Hz MNE FIR filter, "
            f"then train-fitted {args.scaler_scope} robust scaling. Held-out test was excluded from scaler fit."
        ),
    )
    add_scaling_metadata(
        payload,
        dataset="original",
        scope=args.scaler_scope,
        scaler=scaler,
        train_subject_ids=None,
        test_subject_ids=None,
        pre_scaling_diagnostics=pre_scaling_diagnostics,
    )
    summarize_split("train", x_train, np.asarray(y_train))
    summarize_split("test", x_test, np.asarray(y_test))
    return payload


def process_expanded_site_unscaled(
    df: pd.DataFrame,
    subject_ids: list[str],
    channels: list[str],
    *,
    fs: int,
    low_hz: float,
    high_hz: float,
    site_name: str,
    input_scale: float,
) -> tuple[list[np.ndarray], np.ndarray]:
    filtered_subjects = []
    labels = []
    for idx, subject_id in enumerate(subject_ids, start=1):
        if idx % 10 == 0 or idx == 1 or idx == len(subject_ids):
            print(f"  {site_name}: {idx}/{len(subject_ids)}", flush=True)
        subject_df = df[df["subject_id"] == subject_id].sort_values("time")
        signal = subject_df[channels].to_numpy(dtype=np.float64).T * input_scale
        label_raw = str(subject_df["label"].iloc[0]).upper()
        labels.append("PD" if "PD" in label_raw else "HC")
        filtered_subjects.append(mne_bandpass_filter_expanded(signal, fs=fs, low_hz=low_hz, high_hz=high_hz))
    summarize_site_stage(site_name, "filtered_unscaled", filtered_subjects)
    return filtered_subjects, np.asarray(labels)


def rebuild_expanded(args: argparse.Namespace) -> dict[str, Any]:
    print(f"Expanded source master_df: {args.master_df}")
    with args.master_df.open("rb") as f:
        master_df = pickle.load(f)
    train_subjects = get_balanced_subject_ids(master_df, "iowa", seed=args.seed)
    test_subjects = get_balanced_subject_ids(master_df, "jim", seed=args.seed)
    channels = common_valid_channels(master_df, train_subjects + test_subjects)
    print(f"Common channels: {len(channels)}")
    if args.dry_run:
        return {
            "dataset": "expanded",
            "master_df": str(args.master_df),
            "train_subjects": len(train_subjects),
            "test_subjects": len(test_subjects),
            "common_channels": len(channels),
            "dry_run": True,
        }

    x_train_filtered, y_train = process_expanded_site_unscaled(
        master_df,
        train_subjects,
        channels,
        fs=args.fs,
        low_hz=args.low_hz,
        high_hz=args.high_hz,
        site_name="Iowa",
        input_scale=args.iowa_input_scale,
    )
    x_test_filtered, y_test = process_expanded_site_unscaled(
        master_df,
        test_subjects,
        channels,
        fs=args.fs,
        low_hz=args.low_hz,
        high_hz=args.high_hz,
        site_name="Jim",
        input_scale=args.jim_input_scale,
    )
    pre_scaling_diagnostics = {
        "stage": "filtered_unscaled",
        "train": stage_distribution_summary(x_train_filtered),
        "test": stage_distribution_summary(x_test_filtered),
        "input_unit_alignment": {
            "iowa_input_scale": args.iowa_input_scale,
            "jim_input_scale": args.jim_input_scale,
        },
        "interpretation_note": (
            "These summaries are computed after microvolt unit alignment and fixed filtering, "
            "before train-fitted robust scaling. They are intended to check whether "
            "unit alignment plus filtering leaves severe residual site shift."
        ),
    }
    scaler = fit_train_scaler(x_train_filtered, scope=args.scaler_scope)
    x_train = apply_train_scaler(x_train_filtered, scaler)
    x_test = apply_train_scaler(x_test_filtered, scaler)
    payload = make_payload(
        train=SplitData(x=x_train, y=y_train, site="Iowa expanded rebuilt", source=str(args.master_df)),
        test=SplitData(x=x_test, y=y_test, site="Jim/UNM expanded rebuilt", source=str(args.master_df)),
        fs=args.fs,
        common_channels=channels,
        dataset_version=f"expanded_iowa_train_jim_test_trainfit_{args.scaler_scope}_0p3_30",
        notes=(
            f"Rebuilt from master_df with MNE FIR {args.low_hz}-{args.high_hz} Hz filter, "
            f"then train-fitted {args.scaler_scope} robust scaling. "
            f"Input unit alignment scales: Iowa={args.iowa_input_scale:g}, Jim={args.jim_input_scale:g}. "
            "Held-out test was excluded from scaler fit."
        ),
    )
    add_scaling_metadata(
        payload,
        dataset="expanded",
        scope=args.scaler_scope,
        scaler=scaler,
        train_subject_ids=train_subjects,
        test_subject_ids=test_subjects,
        pre_scaling_diagnostics=pre_scaling_diagnostics,
    )
    print(f"Train Iowa: n={len(x_train)}, PD={int(np.sum(y_train == 'PD'))}, HC={int(np.sum(y_train == 'HC'))}")
    print(f"Test Jim:   n={len(x_test)}, PD={int(np.sum(y_test == 'PD'))}, HC={int(np.sum(y_test == 'HC'))}")
    return payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build train-fitted robust-scaling EEG-PD payloads.")
    parser.add_argument("--dataset", choices=["original", "expanded"], required=True)
    parser.add_argument("--scaler-scope", choices=["global", "channel"], default="channel")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--fs", type=int, default=500)
    parser.add_argument("--low-hz", type=float, default=0.3)
    parser.add_argument("--high-hz", type=float, default=30.0)
    parser.add_argument("--min-required-len", type=int, default=5_000)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw/paper_original/interim"))
    parser.add_argument("--unm-variant", choices=[v.value for v in UnmVariant], default=UnmVariant.OFF_REST.value)
    parser.add_argument("--include-cpz", action="store_true")
    parser.add_argument("--master-df", type=Path, default=Path("data/processed/master_df.pkl"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--iowa-input-scale", type=float, default=1e6)
    parser.add_argument("--jim-input-scale", type=float, default=1.0)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output = args.output or default_output(args.dataset, args.scaler_scope)
    if output.exists() and not args.overwrite and not args.dry_run:
        raise FileExistsError(f"Output exists: {output}. Pass --overwrite or choose a new --output.")
    payload_or_summary = rebuild_original(args) if args.dataset == "original" else rebuild_expanded(args)
    if args.dry_run:
        print(json.dumps(payload_or_summary, indent=2, sort_keys=True))
        print(f"Dry run output would be: {output}")
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as f:
        pickle.dump(payload_or_summary, f, protocol=pickle.HIGHEST_PROTOCOL)
    print(f"Saved train-fitted payload: {output}")
    provenance = payload_or_summary.get("scaler_fit_provenance", {})
    print(json.dumps(provenance, indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
