from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path

import numpy as np

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.features import compute_hjorth_params
from eeg_pd_hjorth.raw_readers import read_recording


def python_segment_hjorth(data: np.ndarray, *, fs: int, window_samples: int, step_samples: int) -> np.ndarray:
    rows = []
    for start in range(0, data.shape[1] - window_samples + 1, step_samples):
        segment = data[:, start : start + window_samples]
        rows.append(compute_hjorth_params(segment, fs=fs).reshape(-1))
    return np.asarray(rows, dtype=np.float64)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a one-recording Julia/Python Hjorth smoke parity check.")
    parser.add_argument("--recording", type=Path, default=Path("data/interim/raw/PD1811.vhdr"))
    parser.add_argument("--work-dir", type=Path, default=Path("/private/tmp/eeg_hjorth_julia_real_smoke"))
    parser.add_argument("--channels", type=int, default=8)
    parser.add_argument("--samples", type=int, default=5_000)
    parser.add_argument("--window-samples", type=int, default=1_000)
    parser.add_argument("--step-samples", type=int, default=250)
    parser.add_argument("--rtol", type=float, default=1e-9)
    parser.add_argument("--atol", type=float, default=1e-9)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    julia = shutil.which("julia")
    if julia is None:
        print("SKIP: julia executable not found on PATH.")
        return 77

    df, fs = read_recording(args.recording)
    if fs is None:
        raise ValueError(f"Recording has no sampling rate: {args.recording}")
    channel_cols = [col for col in df.columns if col != "time"][: args.channels]
    if not channel_cols:
        raise ValueError(f"Recording has no EEG channels: {args.recording}")
    data = df[channel_cols].to_numpy(dtype=np.float64).T[:, : args.samples]
    if data.shape[1] < args.window_samples:
        raise ValueError(
            f"Need at least {args.window_samples} samples after slicing; got {data.shape[1]} from {args.recording}"
        )

    args.work_dir.mkdir(parents=True, exist_ok=True)
    input_csv = args.work_dir / "real_recording_channels_by_samples.csv"
    output_csv = args.work_dir / "julia_hjorth_features.csv"
    np.savetxt(input_csv, data, delimiter=",")

    julia_script = PROJECT_ROOT / "julia" / "hjorth_features.jl"
    cmd = [
        julia,
        "--startup-file=no",
        str(julia_script),
        "--input-csv",
        str(input_csv),
        "--output-csv",
        str(output_csv),
        "--fs",
        str(fs),
        "--window-samples",
        str(args.window_samples),
        "--step-samples",
        str(args.step_samples),
    ]
    subprocess.run(cmd, check=True)

    py_features = python_segment_hjorth(
        data,
        fs=fs,
        window_samples=args.window_samples,
        step_samples=args.step_samples,
    )
    jl_features = np.loadtxt(output_csv, delimiter=",")
    if jl_features.ndim == 1:
        jl_features = jl_features.reshape(1, -1)

    if py_features.shape != jl_features.shape:
        raise AssertionError(f"Shape mismatch: python={py_features.shape}, julia={jl_features.shape}")
    max_abs_diff = float(np.max(np.abs(py_features - jl_features))) if py_features.size else 0.0
    if not np.allclose(py_features, jl_features, rtol=args.rtol, atol=args.atol):
        raise AssertionError(f"Numeric mismatch: max_abs_diff={max_abs_diff}")
    print(
        "Julia/Python real-recording Hjorth smoke OK: "
        f"recording={args.recording}, channels={len(channel_cols)}, samples={data.shape[1]}, "
        f"fs={fs}, shape={py_features.shape}, max_abs_diff={max_abs_diff:.3e}"
    )
    print(f"Artifacts: {args.work_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

