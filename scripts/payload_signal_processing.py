from __future__ import annotations

import numpy as np


def mne_bandpass_filter_paper(data: np.ndarray, *, fs: int, low_hz: float, high_hz: float) -> np.ndarray:
    import mne

    return mne.filter.filter_data(
        data.astype(np.float64),
        sfreq=fs,
        l_freq=low_hz,
        h_freq=high_hz,
        fir_design="firwin",
        verbose=False,
    ).astype(np.float32)


def mne_bandpass_filter_expanded(data: np.ndarray, *, fs: int, low_hz: float, high_hz: float) -> np.ndarray:
    import mne

    return mne.filter.filter_data(
        np.nan_to_num(data.astype(np.float64)),
        sfreq=fs,
        l_freq=low_hz,
        h_freq=high_hz,
        verbose=False,
    ).astype(np.float32)


def site_robust_scale_global(x_list: list[np.ndarray]) -> list[np.ndarray]:
    concat = np.concatenate([x.ravel() for x in x_list])
    median = float(np.median(concat))
    q25, q75 = np.percentile(concat, [25, 75])
    iqr = float(q75 - q25) or 1.0
    print(f"  site robust stats: median={median:.6g}, iqr={iqr:.6g}, var={np.var(concat):.6g}")
    return [((x - median) / iqr).astype(np.float32) for x in x_list]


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
