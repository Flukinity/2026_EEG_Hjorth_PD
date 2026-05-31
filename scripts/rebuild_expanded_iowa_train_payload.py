from __future__ import annotations

import argparse
import pickle
import sys
from pathlib import Path

import mne
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from eeg_pd_hjorth.payload import SplitData, make_payload


def get_balanced_subject_ids(df: pd.DataFrame, session_keyword: str, *, seed: int) -> list[str]:
    session_mask = df["session"].str.lower().str.contains(session_keyword.lower())
    sub_df = df[session_mask]
    subj_labels = sub_df.groupby("subject_id")["label"].first()
    pd_subjects = sorted(subj_labels[subj_labels.astype(str).str.upper().str.contains("PD")].index.tolist())
    hc_subjects = sorted(subj_labels[subj_labels.astype(str).str.upper().str.contains("CONTROL")].index.tolist())
    min_count = min(len(pd_subjects), len(hc_subjects))
    rng = np.random.RandomState(seed)
    balanced_pd = rng.choice(pd_subjects, min_count, replace=False).tolist()
    balanced_hc = rng.choice(hc_subjects, min_count, replace=False).tolist()
    print(f"{session_keyword}: raw PD={len(pd_subjects)}, HC={len(hc_subjects)} -> balanced each={min_count}")
    return balanced_pd + balanced_hc


def common_valid_channels(df: pd.DataFrame, subject_ids: list[str]) -> list[str]:
    metadata_cols = {"subject_id", "label", "session", "time", "group"}
    candidates = [col for col in df.columns if col not in metadata_cols]
    common: set[str] | None = None
    for subject_id in subject_ids:
        subject_df = df[df["subject_id"] == subject_id]
        valid = set(subject_df[candidates].dropna(axis=1, how="all").columns)
        common = valid if common is None else common.intersection(valid)
    if common is None:
        return []
    return sorted(common)


def mne_filter(data: np.ndarray, *, fs: int, low_hz: float, high_hz: float) -> np.ndarray:
    return mne.filter.filter_data(
        np.nan_to_num(data.astype(np.float64)),
        sfreq=fs,
        l_freq=low_hz,
        h_freq=high_hz,
        verbose=False,
    ).astype(np.float32)


def summarize_site_stage(site_name: str, stage_name: str, subjects: list[np.ndarray]) -> dict[str, float | str]:
    if not subjects:
        return {"site": site_name, "stage": stage_name}
    subject_iqrs = []
    subject_abs_medians = []
    for subject in subjects:
        q75, q25 = np.percentile(subject, [75, 25], axis=1)
        subject_iqrs.append(float(np.median(np.abs(q75 - q25))))
        subject_abs_medians.append(float(np.median(np.abs(subject))))
    summary = {
        "site": site_name,
        "stage": stage_name,
        "n_subjects": len(subjects),
        "median_subject_iqr": float(np.median(subject_iqrs)),
        "min_subject_iqr": float(np.min(subject_iqrs)),
        "max_subject_iqr": float(np.max(subject_iqrs)),
        "median_subject_abs": float(np.median(subject_abs_medians)),
    }
    print(
        f"  [{site_name} | {stage_name}] "
        f"median subject IQR={summary['median_subject_iqr']:.6g}, "
        f"median |x|={summary['median_subject_abs']:.6g}"
    )
    return summary


def site_robust_scale_by_channel(subjects: list[np.ndarray]) -> tuple[list[np.ndarray], dict[str, float]]:
    if not subjects:
        return [], {}
    concat = np.concatenate(subjects, axis=1)
    med = np.median(concat, axis=1, keepdims=True)
    q75, q25 = np.percentile(concat, [75, 25], axis=1)
    iqr = (q75 - q25).reshape(-1, 1)
    iqr[iqr == 0] = 1.0
    stats = {
        "site_scaler_median_abs_iqr": float(np.median(np.abs(iqr))),
        "site_scaler_min_abs_iqr": float(np.min(np.abs(iqr))),
        "site_scaler_max_abs_iqr": float(np.max(np.abs(iqr))),
    }
    print(
        f"  site scaling: channels={concat.shape[0]}, samples={concat.shape[1]}, "
        f"median(|iqr|)={stats['site_scaler_median_abs_iqr']:.6g}"
    )
    scaled = [((subject - med) / iqr).astype(np.float32) for subject in subjects]
    return scaled, stats


