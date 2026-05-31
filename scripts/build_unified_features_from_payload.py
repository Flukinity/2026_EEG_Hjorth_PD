from __future__ import annotations

import argparse
import gc
import pickle
import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from eeg_pd_hjorth.features import cheby2_bandpass_filter, compute_hjorth_params
from eeg_pd_hjorth.payload import normalize_payload
from run_drop_mode_comparison import make_config_key


def config_grid() -> list[tuple[float, float, str]]:
    configs = []
    for window in [20.0, 30.0, 40.0, 50.0, 60.0]:
        for step in sorted({window / 4.0, window / 2.0, 3.0 * window / 4.0, window}):
            configs.append((window, step, make_config_key(window, step)))
    return configs


def segment_hjorth(filtered: np.ndarray, *, fs: int, window_sec: float, step_sec: float) -> np.ndarray:
    window_size = int(round(window_sec * fs))
    step_size = int(round(step_sec * fs))
    features = []
    for start in range(0, filtered.shape[1] - window_size + 1, step_size):
        segment = filtered[:, start : start + window_size]
        features.append(compute_hjorth_params(segment, fs=fs).reshape(-1))
    if not features:
        return np.zeros((0, filtered.shape[0] * 3), dtype=np.float32)
    return np.asarray(features, dtype=np.float32)


def build_split_features(
    subjects: list[np.ndarray],
    *,
    fs: int,
    bands: list[tuple[int, int]],
    configs: list[tuple[float, float, str]],
) -> dict[str, list[list[np.ndarray]]]:
    chunks = {key: [[] for _ in subjects] for _, _, key in configs}
    for band_idx, (low, high) in enumerate(bands, start=1):
        print(f"  Band {band_idx}/{len(bands)}: {low}-{high} Hz", flush=True)
        for subject_idx, subject in enumerate(subjects):
            filtered = cheby2_bandpass_filter(np.asarray(subject, dtype=np.float64), low, high, fs).astype(np.float32)
            for window, step, key in configs:
                chunks[key][subject_idx].append(segment_hjorth(filtered, fs=fs, window_sec=window, step_sec=step))
    return chunks


def concat_chunks(chunks: dict[str, list[list[np.ndarray]]]) -> dict[str, list[np.ndarray]]:
    out = {}
    for key, subject_chunks in chunks.items():
        out[key] = [np.concatenate(parts, axis=1).astype(np.float32) for parts in subject_chunks]
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Build unified Hjorth feature DB from a train/test raw payload.")
    parser.add_argument("--payload", type=Path, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed"))
    parser.add_argument("--low-band", type=int, default=0)
    parser.add_argument("--high-band", type=int, default=30)
    parser.add_argument("--band-width", type=int, default=2)
    args = parser.parse_args()

    with args.payload.open("rb") as f:
        payload = normalize_payload(pickle.load(f))

    fs = int(payload.get("fs", 500))
    bands = [(low, low + args.band_width) for low in range(args.low_band, args.high_band, args.band_width)]
    configs = config_grid()
    print(f"Payload: {args.payload}")
    x_train = payload["X_train"]
    x_test = payload["X_test"]
    print(f"Train subjects: {len(x_train)}, Test subjects: {len(x_test)}")
    print(f"Channels: {len(payload['common_channels'])}, Bands: {len(bands)}, Configs: {len(configs)}")

    db = {"common_channels": list(payload["common_channels"])}
    print("\nBuilding train features...")
    train_chunks = build_split_features(x_train, fs=fs, bands=bands, configs=configs)
    train_features = concat_chunks(train_chunks)
    del train_chunks
    payload.pop("X_train", None)
    payload.pop("X_jim", None)
    del x_train
    gc.collect()

    print("\nBuilding test features...")
    test_chunks = build_split_features(x_test, fs=fs, bands=bands, configs=configs)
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
    out_path = args.output_dir / f"unified_features_cut_bands_{args.tag}.pkl"
    with out_path.open("wb") as f:
        pickle.dump(db, f, protocol=pickle.HIGHEST_PROTOCOL)

    print(f"\nSaved: {out_path}")
    sample_key = configs[0][2]
    print(f"Sample {sample_key}: train={len(db[sample_key]['jim'])}, test={len(db[sample_key]['iowa'])}, shape={db[sample_key]['jim'][0].shape}")


if __name__ == "__main__":
    main()
