from __future__ import annotations

import numpy as np


def select_channel_count(
    scores: np.ndarray,
    *,
    mode: str,
    cumulative_threshold: float,
    top_n: int,
    min_n: int,
) -> tuple[int, float]:
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    if n == 0:
        raise ValueError("Cannot select channels from an empty importance table")

    min_n = max(1, min(int(min_n), n))
    top_n = max(1, min(int(top_n), n))
    total = float(scores.sum())
    cumulative = np.cumsum(scores) / total if total > 0 else np.linspace(1 / n, 1, n)

    if mode == "cumulative":
        threshold = max(0.0, min(float(cumulative_threshold), 1.0))
        selected = int(np.searchsorted(cumulative, threshold) + 1)
    elif mode == "topn":
        selected = top_n
    elif mode == "elbow_score":
        selected = curve_elbow_count(scores, min_n=min_n)
    elif mode == "elbow_cumulative":
        selected = curve_elbow_count(cumulative, min_n=min_n)
    elif mode == "elbow_logscore":
        selected = curve_elbow_count(np.log1p(np.maximum(scores, 0.0)), min_n=min_n)
    elif mode == "elbow_second_derivative":
        selected = second_derivative_elbow_count(scores, min_n=min_n)
    elif mode == "elbow_min10":
        selected = curve_elbow_count(scores, min_n=max(min_n, min(10, n)))
    else:
        raise ValueError(f"Unknown channel selection mode: {mode!r}")

    selected = max(min_n, min(int(selected), n))
    return selected, float(cumulative[selected - 1])


def curve_elbow_count(values: np.ndarray, *, min_n: int) -> int:
    values = np.asarray(values, dtype=float)
    n = len(values)
    if n <= min_n:
        return n
    if np.allclose(values, values[0]):
        return min_n

    x = np.linspace(0.0, 1.0, n)
    y = (values - values.min()) / (values.max() - values.min() + 1e-12)
    start = np.array([x[0], y[0]])
    end = np.array([x[-1], y[-1]])
    line = end - start
    line_norm = np.linalg.norm(line)
    if line_norm == 0:
        return min_n

    points = np.column_stack([x, y])
    rel = points - start
    distances = np.abs(line[0] * rel[:, 1] - line[1] * rel[:, 0]) / line_norm
    elbow_idx = int(np.argmax(distances))
    return max(min_n, min(elbow_idx + 1, n))


def second_derivative_elbow_count(values: np.ndarray, *, min_n: int) -> int:
    values = np.asarray(values, dtype=float)
    n = len(values)
    if n <= min_n or n < 3:
        return min(n, min_n)
    if np.allclose(values, values[0]):
        return min_n

    y = (values - values.min()) / (values.max() - values.min() + 1e-12)
    second = np.diff(y, n=2)
    elbow_idx = int(np.argmax(np.abs(second)) + 2)
    return max(min_n, min(elbow_idx, n))


def band_elbow_count(scores: np.ndarray, *, min_bands: int) -> int:
    scores = np.asarray(scores, dtype=float)
    n = len(scores)
    if n <= min_bands:
        return n
    if np.allclose(scores, scores[0]):
        return min_bands

    x = np.linspace(0.0, 1.0, n)
    y = (scores - scores.min()) / (scores.max() - scores.min() + 1e-12)
    start = np.array([x[0], y[0]])
    end = np.array([x[-1], y[-1]])
    line = end - start
    line_norm = np.linalg.norm(line)
    if line_norm == 0:
        return min_bands
    points = np.column_stack([x, y])
    distances = np.abs(np.cross(line, points - start) / line_norm)
    elbow_idx = int(np.argmax(distances))
    return max(min_bands, min(elbow_idx + 1, n))
