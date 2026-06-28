from __future__ import annotations

import gc
import json
import pickle
import shutil
import subprocess
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.features import cheby2_bandpass_filter, compute_hjorth_params
from eeg_pd_hjorth.payload import normalize_payload
from eeg_pd_hjorth.preprocessing import ArtifactQC, ArtifactQCConfig
from eeg_pd_hjorth.reports.qc_reports import summarize_qc
from pipeline_cli_args import parse_build_unified_features_args
from pipeline_tagging import make_config_key


def config_grid() -> list[tuple[float, float, str]]:
    configs = []
    for window in [20.0, 30.0, 40.0, 50.0, 60.0]:
        for step in sorted({window / 4.0, window / 2.0, 3.0 * window / 4.0, window}):
            configs.append((window, step, make_config_key(window, step)))
    return configs


def qc_config_for_mode(mode: str) -> ArtifactQCConfig:
    if mode in {"off", "minimal_no_extra_rejection"}:
        return ArtifactQCConfig(threshold_mode="none")
    if mode == "robust_window_qc_mild":
        return ArtifactQCConfig(
            within_window_quantile=0.999,
            train_tail_quantile=0.995,
            mad_z=5.0,
            mad_multiplier=5.0,
            bad_channel_fraction_to_reject_window=0.30,
            max_bad_channel_fraction_per_window=0.30,
        )
    if mode == "robust_window_qc_retention_rescue":
        return ArtifactQCConfig(
            within_window_quantile=0.9995,
            train_tail_quantile=0.9975,
            mad_z=6.0,
            mad_multiplier=6.0,
            bad_channel_fraction_to_reject_window=0.40,
            max_bad_channel_fraction_per_window=0.40,
        )
    if mode == "robust_window_qc_standard":
        return ArtifactQCConfig()
    if mode == "robust_window_qc_strict":
        return ArtifactQCConfig(
            within_window_quantile=0.990,
            train_tail_quantile=0.975,
            extreme_quantile=0.975,
            mad_z=3.5,
            mad_multiplier=3.5,
            bad_channel_fraction_to_reject_window=0.10,
            max_bad_channel_fraction_per_window=0.10,
        )
    raise ValueError(f"Unknown artifact QC mode: {mode}")


def window_starts(n_samples: int, *, fs: int, window_sec: float, step_sec: float) -> list[int]:
    window_size = int(round(window_sec * fs))
    step_size = int(round(step_sec * fs))
    if window_size <= 0 or step_size <= 0:
        raise ValueError("window_sec and step_sec must be positive")
    return list(range(0, n_samples - window_size + 1, step_size))


def make_windows_for_qc(
    subjects: list[np.ndarray],
    *,
    fs: int,
    window_sec: float,
    step_sec: float,
    split: str,
    labels: list[Any] | np.ndarray | None,
    site_id: str,
) -> tuple[np.ndarray, pd.DataFrame, list[int]]:
    window_size = int(round(window_sec * fs))
    windows: list[np.ndarray] = []
    rows: list[dict[str, Any]] = []
    counts: list[int] = []
    for subject_idx, subject in enumerate(subjects):
        arr = np.asarray(subject, dtype=np.float32)
        starts = window_starts(arr.shape[1], fs=fs, window_sec=window_sec, step_sec=step_sec)
        counts.append(len(starts))
        label = labels[subject_idx] if labels is not None and subject_idx < len(labels) else ""
        for window_idx, start in enumerate(starts):
            end = start + window_size
            windows.append(arr[:, start:end])
            rows.append(
                {
                    "split": split,
                    "subject_index": subject_idx,
                    "subject_id": f"{split}_{subject_idx:03d}",
                    "label": label,
                    "site_id": site_id,
                    "window_index": window_idx,
                    "start_sample": start,
                    "end_sample": end,
                    "start_time_sec": start / fs,
                    "end_time_sec": end / fs,
                }
            )
    if not windows:
        return np.zeros((0, 0, 0), dtype=np.float32), pd.DataFrame(rows), counts
    return np.asarray(windows, dtype=np.float32), pd.DataFrame(rows), counts


