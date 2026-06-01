from __future__ import annotations

import hashlib
import json
import pickle
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import normalize_payload
from pipeline_cli_args import parse_payload_snapshot_args


def sha256_text(values: list[str]) -> str:
    payload = json.dumps(values, ensure_ascii=True, sort_keys=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def sha256_array(array: np.ndarray) -> str:
    contiguous = np.ascontiguousarray(array)
    digest = hashlib.sha256()
    digest.update(str(contiguous.dtype).encode("ascii"))
    digest.update(json.dumps(contiguous.shape).encode("ascii"))
    digest.update(contiguous.view(np.uint8))
    return digest.hexdigest()


def label_counts(y: list[Any] | np.ndarray) -> dict[str, int]:
    labels = [str(value).upper() for value in y]
    return dict(sorted(Counter(labels).items()))


def subject_brief(subject: np.ndarray) -> dict[str, Any]:
    arr = np.asarray(subject)
    finite = np.isfinite(arr)
    if not bool(np.any(finite)):
        return {
            "shape": list(arr.shape),
            "dtype": str(arr.dtype),
            "finite_fraction": 0.0,
        }
    finite_values = arr[finite]
    return {
        "shape": list(arr.shape),
        "dtype": str(arr.dtype),
        "finite_fraction": float(np.mean(finite)),
        "mean": float(np.mean(finite_values)),
        "std": float(np.std(finite_values)),
        "median": float(np.median(finite_values)),
        "q25": float(np.percentile(finite_values, 25)),
        "q75": float(np.percentile(finite_values, 75)),
        "min": float(np.min(finite_values)),
        "max": float(np.max(finite_values)),
    }


def summarize_split(
    payload: dict[str, Any],
    split: str,
    *,
    include_array_hashes: bool,
) -> dict[str, Any]:
    x_list = list(payload[f"X_{split}"])
    y = np.asarray(payload[f"y_{split}"])
    shapes = [list(np.asarray(subject).shape) for subject in x_list]
    sample_lengths = [shape[1] for shape in shapes if len(shape) > 1]
    channel_counts = sorted({shape[0] for shape in shapes if shape})
    summary: dict[str, Any] = {
        "site": payload.get(f"{split}_site"),
        "source": payload.get(f"{split}_source"),
        "n_subjects": len(x_list),
        "label_counts": label_counts(y),
        "channel_counts": channel_counts,
        "sample_lengths": {
            "min": int(min(sample_lengths)) if sample_lengths else None,
            "median": float(np.median(sample_lengths)) if sample_lengths else None,
            "max": int(max(sample_lengths)) if sample_lengths else None,
        },
        "subject_shapes": shapes,
        "first_subject": subject_brief(x_list[0]) if x_list else None,
        "last_subject": subject_brief(x_list[-1]) if x_list else None,
    }
    if include_array_hashes:
        summary["subject_array_sha256"] = [sha256_array(np.asarray(subject)) for subject in x_list]
    return summary


def snapshot_payload(path: Path, *, include_array_hashes: bool = False) -> dict[str, Any]:
    with path.open("rb") as f:
        payload = normalize_payload(pickle.load(f))

    common_channels = [str(channel) for channel in payload.get("common_channels", [])]
    return {
        "payload_path": str(path),
        "schema_version": payload.get("schema_version"),
        "dataset_version": payload.get("dataset_version"),
        "fs": payload.get("fs"),
        "notes": payload.get("notes"),
        "keys": sorted(str(key) for key in payload.keys()),
        "common_channels": {
            "count": len(common_channels),
            "sha256": sha256_text(common_channels),
            "first10": common_channels[:10],
            "last10": common_channels[-10:],
        },
        "train": summarize_split(payload, "train", include_array_hashes=include_array_hashes),
        "test": summarize_split(payload, "test", include_array_hashes=include_array_hashes),
    }


def default_output_path(payload_path: Path) -> Path:
    return PROJECT_ROOT / "reports" / "payload_snapshots" / f"{payload_path.stem}.json"


def main() -> None:
    args = parse_payload_snapshot_args()
    snapshot = snapshot_payload(args.payload, include_array_hashes=args.include_array_hashes)
    output = args.output or default_output_path(args.payload)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(snapshot, indent=2, sort_keys=True), encoding="utf-8")
    print(f"Saved payload snapshot: {output}")
    print(
        "Summary: "
        f"train={snapshot['train']['n_subjects']} subjects, "
        f"test={snapshot['test']['n_subjects']} subjects, "
        f"channels={snapshot['common_channels']['count']}"
    )


if __name__ == "__main__":
    main()
