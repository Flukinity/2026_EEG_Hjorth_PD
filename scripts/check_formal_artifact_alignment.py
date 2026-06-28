from __future__ import annotations

import argparse
import gc
import json
import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import normalize_payload


@dataclass(frozen=True)
class ArtifactCase:
    name: str
    raw_payload: Path
    feature_db: Path
    selected_config: str
    expected_train_subjects: int | None = None
    expected_test_subjects: int | None = None


FORMAL_CASES = {
    "expanded_global_qc": ArtifactCase(
        name="expanded_global_qc",
        raw_payload=Path("data/processed/expanded_iowa_train_jim_test_raw_trainfit_global_0p3_30_uv_aligned_qcfail_excluded.pkl"),
        feature_db=Path("data/processed/unified_features_cut_bands_expanded_trainfit_global_0p3_30_0_30hz_rescueqc_sos_qcfail_excluded.pkl"),
        selected_config="w20_s5",
        expected_train_subjects=97,
        expected_test_subjects=56,
    ),
    "expanded_channel_qc": ArtifactCase(
        name="expanded_channel_qc",
        raw_payload=Path("data/processed/expanded_iowa_train_jim_test_raw_trainfit_channel_0p3_30_uv_aligned_qcfail_excluded.pkl"),
        feature_db=Path("data/processed/unified_features_cut_bands_expanded_trainfit_channel_0p3_30_0_30hz_rescueqc_sos_qcfail_excluded.pkl"),
        selected_config="w20_s5",
        expected_train_subjects=97,
        expected_test_subjects=56,
    ),
    "paper_global_qc": ArtifactCase(
        name="paper_global_qc",
        raw_payload=Path("data/processed/paper_raw_trainfit_global_0p3_30.pkl"),
        feature_db=Path("data/processed/unified_features_cut_bands_paper_trainfit_global_0p3_30_0_30hz_mildqc_sos.pkl"),
        selected_config="w20_s5",
        expected_train_subjects=54,
        expected_test_subjects=28,
    ),
    "paper_channel_qc": ArtifactCase(
        name="paper_channel_qc",
        raw_payload=Path("data/processed/paper_raw_trainfit_channel_0p3_30.pkl"),
        feature_db=Path("data/processed/unified_features_cut_bands_paper_trainfit_channel_0p3_30_0_30hz_mildqc_sos.pkl"),
        selected_config="w20_s5",
        expected_train_subjects=54,
        expected_test_subjects=28,
    ),
}


def load_pickle(path: Path) -> Any:
    with path.open("rb") as f:
        return pickle.load(f)


def resolve(path: Path) -> Path:
    return path if path.is_absolute() else PROJECT_ROOT / path


def count_zero_window_subjects(subject_arrays: list[Any]) -> int:
    return sum(1 for arr in subject_arrays if len(arr) == 0)


def check_case(case: ArtifactCase) -> dict[str, Any]:
    raw_path = resolve(case.raw_payload)
    feature_path = resolve(case.feature_db)
    result: dict[str, Any] = {
        "case": case.name,
        "raw_payload": str(case.raw_payload),
        "feature_db": str(case.feature_db),
        "selected_config": case.selected_config,
        "status": "passed",
        "errors": [],
    }

    for label, path in [("raw_payload", raw_path), ("feature_db", feature_path)]:
        if not path.exists():
            result["errors"].append(f"Missing {label}: {path}")

    if result["errors"]:
        result["status"] = "failed"
        return result

    payload = normalize_payload(load_pickle(raw_path))
    feature_db = load_pickle(feature_path)

    train_n = len(payload["X_train"])
    test_n = len(payload["X_test"])
    y_train_n = len(payload["y_train"])
    y_test_n = len(payload["y_test"])
    result.update(
        {
            "raw_train_subjects": train_n,
            "raw_test_subjects": test_n,
            "raw_y_train": y_train_n,
            "raw_y_test": y_test_n,
            "raw_channels": len(payload.get("common_channels", [])),
            "feature_channels": len(feature_db.get("common_channels", [])),
        }
    )

    if train_n != y_train_n:
        result["errors"].append(f"X_train/y_train length mismatch: {train_n} != {y_train_n}")
    if test_n != y_test_n:
        result["errors"].append(f"X_test/y_test length mismatch: {test_n} != {y_test_n}")
    if case.expected_train_subjects is not None and train_n != case.expected_train_subjects:
        result["errors"].append(f"Unexpected train subject count: {train_n} != {case.expected_train_subjects}")
    if case.expected_test_subjects is not None and test_n != case.expected_test_subjects:
        result["errors"].append(f"Unexpected test subject count: {test_n} != {case.expected_test_subjects}")
    if payload.get("common_channels") and feature_db.get("common_channels"):
        if len(payload["common_channels"]) != len(feature_db["common_channels"]):
            result["errors"].append(
                "Raw/feature channel count mismatch: "
                f"{len(payload['common_channels'])} != {len(feature_db['common_channels'])}"
            )

    if case.selected_config not in feature_db:
        result["errors"].append(f"Selected config missing from feature DB: {case.selected_config}")
    else:
        cfg = feature_db[case.selected_config]
        feature_train_n = len(cfg["jim"])
        feature_test_n = len(cfg["iowa"])
        zero_train = count_zero_window_subjects(cfg["jim"])
        zero_test = count_zero_window_subjects(cfg["iowa"])
        result.update(
            {
                "feature_train_subjects": feature_train_n,
                "feature_test_subjects": feature_test_n,
                "zero_window_train_subjects": zero_train,
                "zero_window_test_subjects": zero_test,
                "min_train_windows": min((len(arr) for arr in cfg["jim"]), default=0),
                "min_test_windows": min((len(arr) for arr in cfg["iowa"]), default=0),
            }
        )
        if feature_train_n != train_n:
            result["errors"].append(f"Feature/raw train subject mismatch: {feature_train_n} != {train_n}")
        if feature_test_n != test_n:
            result["errors"].append(f"Feature/raw test subject mismatch: {feature_test_n} != {test_n}")
        if zero_train:
            result["errors"].append(f"Selected train config has zero-window subjects: {zero_train}")

    if result["errors"]:
        result["status"] = "failed"

    del payload
    del feature_db
    gc.collect()
    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Smoke-check formal raw payload and feature DB alignment before any "
            "formal train-CV batch. This does not fit models."
        )
    )
    parser.add_argument(
        "--cases",
        default=",".join(FORMAL_CASES),
        help=f"Comma-separated cases. Available: {','.join(FORMAL_CASES)}",
    )
    parser.add_argument("--output", type=Path, default=Path("reports/preprocessing_audit/formal_artifact_alignment_check.json"))
    args = parser.parse_args()

    requested = [item.strip() for item in args.cases.split(",") if item.strip()]
    unknown = [item for item in requested if item not in FORMAL_CASES]
    if unknown:
        raise ValueError(f"Unknown cases: {unknown}")

    results = [check_case(FORMAL_CASES[name]) for name in requested]
    output = resolve(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(results, indent=2), encoding="utf-8")

    failed = [item for item in results if item["status"] != "passed"]
    for item in results:
        print(
            f"{item['case']}: {item['status']} | "
            f"train={item.get('raw_train_subjects', 'NA')} test={item.get('raw_test_subjects', 'NA')} | "
            f"zero_train={item.get('zero_window_train_subjects', 'NA')} | "
            f"zero_test={item.get('zero_window_test_subjects', 'NA')}"
        )
        for error in item["errors"]:
            print(f"  - {error}")
    print(f"Saved: {output}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
