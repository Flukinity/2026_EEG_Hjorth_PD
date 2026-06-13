from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import cheby2, filtfilt, sosfiltfilt

from script_bootstrap import add_project_paths

add_project_paths(__file__)

from eeg_pd_hjorth.raw_readers import normalize_channel_name, read_recording


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Diagnose numeric overflow in the 2-Hz-bank Chebyshev feature "
            "filter without changing pipeline behavior."
        )
    )
    parser.add_argument(
        "--recording",
        action="append",
        type=Path,
        default=[
            Path("data/interim/raw/PD1811.vhdr"),
            Path("data/interim/raw/Control1371.vhdr"),
            Path("data/interim/raw/825_2_PD_REST1.mat"),
        ],
    )
    parser.add_argument("--samples", type=int, default=30_000)
    parser.add_argument("--channels", type=int, default=8)
    parser.add_argument("--low-band", type=int, default=0)
    parser.add_argument("--high-band", type=int, default=10)
    parser.add_argument("--band-width", type=int, default=2)
    parser.add_argument("--output", type=Path, default=Path("reports/preprocessing_audit/filter_overflow_diagnostic.csv"))
    return parser.parse_args()


def normalized_columns(df: pd.DataFrame) -> dict[str, str]:
    out: dict[str, str] = {}
    for col in df.columns:
        if col == "time":
            continue
        out.setdefault(normalize_channel_name(str(col)), str(col))
    return out


def stable_sos_filter(data: np.ndarray, lowcut: float, highcut: float, fs: int, *, rs: float = 40, order: int = 4) -> np.ndarray:
    nyquist = 0.5 * fs
    low = max(0.01, lowcut) / nyquist
    high = min(nyquist - 0.1, highcut) / nyquist
    sos = cheby2(order, rs, [low, high], btype="band", output="sos")
    return sosfiltfilt(sos, data, axis=-1)


def legacy_direct_filter(
    data: np.ndarray,
    lowcut: float,
    highcut: float,
    fs: int,
    *,
    rs: float = 40,
    order: int = 4,
) -> np.ndarray:
    nyquist = 0.5 * fs
    low = max(0.01, lowcut) / nyquist
    high = min(nyquist - 0.1, highcut) / nyquist
    b, a = cheby2(order, rs, [low, high], btype="band")
    return filtfilt(b, a, data, axis=-1)


def summarize_values(arr: np.ndarray) -> dict[str, float | int | bool]:
    finite = np.isfinite(arr)
    finite_values = arr[finite]
    out: dict[str, float | int | bool] = {
        "finite_fraction": float(finite.mean()) if arr.size else 0.0,
        "has_nan": bool(np.isnan(arr).any()),
        "has_posinf": bool(np.isposinf(arr).any()),
        "has_neginf": bool(np.isneginf(arr).any()),
        "float32_overflow_risk": bool(np.nanmax(np.abs(arr)) > np.finfo(np.float32).max) if finite_values.size else True,
    }
    if finite_values.size:
        abs_values = np.abs(finite_values)
        out.update(
            {
                "min": float(np.min(finite_values)),
                "max": float(np.max(finite_values)),
                "abs_max": float(np.max(abs_values)),
                "abs_p99": float(np.percentile(abs_values, 99)),
                "abs_p999": float(np.percentile(abs_values, 99.9)),
                "abs_median": float(np.median(abs_values)),
            }
        )
    return out


def ba_coeff_summary(lowcut: float, highcut: float, fs: int, *, rs: float = 40, order: int = 4) -> dict[str, float]:
    nyquist = 0.5 * fs
    low = max(0.01, lowcut) / nyquist
    high = min(nyquist - 0.1, highcut) / nyquist
    b, a = cheby2(order, rs, [low, high], btype="band")
    return {
        "ba_a_abs_max": float(np.max(np.abs(a))),
        "ba_b_abs_max": float(np.max(np.abs(b))),
        "ba_a_abs_min_nonzero": float(np.min(np.abs(a[np.abs(a) > 0]))),
        "ba_b_abs_min_nonzero": float(np.min(np.abs(b[np.abs(b) > 0]))),
        "ba_a_dynamic_range": float(np.max(np.abs(a)) / np.min(np.abs(a[np.abs(a) > 0]))),
        "ba_b_dynamic_range": float(np.max(np.abs(b)) / np.min(np.abs(b[np.abs(b) > 0]))),
    }


def main() -> int:
    args = parse_args()
    rows: list[dict[str, object]] = []
    for recording in args.recording:
        df, fs = read_recording(recording)
        if fs is None:
            raise ValueError(f"Recording has no sampling rate: {recording}")
        columns = normalized_columns(df)
        channels = sorted(columns)[: args.channels]
        data = df[[columns[ch] for ch in channels]].to_numpy(dtype=np.float64).T[:, : args.samples]
        raw_summary = summarize_values(data)
        for low in range(args.low_band, args.high_band, args.band_width):
            high = low + args.band_width
            row_base = {
                "recording": str(recording),
                "fs": int(fs),
                "channels": len(channels),
                "samples": int(data.shape[1]),
                "band": f"{low}-{high}Hz",
                "lowcut": low,
                "highcut": high,
                "raw_abs_max": raw_summary.get("abs_max"),
                "raw_abs_p999": raw_summary.get("abs_p999"),
            }
            row_base.update(ba_coeff_summary(low, high, int(fs)))

            direct = legacy_direct_filter(data, low, high, int(fs))
            direct_summary = {f"direct_{key}": value for key, value in summarize_values(direct).items()}
            sos = stable_sos_filter(data, low, high, int(fs))
            sos_summary = {f"sos_{key}": value for key, value in summarize_values(sos).items()}
            finite_pair = np.isfinite(direct) & np.isfinite(sos)
            max_abs_diff = (
                float(np.max(np.abs(direct[finite_pair] - sos[finite_pair]))) if np.any(finite_pair) else np.nan
            )
            rows.append(
                {
                    **row_base,
                    **direct_summary,
                    **sos_summary,
                    "direct_vs_sos_max_abs_diff": max_abs_diff,
                }
            )

    out_df = pd.DataFrame(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(args.output, index=False)
    summary_path = args.output.with_suffix(".json")
    summary = {
        "output_csv": str(args.output),
        "n_rows": int(len(out_df)),
        "direct_overflow_risk_rows": int(out_df["direct_float32_overflow_risk"].sum()),
        "sos_overflow_risk_rows": int(out_df["sos_float32_overflow_risk"].sum()),
        "direct_nonfinite_rows": int((out_df["direct_finite_fraction"] < 1.0).sum()),
        "sos_nonfinite_rows": int((out_df["sos_finite_fraction"] < 1.0).sum()),
        "worst_direct_abs_max": float(out_df["direct_abs_max"].max()),
        "worst_sos_abs_max": float(out_df["sos_abs_max"].max()),
    }
    with summary_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
