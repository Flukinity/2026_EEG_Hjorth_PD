from __future__ import annotations

import argparse
import json
import os
import pickle
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import SplitData, make_payload
from eeg_pd_hjorth.raw_readers import normalize_channel_name, read_recording


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Build a tiny real-recording payload, run Python and Julia Hjorth "
            "feature-builder backends with primary QC, and compare outputs."
        )
    )
    parser.add_argument("--train-recording", type=Path, default=Path("data/interim/raw/PD1811.vhdr"))
    parser.add_argument("--test-recording", type=Path, default=Path("data/interim/raw/Control1371.vhdr"))
    parser.add_argument("--train-label", default="PD")
    parser.add_argument("--test-label", default="HC")
    parser.add_argument("--train-site", default="real_smoke_brainvision")
    parser.add_argument("--test-site", default="real_smoke_brainvision")
    parser.add_argument("--work-dir", type=Path, default=Path("/private/tmp/eeg_hjorth_real_payload_backend_smoke"))
    parser.add_argument("--samples", type=int, default=30_000)
    parser.add_argument("--channels", type=int, default=8)
    parser.add_argument("--high-band", type=int, default=4)
    parser.add_argument("--max-configs", type=int, default=1)
    parser.add_argument("--rtol", type=float, default=1e-6)
    parser.add_argument("--atol", type=float, default=1e-6)
    return parser.parse_args()


def normalized_channel_map(df: pd.DataFrame) -> dict[str, str]:
    out: dict[str, str] = {}
    for col in df.columns:
        if col == "time":
            continue
        out.setdefault(normalize_channel_name(str(col)), str(col))
    return out


def select_common_data(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    *,
    n_channels: int,
    n_samples: int,
) -> tuple[np.ndarray, np.ndarray, list[str]]:
    train_map = normalized_channel_map(train_df)
    test_map = normalized_channel_map(test_df)
    common = sorted(set(train_map) & set(test_map))
    if len(common) < n_channels:
        raise ValueError(f"Need {n_channels} common channels; found {len(common)}")
    channels = common[:n_channels]
    train = train_df[[train_map[ch] for ch in channels]].to_numpy(dtype=np.float32).T[:, :n_samples]
    test = test_df[[test_map[ch] for ch in channels]].to_numpy(dtype=np.float32).T[:, :n_samples]
    if train.shape[1] < n_samples or test.shape[1] < n_samples:
        raise ValueError(
            f"Need {n_samples} samples in both recordings; got train={train.shape[1]}, test={test.shape[1]}"
        )
    return train, test, channels