def make_subject_windows_for_qc(
    subject: np.ndarray,
    *,
    fs: int,
    window_sec: float,
    step_sec: float,
    split: str,
    subject_idx: int,
    label: Any,
    site_id: str,
) -> tuple[np.ndarray, pd.DataFrame, int]:
    window_size = int(round(window_sec * fs))
    arr = np.asarray(subject, dtype=np.float32)
    starts = window_starts(arr.shape[1], fs=fs, window_sec=window_sec, step_sec=step_sec)
    windows: list[np.ndarray] = []
    rows: list[dict[str, Any]] = []
    for window_idx, start in enumerate(starts):
        end = start + window_size
        windows.append(arr[:, start:end])
        rows.append(
            {
                "split": split,
                "subject_index": subject_idx,
                "subject_id": f"{split}_{subject_idx:03d}",
                "label": label,
                "site_id": site_id,
                "window_index": window_idx,
                "start_sample": start,
                "end_sample": end,
                "start_time_sec": start / fs,
                "end_time_sec": end / fs,
            }
        )
    if not windows:
        return np.zeros((0, arr.shape[0], window_size), dtype=np.float32), pd.DataFrame(rows), 0
    return np.asarray(windows, dtype=np.float32), pd.DataFrame(rows), len(starts)


def concat_score_chunks(chunks: list[dict[str, np.ndarray]]) -> dict[str, np.ndarray]:
    if not chunks:
        return {}
    out: dict[str, np.ndarray] = {}
    for name in chunks[0]:
        out[name] = np.concatenate([chunk[name] for chunk in chunks], axis=0)
    return out


def score_subjects_for_qc(
    qc: ArtifactQC,
    subjects: list[np.ndarray],
    *,
    fs: int,
    window_sec: float,
    step_sec: float,
    split: str,
    labels: list[Any] | np.ndarray | None,
    site_id: str,
) -> tuple[dict[str, np.ndarray], pd.DataFrame, list[int]]:
    score_chunks: list[dict[str, np.ndarray]] = []
    meta_chunks: list[pd.DataFrame] = []
    counts: list[int] = []
    for subject_idx, subject in enumerate(subjects):
        label = labels[subject_idx] if labels is not None and subject_idx < len(labels) else ""
        windows, meta, count = make_subject_windows_for_qc(
            subject,
            fs=fs,
            window_sec=window_sec,
            step_sec=step_sec,
            split=split,
            subject_idx=subject_idx,
            label=label,
            site_id=site_id,
        )
        counts.append(count)
        meta_chunks.append(meta)
        if count:
            score_chunks.append(qc.score(windows))
        del windows
    meta_df = pd.concat(meta_chunks, ignore_index=True) if meta_chunks else pd.DataFrame()
    return concat_score_chunks(score_chunks), meta_df, counts


def split_retained_by_subject(retained: np.ndarray, counts: list[int]) -> list[np.ndarray]:
    masks = []
    offset = 0
    for count in counts:
        masks.append(np.asarray(retained[offset : offset + count], dtype=bool))
        offset += count
    return masks


def write_qc_reports(
    *,
    report_dir: Path,
    tag: str,
    config_key: str,
    mode: str,
    qc: ArtifactQC,
    split_reports: dict[str, dict[str, pd.DataFrame]],
) -> None:
    out_dir = report_dir / tag / config_key
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "artifact_thresholds.json").open("w", encoding="utf-8") as f:
        json.dump(
            {
                "artifact_qc_mode": mode,
                "config_key": config_key,
                "config": asdict(qc.config),
                "thresholds": qc.thresholds_,
            },
            f,
            indent=2,
            default=lambda obj: obj.tolist() if hasattr(obj, "tolist") else obj,
        )
    for split, reports in split_reports.items():
        reports["artifact_scores"].to_csv(out_dir / f"{split}_artifact_scores.csv", index=False)
        reports["rejected_windows"].to_csv(out_dir / f"{split}_rejected_windows.csv", index=False)
        for name, summary in summarize_qc(reports["rejected_windows"]).items():
            summary.to_csv(out_dir / f"{split}_{name}.csv", index=False)


