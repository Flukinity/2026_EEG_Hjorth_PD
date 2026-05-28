from __future__ import annotations

import argparse
import pickle
import sys
from pathlib import Path

import h5py
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from eeg_pd_hjorth.config import UNM_FILENAMES, UnmVariant
from eeg_pd_hjorth.payload import SplitData, make_payload


def get_channel_names(path: Path) -> list[str]:
    with h5py.File(path, "r") as f:
        names: list[str] = []
        for ref in np.asarray(f["Channel_location"]).flatten():
            chars = np.asarray(f[ref]).flatten()
            name = "".join(chr(int(c)) for c in chars if c > 0).strip().lower()
            names.append("cpz" if name == "pz" else name)
    return names


def extract_subjects(
    path: Path,
    all_names: list[str],
    common_channels: list[str],
    *,
    min_required_len: int = 5_000,
) -> tuple[list[np.ndarray], np.ndarray]:
    indices = [all_names.index(ch) for ch in common_channels]

    with h5py.File(path, "r") as f:
        eeg = f["EEG"]
        first_channel_ref = eeg[0, 0]
        level1 = f[first_channel_ref]
        n_conditions = level1.shape[0]
        n_subjects = f[level1[0, 0]].shape[0]

        bad_subjects: set[int] = set()
        for cond_idx in range(n_conditions):
            for sub_idx in range(n_subjects):
                lengths = []
                for ch_idx in indices:
                    ch_ref = eeg[ch_idx, 0]
                    data_ref = f[f[ch_ref][cond_idx, 0]][sub_idx, 0]
                    lengths.append(len(np.asarray(f[data_ref]).ravel()))
                if min(lengths) < min_required_len:
                    bad_subjects.add(sub_idx)

        if bad_subjects:
            print(f"{path.name}: dropping short subjects {sorted(bad_subjects)}")

        x_list: list[np.ndarray] = []
        y_list: list[str] = []
        for cond_idx in range(n_conditions):
            label = "PD" if cond_idx == 0 else "HC"
            for sub_idx in range(n_subjects):
                if sub_idx in bad_subjects:
                    continue
                signals = []
                for ch_idx in indices:
                    ch_ref = eeg[ch_idx, 0]
                    data_ref = f[f[ch_ref][cond_idx, 0]][sub_idx, 0]
                    signals.append(np.asarray(f[data_ref]).ravel().astype(np.float32))
                min_len = min(len(sig) for sig in signals)
                x_list.append(np.stack([sig[:min_len] for sig in signals], axis=0))
                y_list.append(label)

    return x_list, np.asarray(y_list)


def bandpass_filter(data: np.ndarray, *, fs: int, low_hz: float, high_hz: float) -> np.ndarray:
    import mne

    return mne.filter.filter_data(
        data.astype(np.float64),
        sfreq=fs,
        l_freq=low_hz,
        h_freq=high_hz,
        fir_design="firwin",
        verbose=False,
    ).astype(np.float32)


def site_robust_scale_global(x_list: list[np.ndarray]) -> list[np.ndarray]:
    concat = np.concatenate([x.ravel() for x in x_list])
    median = float(np.median(concat))
    q25, q75 = np.percentile(concat, [25, 75])
    iqr = float(q75 - q25) or 1.0
    print(f"  site robust stats: median={median:.6g}, iqr={iqr:.6g}, var={np.var(concat):.6g}")
    return [((x - median) / iqr).astype(np.float32) for x in x_list]


def summarize_split(name: str, x_list: list[np.ndarray], y: np.ndarray) -> None:
    counts = {label: int(np.sum(y == label)) for label in sorted(set(y.tolist()))}
    med_vars = [float(np.median(np.var(x, axis=1))) for x in x_list[: min(10, len(x_list))]]
    print(
        f"{name}: n={len(x_list)}, labels={counts}, channels={x_list[0].shape[0]}, "
        f"samples median={int(np.median([x.shape[1] for x in x_list]))}, "
        f"median channel-var(first10)={np.median(med_vars):.6g}"
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rebuild the paper-like UNM/Iowa raw payload.")
    parser.add_argument("--raw-dir", default="data/raw/paper_original/interim")
    parser.add_argument("--output", default="data/processed/paper_raw_standardized_data_0p3_30.pkl")
    parser.add_argument("--unm-variant", choices=[v.value for v in UnmVariant], default=UnmVariant.OFF_REST.value)
    parser.add_argument("--fs", type=int, default=500)
    parser.add_argument("--low-hz", type=float, default=0.3)
    parser.add_argument("--high-hz", type=float, default=30.0)
    parser.add_argument("--min-required-len", type=int, default=5_000)
    parser.add_argument(
        "--include-cpz",
        action="store_true",
        help="Keep CPz/Pz if it is common. By default it is excluded to match the 62-channel paper payload.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    raw_dir = Path(args.raw_dir)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    unm_variant = UnmVariant(args.unm_variant)
    jim_path = raw_dir / UNM_FILENAMES[unm_variant]
    iowa_path = raw_dir / "IowaData.mat"

    print(f"UNM/Jim source: {jim_path}")
    print(f"Iowa source:    {iowa_path}")

    names_jim = get_channel_names(jim_path)
    names_iowa = get_channel_names(iowa_path)
    common_channels = sorted(set(names_jim) & set(names_iowa))
    if not args.include_cpz:
        common_channels = [ch for ch in common_channels if ch != "cpz"]
    print(f"Common channels: {len(common_channels)}")

    print("\nExtracting UNM/Jim...")
    x_jim_raw, y_jim = extract_subjects(
        jim_path,
        names_jim,
        common_channels,
        min_required_len=args.min_required_len,
    )
    print("Filtering UNM/Jim...")
    x_jim_filtered = [bandpass_filter(x, fs=args.fs, low_hz=args.low_hz, high_hz=args.high_hz) for x in x_jim_raw]
    print("Scaling UNM/Jim...")
    x_jim = site_robust_scale_global(x_jim_filtered)

    print("\nExtracting Iowa...")
    x_iowa_raw, y_iowa = extract_subjects(
        iowa_path,
        names_iowa,
        common_channels,
        min_required_len=args.min_required_len,
    )
    print("Filtering Iowa...")
    x_iowa_filtered = [bandpass_filter(x, fs=args.fs, low_hz=args.low_hz, high_hz=args.high_hz) for x in x_iowa_raw]
    print("Scaling Iowa...")
    x_iowa = site_robust_scale_global(x_iowa_filtered)

    payload = make_payload(
        train=SplitData(x=x_jim, y=y_jim, site=f"UNM/Jim {unm_variant.value}", source=str(jim_path)),
        test=SplitData(x=x_iowa, y=y_iowa, site="Iowa", source=str(iowa_path)),
        fs=args.fs,
        common_channels=common_channels,
        dataset_version=f"paper_{unm_variant.value}_rebuilt",
        notes=f"Rebuilt from paper raw mat files with {args.low_hz}-{args.high_hz} Hz MNE FIR filter, then site-wise global robust scaling.",
    )

    with output.open("wb") as f:
        pickle.dump(payload, f)

    print(f"\nSaved: {output}")
    summarize_split("train", x_jim, y_jim)
    summarize_split("test", x_iowa, y_iowa)


if __name__ == "__main__":
    main()