def write_real_payload(args: argparse.Namespace) -> Path:
    train_df, train_fs = read_recording(args.train_recording)
    test_df, test_fs = read_recording(args.test_recording)
    if train_fs is None or test_fs is None:
        raise ValueError(f"Both recordings need sampling rates; train={train_fs}, test={test_fs}")
    if int(train_fs) != int(test_fs):
        raise ValueError(f"Sampling rates differ: train={train_fs}, test={test_fs}")

    train, test, channels = select_common_data(
        train_df,
        test_df,
        n_channels=args.channels,
        n_samples=args.samples,
    )
    args.work_dir.mkdir(parents=True, exist_ok=True)
    payload_path = args.work_dir / "real_smoke_payload.pkl"
    payload = make_payload(
        train=SplitData([train], [args.train_label], site=args.train_site, source=str(args.train_recording)),
        test=SplitData([test], [args.test_label], site=args.test_site, source=str(args.test_recording)),
        fs=int(train_fs),
        common_channels=channels,
        dataset_version="real_recording_backend_smoke_v1",
        notes=(
            "Tiny smoke payload from real recordings. For backend/QC parity only; "
            "not a research dataset or performance-estimation artifact."
        ),
    )
    with payload_path.open("wb") as f:
        pickle.dump(payload, f, protocol=pickle.HIGHEST_PROTOCOL)

    meta = {
        "payload": str(payload_path),
        "train_recording": str(args.train_recording),
        "test_recording": str(args.test_recording),
        "fs": int(train_fs),
        "channels": channels,
        "samples": args.samples,
        "train_shape": list(train.shape),
        "test_shape": list(test.shape),
    }
    with (args.work_dir / "real_smoke_payload_meta.json").open("w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    return payload_path


def run_builder(args: argparse.Namespace, *, payload_path: Path, backend: str) -> Path:
    tag = f"real_payload_{backend}_qc_smoke"
    out_dir = args.work_dir / "features"
    qc_dir = args.work_dir / "qc_reports"
    julia_work_dir = args.work_dir / "julia_work"
    cmd = [
        sys.executable,
        str(PROJECT_ROOT / "scripts" / "build_unified_features_from_payload.py"),
        "--payload",
        str(payload_path),
        "--tag",
        tag,
        "--output-dir",
        str(out_dir),
        "--high-band",
        str(args.high_band),
        "--max-configs",
        str(args.max_configs),
        "--artifact-qc-mode",
        "robust_window_qc_standard",
        "--qc-report-dir",
        str(qc_dir),
        "--hjorth-backend",
        backend,
        "--overwrite",
    ]
    if backend == "julia":
        cmd.extend(["--julia-work-dir", str(julia_work_dir)])
    env = dict(os.environ)
    env.setdefault("MPLCONFIGDIR", str(args.work_dir / "mpl_cache"))
    subprocess.run(cmd, check=True, env=env)
    return out_dir / f"unified_features_cut_bands_{tag}.pkl"


def feature_keys(db: dict) -> list[str]:
    return sorted(key for key, value in db.items() if isinstance(value, dict) and {"jim", "iowa"} <= set(value))


def compare_feature_dbs(python_path: Path, julia_path: Path, *, rtol: float, atol: float) -> tuple[list[str], float]:
    with python_path.open("rb") as f:
        py_db = pickle.load(f)
    with julia_path.open("rb") as f:
        jl_db = pickle.load(f)
    keys = feature_keys(py_db)
    if keys != feature_keys(jl_db):
        raise AssertionError(f"Feature config keys differ: python={keys}, julia={feature_keys(jl_db)}")
    max_abs_diff = 0.0
    for key in keys:
        for split in ("jim", "iowa"):
            py_subjects = py_db[key][split]
            jl_subjects = jl_db[key][split]
            if len(py_subjects) != len(jl_subjects):
                raise AssertionError(f"Subject count mismatch for {key}/{split}")
            for idx, (py_arr, jl_arr) in enumerate(zip(py_subjects, jl_subjects)):
                if py_arr.shape != jl_arr.shape:
                    raise AssertionError(f"Shape mismatch for {key}/{split}/{idx}: {py_arr.shape} vs {jl_arr.shape}")
                diff = float(np.max(np.abs(py_arr - jl_arr))) if py_arr.size else 0.0
                max_abs_diff = max(max_abs_diff, diff)
                if not np.allclose(py_arr, jl_arr, rtol=rtol, atol=atol):
                    raise AssertionError(f"Feature mismatch for {key}/{split}/{idx}: max_abs_diff={diff}")
    return keys, max_abs_diff


def compare_qc_reports(args: argparse.Namespace, keys: list[str]) -> None:
    qc_root = args.work_dir / "qc_reports"
    for key in keys:
        for split in ("train", "test"):
            py_path = qc_root / "real_payload_python_qc_smoke" / key / f"{split}_rejected_windows.csv"
            jl_path = qc_root / "real_payload_julia_qc_smoke" / key / f"{split}_rejected_windows.csv"
            py = pd.read_csv(py_path)
            jl = pd.read_csv(jl_path)
            cols = ["subject_id", "window_index", "rejected_window", "bad_channel_fraction"]
            if not py[cols].equals(jl[cols]):
                raise AssertionError(f"QC rejected-window report differs for {key}/{split}")


def main() -> int:
    args = parse_args()
    payload_path = write_real_payload(args)
    python_path = run_builder(args, payload_path=payload_path, backend="python")
    julia_path = run_builder(args, payload_path=payload_path, backend="julia")
    keys, max_abs_diff = compare_feature_dbs(python_path, julia_path, rtol=args.rtol, atol=args.atol)
    compare_qc_reports(args, keys)
    print(
        "Real-payload Python/Julia backend smoke OK: "
        f"payload={payload_path}, configs={keys}, max_abs_diff={max_abs_diff:.3e}, "
        f"work_dir={args.work_dir}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