def build_qc_masks(
    train_subjects: list[np.ndarray],
    test_subjects: list[np.ndarray],
    *,
    y_train: list[Any] | np.ndarray | None,
    y_test: list[Any] | np.ndarray | None,
    fs: int,
    configs: list[tuple[float, float, str]],
    mode: str,
    report_dir: Path,
    tag: str,
    train_site: str,
    test_site: str,
) -> tuple[dict[str, list[np.ndarray]], dict[str, list[np.ndarray]]]:
    train_masks: dict[str, list[np.ndarray]] = {}
    test_masks: dict[str, list[np.ndarray]] = {}
    for window, step, key in configs:
        print(f"  QC {key}: fit train, transform train/test", flush=True)
        qc = ArtifactQC(qc_config_for_mode(mode))
        train_scores, train_meta, train_counts = score_subjects_for_qc(
            qc,
            train_subjects,
            fs=fs,
            window_sec=window,
            step_sec=step,
            split="train",
            labels=y_train,
            site_id=train_site,
        )
        test_scores, test_meta, test_counts = score_subjects_for_qc(
            qc,
            test_subjects,
            fs=fs,
            window_sec=window,
            step_sec=step,
            split="test",
            labels=y_test,
            site_id=test_site,
        )
        qc.fit_scores(train_scores, train_meta)
        train_retained, train_score_df, train_rejected = qc.transform_scores(train_scores, train_meta)
        test_retained, test_score_df, test_rejected = qc.transform_scores(test_scores, test_meta)
        train_masks[key] = split_retained_by_subject(train_retained, train_counts)
        test_masks[key] = split_retained_by_subject(test_retained, test_counts)
        write_qc_reports(
            report_dir=report_dir,
            tag=tag,
            config_key=key,
            mode=mode,
            qc=qc,
            split_reports={
                "train": {"artifact_scores": train_score_df, "rejected_windows": train_rejected},
                "test": {"artifact_scores": test_score_df, "rejected_windows": test_rejected},
            },
        )
    return train_masks, test_masks


def segment_hjorth(
    filtered: np.ndarray,
    *,
    fs: int,
    window_sec: float,
    step_sec: float,
    retained_mask: np.ndarray | None = None,
    backend: str = "python",
    julia_work_dir: Path | None = None,
    julia_prefix: str = "subject",
) -> np.ndarray:
    if backend == "julia":
        return segment_hjorth_julia(
            filtered,
            fs=fs,
            window_sec=window_sec,
            step_sec=step_sec,
            retained_mask=retained_mask,
            work_dir=julia_work_dir or Path("/private/tmp/eeg_hjorth_julia_backend"),
            prefix=julia_prefix,
        )
    if backend != "python":
        raise ValueError(f"Unknown Hjorth backend: {backend}")
    window_size = int(round(window_sec * fs))
    features = []
    starts = window_starts(filtered.shape[1], fs=fs, window_sec=window_sec, step_sec=step_sec)
    if retained_mask is not None and len(retained_mask) != len(starts):
        raise ValueError(f"retained_mask length {len(retained_mask)} does not match window count {len(starts)}")
    for window_idx, start in enumerate(starts):
        if retained_mask is not None and not retained_mask[window_idx]:
            continue
        segment = filtered[:, start : start + window_size]
        features.append(compute_hjorth_params(segment, fs=fs).reshape(-1))
    if not features:
        return np.zeros((0, filtered.shape[0] * 3), dtype=np.float32)
    return np.asarray(features, dtype=np.float32)