def process_site(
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
    raw_subjects = []
    filtered_subjects = []
    labels = []
    for idx, subject_id in enumerate(subject_ids, start=1):
        if idx % 10 == 0 or idx == 1 or idx == len(subject_ids):
            print(f"  {site_name}: {idx}/{len(subject_ids)}", flush=True)
        subject_df = df[df["subject_id"] == subject_id].sort_values("time")
        signal = subject_df[channels].to_numpy(dtype=np.float64).T * input_scale
        raw_subjects.append(signal.astype(np.float32))
        label_raw = str(subject_df["label"].iloc[0]).upper()
        labels.append("PD" if "PD" in label_raw else "HC")
        filtered_subjects.append(mne_filter(signal, fs=fs, low_hz=low_hz, high_hz=high_hz))
    summarize_site_stage(site_name, "raw_unit_aligned", raw_subjects)
    summarize_site_stage(site_name, "filtered", filtered_subjects)
    scaled_subjects, scaler_stats = site_robust_scale_by_channel(filtered_subjects)
    scaled_summary = summarize_site_stage(site_name, "sitewise_scaled", scaled_subjects)
    scaled_summary.update(scaler_stats)
    return scaled_subjects, np.asarray(labels)


def main() -> None:
    parser = argparse.ArgumentParser(description="Rebuild expanded Iowa-train/Jim-test payload from master_df.")
    parser.add_argument("--master-df", type=Path, default=Path("data/processed/master_df.pkl"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/expanded_iowa_train_jim_test_raw_rebuilt_0p3_30.pkl"))
    parser.add_argument("--fs", type=int, default=500)
    parser.add_argument("--low-hz", type=float, default=0.3)
    parser.add_argument("--high-hz", type=float, default=30.0)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--iowa-input-scale",
        type=float,
        default=1e6,
        help="Scale Iowa/BrainVision rows from master_df to microvolts. Current master_df stores them in volts.",
    )
    parser.add_argument(
        "--jim-input-scale",
        type=float,
        default=1.0,
        help="Scale Jim/UNM .mat rows from master_df. They are already microvolt-scale in the current data.",
    )
    args = parser.parse_args()

    print(f"Loading master_df: {args.master_df}")
    with args.master_df.open("rb") as f:
        master_df = pickle.load(f)

    jim_subjects = get_balanced_subject_ids(master_df, "jim", seed=args.seed)
    iowa_subjects = get_balanced_subject_ids(master_df, "iowa", seed=args.seed)
    channels = common_valid_channels(master_df, jim_subjects + iowa_subjects)
    print(f"Common channels: {len(channels)}")

    print("\nProcessing Iowa as train...")
    x_iowa, y_iowa = process_site(
        master_df,
        iowa_subjects,
        channels,
        fs=args.fs,
        low_hz=args.low_hz,
        high_hz=args.high_hz,
        site_name="Iowa",
        input_scale=args.iowa_input_scale,
    )

    print("\nProcessing Jim/UNM as test...")
    x_jim, y_jim = process_site(
        master_df,
        jim_subjects,
        channels,
        fs=args.fs,
        low_hz=args.low_hz,
        high_hz=args.high_hz,
        site_name="Jim",
        input_scale=args.jim_input_scale,
    )

    payload = make_payload(
        train=SplitData(x=x_iowa, y=y_iowa, site="Iowa expanded rebuilt", source=str(args.master_df)),
        test=SplitData(x=x_jim, y=y_jim, site="Jim/UNM expanded rebuilt", source=str(args.master_df)),
        fs=args.fs,
        common_channels=channels,
        dataset_version="expanded_iowa_train_jim_test_rebuilt_0p3_30",
        notes=(
            f"Rebuilt from master_df with MNE FIR {args.low_hz}-{args.high_hz} Hz filter, "
            "then site-wise channel-wise robust scaling. Iowa is train and Jim/UNM is held-out test. "
            f"Input unit alignment scales: Iowa={args.iowa_input_scale:g}, Jim={args.jim_input_scale:g}."
        ),
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as f:
        pickle.dump(payload, f)

    print(f"\nSaved: {args.output}")
    print(f"Train Iowa: n={len(x_iowa)}, PD={int(np.sum(y_iowa == 'PD'))}, HC={int(np.sum(y_iowa == 'HC'))}")
    print(f"Test Jim:   n={len(x_jim)}, PD={int(np.sum(y_jim == 'PD'))}, HC={int(np.sum(y_jim == 'HC'))}")


if __name__ == "__main__":
    main()
