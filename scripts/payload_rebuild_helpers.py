from __future__ import annotations

import numpy as np


def summarize_split(name: str, x_list: list[np.ndarray], y: np.ndarray) -> None:
    counts = {label: int(np.sum(y == label)) for label in sorted(set(y.tolist()))}
    med_vars = [float(np.median(np.var(x, axis=1))) for x in x_list[: min(10, len(x_list))]]
    print(
        f"{name}: n={len(x_list)}, labels={counts}, channels={x_list[0].shape[0]}, "
        f"samples median={int(np.median([x.shape[1] for x in x_list]))}, "
        f"median channel-var(first10)={np.median(med_vars):.6g}"
    )


def summarize_site_stage(site_name: str, stage_name: str, subjects: list[np.ndarray]) -> dict[str, float | str]:
    if not subjects:
        return {"site": site_name, "stage": stage_name}
    subject_iqrs = []
    subject_abs_medians = []
    for subject in subjects:
        q75, q25 = np.percentile(subject, [75, 25], axis=1)
        subject_iqrs.append(float(np.median(np.abs(q75 - q25))))
        subject_abs_medians.append(float(np.median(np.abs(subject))))
    summary = {
        "site": site_name,
        "stage": stage_name,
        "n_subjects": len(subjects),
        "median_subject_iqr": float(np.median(subject_iqrs)),
        "min_subject_iqr": float(np.min(subject_iqrs)),
        "max_subject_iqr": float(np.max(subject_iqrs)),
        "median_subject_abs": float(np.median(subject_abs_medians)),
    }
    print(
        f"  [{site_name} | {stage_name}] "
        f"median subject IQR={summary['median_subject_iqr']:.6g}, "
        f"median |x|={summary['median_subject_abs']:.6g}"
    )
    return summary