def segment_hjorth_julia(
    filtered: np.ndarray,
    *,
    fs: int,
    window_sec: float,
    step_sec: float,
    retained_mask: np.ndarray | None,
    work_dir: Path,
    prefix: str,
) -> np.ndarray:
    starts = window_starts(filtered.shape[1], fs=fs, window_sec=window_sec, step_sec=step_sec)
    if retained_mask is not None and len(retained_mask) != len(starts):
        raise ValueError(f"retained_mask length {len(retained_mask)} does not match window count {len(starts)}")
    if not starts:
        return np.zeros((0, filtered.shape[0] * 3), dtype=np.float32)

    julia = shutil.which("julia")
    if julia is None:
        raise RuntimeError("Hjorth backend 'julia' requested, but julia is not on PATH")
    work_dir.mkdir(parents=True, exist_ok=True)
    safe_prefix = "".join(ch if ch.isalnum() or ch in {"-", "_"} else "_" for ch in prefix)
    input_csv = work_dir / f"{safe_prefix}_input.csv"
    output_csv = work_dir / f"{safe_prefix}_features.csv"
    np.savetxt(input_csv, np.asarray(filtered, dtype=np.float64), delimiter=",")
    subprocess.run(
        [
            julia,
            "--startup-file=no",
            str(PROJECT_ROOT / "julia" / "hjorth_features.jl"),
            "--input-csv",
            str(input_csv),
            "--output-csv",
            str(output_csv),
            "--fs",
            str(fs),
            "--window-samples",
            str(int(round(window_sec * fs))),
            "--step-samples",
            str(int(round(step_sec * fs))),
        ],
        check=True,
    )
    features = np.loadtxt(output_csv, delimiter=",")
    if features.ndim == 1:
        features = features.reshape(1, -1)
    if retained_mask is not None:
        features = features[np.asarray(retained_mask, dtype=bool)]
    return np.asarray(features, dtype=np.float32)


def build_split_features(
    subjects: list[np.ndarray],
    *,
    fs: int,
    bands: list[tuple[int, int]],
    configs: list[tuple[float, float, str]],
    retained_masks: dict[str, list[np.ndarray]] | None = None,
    hjorth_backend: str = "python",
    julia_work_dir: Path | None = None,
    split_name: str = "split",
) -> dict[str, list[list[np.ndarray]]]:
    chunks = {key: [[] for _ in subjects] for _, _, key in configs}
    for band_idx, (low, high) in enumerate(bands, start=1):
        print(f"  Band {band_idx}/{len(bands)}: {low}-{high} Hz", flush=True)
        for subject_idx, subject in enumerate(subjects):
            filtered = cheby2_bandpass_filter(np.asarray(subject, dtype=np.float64), low, high, fs).astype(np.float32)
            for window, step, key in configs:
                mask = retained_masks[key][subject_idx] if retained_masks is not None else None
                chunks[key][subject_idx].append(
                    segment_hjorth(
                        filtered,
                        fs=fs,
                        window_sec=window,
                        step_sec=step,
                        retained_mask=mask,
                        backend=hjorth_backend,
                        julia_work_dir=julia_work_dir,
                        julia_prefix=f"{split_name}_sub{subject_idx:03d}_band{band_idx:02d}_{key}",
                    )
                )
    return chunks


def concat_chunks(chunks: dict[str, list[list[np.ndarray]]]) -> dict[str, list[np.ndarray]]:
    out = {}
    for key, subject_chunks in chunks.items():
        out[key] = [np.concatenate(parts, axis=1).astype(np.float32) for parts in subject_chunks]
    return out


