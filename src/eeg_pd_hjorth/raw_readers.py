from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import scipy.io


def read_recording(path: str | Path) -> tuple[pd.DataFrame, int | None]:
    """Read one supported EEG file into a sample-by-channel DataFrame.

    `.vhdr` files are BrainVision headers and automatically point to their
    paired `.eeg` and `.vmrk` files. `.mat` files are read with the common
    EEGLAB `EEG.data` structure used by the expanded raw folder.
    """

    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".vhdr":
        return read_brainvision(path)
    if suffix == ".mat":
        return read_eeglab_mat(path)
    raise ValueError(f"Unsupported EEG file type: {path}")


def read_brainvision(path: str | Path) -> tuple[pd.DataFrame, int | None]:
    try:
        import mne
    except ImportError as exc:
        raise ImportError("Reading BrainVision files requires mne") from exc

    raw = mne.io.read_raw_brainvision(path, preload=True, verbose=False)
    # MNE stores EEG internally in SI units (V). The BrainVision headers in
    # the UI/Iowa dataset declare microvolt units, and the EEGLAB .mat files
    # used for UNM/Jim are already in a microvolt-scale representation, so
    # return BrainVision recordings in microvolts for a consistent raw scale.
    data, times = raw.get_data(return_times=True)
    data = data * 1e6
    df = pd.DataFrame(data.T, columns=raw.ch_names)
    df.insert(0, "time", times)
    return df, int(raw.info["sfreq"])


def read_eeglab_mat(path: str | Path) -> tuple[pd.DataFrame, int | None]:
    mat = scipy.io.loadmat(path)
    if "EEG" not in mat:
        raise ValueError(f"{path} does not contain an EEGLAB EEG struct")
    eeg = mat["EEG"][0, 0]
    data = np.asarray(eeg["data"])
    if data.ndim == 3:
        data = data.reshape(data.shape[0], -1)

    channels = _eeglab_channel_names(eeg, data.shape[0])
    df = pd.DataFrame(data.T, columns=channels)
    fs = _extract_srate(eeg)
    if fs:
        df.insert(0, "time", np.arange(len(df)) / fs)
    return df, fs


def _extract_srate(eeg: Any) -> int | None:
    try:
        return int(float(np.asarray(eeg["srate"]).squeeze()))
    except Exception:
        return None


def _eeglab_channel_names(eeg: Any, n_channels: int) -> list[str]:
    try:
        chanlocs = eeg["chanlocs"][0]
        names = []
        for chanloc in chanlocs:
            label = chanloc["labels"]
            arr = np.asarray(label).squeeze()
            names.append(str(arr.item() if arr.shape == () else arr[0]))
        return names
    except Exception:
        return [f"CH_{i + 1}" for i in range(n_channels)]


def normalize_channel_name(name: str) -> str:
    fixed = str(name).strip()
    if fixed == "Pz":
        return "CPz"
    return fixed


def common_eeg_channels(recordings: list[pd.DataFrame]) -> list[str]:
    channel_sets = []
    for df in recordings:
        channels = {normalize_channel_name(c) for c in df.columns if c != "time"}
        channel_sets.append(channels)
    if not channel_sets:
        return []
    return sorted(set.intersection(*channel_sets))
