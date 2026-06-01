from __future__ import annotations

from pathlib import Path

import h5py
import numpy as np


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