def main() -> None:
    args = parse_build_unified_features_args()

    with args.payload.open("rb") as f:
        payload = normalize_payload(pickle.load(f))

    fs = int(payload.get("fs", 500))
    bands = [(low, low + args.band_width) for low in range(args.low_band, args.high_band, args.band_width)]
    configs = config_grid()
    if args.max_configs is not None:
        configs = configs[: args.max_configs]
    print(f"Payload: {args.payload}")
    x_train = payload["X_train"]
    x_test = payload["X_test"]
    if args.max_subjects_per_split is not None:
        x_train = x_train[: args.max_subjects_per_split]
        x_test = x_test[: args.max_subjects_per_split]
        if "y_train" in payload:
            payload["y_train"] = payload["y_train"][: args.max_subjects_per_split]
        if "y_test" in payload:
            payload["y_test"] = payload["y_test"][: args.max_subjects_per_split]
    print(f"Train subjects: {len(x_train)}, Test subjects: {len(x_test)}")
    print(f"Channels: {len(payload['common_channels'])}, Bands: {len(bands)}, Configs: {len(configs)}")
    print(f"Artifact QC mode: {args.artifact_qc_mode}")
    print(f"Hjorth backend: {args.hjorth_backend}")
    if args.dry_run:
        print("Dry run: no feature DB or QC report files will be written.")
        return
    out_path = args.output_dir / f"unified_features_cut_bands_{args.tag}.pkl"
    if out_path.exists() and not args.overwrite:
        raise FileExistsError(f"Refusing to overwrite existing feature DB: {out_path}. Pass --overwrite only if intentional.")

    train_masks = None
    test_masks = None
    if args.artifact_qc_mode != "off":
        print("\nFitting artifact QC masks on train windows and applying to train/test...")
        train_masks, test_masks = build_qc_masks(
            x_train,
            x_test,
            y_train=payload.get("y_train"),
            y_test=payload.get("y_test"),
            fs=fs,
            configs=configs,
            mode=args.artifact_qc_mode,
            report_dir=args.qc_report_dir,
            tag=args.tag,
            train_site=str(payload.get("train_site", "train")),
            test_site=str(payload.get("test_site", "test")),
        )

    db = {"common_channels": list(payload["common_channels"])}
    db["hjorth_backend"] = {
        "backend": args.hjorth_backend,
        "julia_work_dir": str(args.julia_work_dir) if args.hjorth_backend == "julia" else None,
        "status": "experimental" if args.hjorth_backend == "julia" else "reference",
    }
    if args.artifact_qc_mode != "off":
        db["artifact_qc"] = {
            "mode": args.artifact_qc_mode,
            "qc_report_dir": str(args.qc_report_dir / args.tag),
            "fit_split": "train",
            "heldout_excluded_from_fit": True,
        }
    print("\nBuilding train features...")
    train_chunks = build_split_features(
        x_train,
        fs=fs,
        bands=bands,
        configs=configs,
        retained_masks=train_masks,
        hjorth_backend=args.hjorth_backend,
        julia_work_dir=args.julia_work_dir / args.tag / "train" if args.hjorth_backend == "julia" else None,
        split_name="train",
    )
    train_features = concat_chunks(train_chunks)
    del train_chunks
    payload.pop("X_train", None)
    payload.pop("X_jim", None)
    del x_train
    gc.collect()

    print("\nBuilding test features...")
    test_chunks = build_split_features(
        x_test,
        fs=fs,
        bands=bands,
        configs=configs,
        retained_masks=test_masks,
        hjorth_backend=args.hjorth_backend,
        julia_work_dir=args.julia_work_dir / args.tag / "test" if args.hjorth_backend == "julia" else None,
        split_name="test",
    )
    test_features = concat_chunks(test_chunks)
    del test_chunks
    payload.pop("X_test", None)
    payload.pop("X_iowa", None)
    del x_test
    gc.collect()

    for _, _, key in configs:
        db[key] = {"jim": train_features[key], "iowa": test_features[key]}
    del train_features, test_features
    gc.collect()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as f:
        pickle.dump(db, f, protocol=pickle.HIGHEST_PROTOCOL)

    print(f"\nSaved: {out_path}")
    sample_key = configs[0][2]
    print(f"Sample {sample_key}: train={len(db[sample_key]['jim'])}, test={len(db[sample_key]['iowa'])}, shape={db[sample_key]['jim'][0].shape}")


if __name__ == "__main__":
    main()
