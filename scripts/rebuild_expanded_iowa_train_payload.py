from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np
import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import SplitData, make_payload
from pipeline_cli_args import parse_rebuild_expanded_iowa_train_payload_args
from payload_expanded_selection import common_valid_channels, get_balanced_subject_ids
from payload_rebuild_helpers import summarize_site_stage
from payload_signal_processing import mne_bandpass_filter_expanded, site_robust_scale_by_channel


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
        filtered_subjects.append(mne_bandpass_filter_expanded(signal, fs=fs, low_hz=low_hz, high_hz=high_hz))
    summarize_site_stage(site_name, "raw_unit_aligned", raw_subjects)
    summarize_site_stage(site_name, "filtered", filtered_subjects)
    scaled_subjects, scaler_stats = site_robust_scale_by_channel(filtered_subjects)
    scaled_summary = summarize_site_stage(site_name, "sitewise_scaled", scaled_subjects)
    scaled_summary.update(scaler_stats)
    return scaled_subjects, np.asarray(labels)


def main() -> None:
    args = parse_rebuild_expanded_iowa_train_payload_args()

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
