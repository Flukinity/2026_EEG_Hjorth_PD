from __future__ import annotations

import argparse
import copy
import json
import pickle
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import normalize_payload


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Create QC-failed-subject-excluded copies of a raw payload and matching feature DB. "
            "The original files are not modified."
        )
    )
    parser.add_argument("--raw-payload", type=Path, required=True)
    parser.add_argument("--feature-db", type=Path, required=True)
    parser.add_argument("--output-raw-payload", type=Path, required=True)
    parser.add_argument("--output-feature-db", type=Path, required=True)
    parser.add_argument("--report-csv", type=Path, required=True)
    parser.add_argument("--report-json", type=Path, required=True)
    parser.add_argument(
        "--criterion",
        default="zero_retained_all_configs",
        choices=["zero_retained_all_configs"],
        help="Label-blind catastrophic QC-failure rule.",
    )
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def load_pickle(path: Path) -> Any:
    with path.open("rb") as f:
        return pickle.load(f)


def save_pickle(value: Any, path: Path, *, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise FileExistsError(f"Refusing to overwrite existing file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as f:
        pickle.dump(value, f)


def config_keys(feature_db: dict[str, Any]) -> list[str]:
    return sorted(
        key
        for key, value in feature_db.items()
        if key != "common_channels" and isinstance(value, dict) and "jim" in value and "iowa" in value
    )


def failed_indices_for_split(feature_db: dict[str, Any], split_key: str) -> list[int]:
    keys = config_keys(feature_db)
    if not keys:
        return []
    n_subjects = len(feature_db[keys[0]][split_key])
    failed = []
    for idx in range(n_subjects):
        counts = [int(feature_db[key][split_key][idx].shape[0]) for key in keys]
        if all(count == 0 for count in counts):
            failed.append(idx)
    return failed


def subject_ids(payload: dict[str, Any], split: str, n_subjects: int) -> list[str]:
    for key in [f"{split}_subject_ids", f"subject_ids_{split}"]:
        if key in payload:
            return [str(v) for v in payload[key]]
    prefix = "train" if split == "train" else "test"
    return [f"{prefix}_{idx:03d}" for idx in range(n_subjects)]


def filter_sequence(value: Any, drop_indices: set[int]) -> Any:
    if value is None:
        return value
    keep = [idx for idx in range(len(value)) if idx not in drop_indices]
    if isinstance(value, np.ndarray):
        return value[keep]
    if isinstance(value, list):
        return [value[idx] for idx in keep]
    try:
        return [value[idx] for idx in keep]
    except Exception:
        return value


def filter_payload(payload: dict[str, Any], train_drop: set[int], test_drop: set[int]) -> dict[str, Any]:
    out = copy.deepcopy(payload)
    split_specs = [
        ("train", "X_train", "y_train", train_drop),
        ("test", "X_test", "y_test", test_drop),
    ]
    for split, x_key, y_key, drop in split_specs:
        for key in [x_key, y_key, f"{split}_subject_ids", f"subject_ids_{split}"]:
            if key in out:
                out[key] = filter_sequence(out[key], drop)
    # Keep legacy aliases aligned if present.
    if "X_jim" in out:
        out["X_jim"] = out.get("X_train", out["X_jim"])
    if "y_jim" in out:
        out["y_jim"] = out.get("y_train", out["y_jim"])
    if "X_iowa" in out:
        out["X_iowa"] = out.get("X_test", out["X_iowa"])
    if "y_iowa" in out:
        out["y_iowa"] = out.get("y_test", out["y_iowa"])
    return out


def filter_feature_db(feature_db: dict[str, Any], train_drop: set[int], test_drop: set[int]) -> dict[str, Any]:
    out: dict[str, Any] = {"common_channels": copy.deepcopy(feature_db["common_channels"])}
    for key in config_keys(feature_db):
        out[key] = {
            "jim": filter_sequence(feature_db[key]["jim"], train_drop),
            "iowa": filter_sequence(feature_db[key]["iowa"], test_drop),
        }
    return out


def make_report_rows(
    payload: dict[str, Any],
    train_failed: list[int],
    test_failed: list[int],
    *,
    criterion: str,
) -> list[dict[str, Any]]:
    y_train = np.asarray(payload["y_train"])
    y_test = np.asarray(payload["y_test"])
    train_ids = subject_ids(payload, "train", len(y_train))
    test_ids = subject_ids(payload, "test", len(y_test))
    rows = []
    for split, failed, labels, ids in [
        ("train", train_failed, y_train, train_ids),
        ("test", test_failed, y_test, test_ids),
    ]:
        for idx in failed:
            rows.append(
                {
                    "split": split,
                    "subject_index": idx,
                    "subject_id": ids[idx] if idx < len(ids) else f"{split}_{idx:03d}",
                    "label": str(labels[idx]) if idx < len(labels) else "",
                    "criterion": criterion,
                }
            )
    return rows


def main() -> None:
    args = parse_args()
    raw_payload = normalize_payload(load_pickle(args.raw_payload))
    feature_db = load_pickle(args.feature_db)
    train_failed = failed_indices_for_split(feature_db, "jim")
    test_failed = failed_indices_for_split(feature_db, "iowa")
    train_drop = set(train_failed)
    test_drop = set(test_failed)

    filtered_payload = filter_payload(raw_payload, train_drop, test_drop)
    filtered_feature_db = filter_feature_db(feature_db, train_drop, test_drop)

    save_pickle(filtered_payload, args.output_raw_payload, overwrite=args.overwrite)
    save_pickle(filtered_feature_db, args.output_feature_db, overwrite=args.overwrite)

    rows = make_report_rows(raw_payload, train_failed, test_failed, criterion=args.criterion)
    report = pd.DataFrame(rows)
    args.report_csv.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(args.report_csv, index=False)
    meta = {
        "criterion": args.criterion,
        "raw_payload": str(args.raw_payload),
        "feature_db": str(args.feature_db),
        "output_raw_payload": str(args.output_raw_payload),
        "output_feature_db": str(args.output_feature_db),
        "n_train_before": int(len(raw_payload["y_train"])),
        "n_test_before": int(len(raw_payload["y_test"])),
        "n_train_excluded": int(len(train_failed)),
        "n_test_excluded": int(len(test_failed)),
        "train_failed_indices": train_failed,
        "test_failed_indices": test_failed,
        "n_train_after": int(len(filtered_payload["y_train"])),
        "n_test_after": int(len(filtered_payload["y_test"])),
    }
    args.report_json.parent.mkdir(parents=True, exist_ok=True)
    args.report_json.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
