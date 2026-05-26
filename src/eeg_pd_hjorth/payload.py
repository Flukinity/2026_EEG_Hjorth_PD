from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import numpy as np

SplitName = Literal["train", "test"]
LegacySplitName = Literal["jim", "iowa"]


LEGACY_ALIAS = {
    "jim": "train",
    "iowa": "test",
}


@dataclass(frozen=True)
class SplitData:
    x: list[np.ndarray]
    y: list[str] | np.ndarray
    site: str
    source: str


def make_payload(
    *,
    train: SplitData,
    test: SplitData,
    fs: int,
    common_channels: list[str],
    dataset_version: str,
    notes: str = "",
    include_legacy_aliases: bool = True,
) -> dict[str, Any]:
    """Create one standard raw payload.

    New code should use `X_train/y_train` and `X_test/y_test`.  The old
    notebooks can keep using `X_jim/y_jim` and `X_iowa/y_iowa`; those keys are
    aliases only and no longer imply a fixed institution.
    """

    payload: dict[str, Any] = {
        "schema_version": 2,
        "dataset_version": dataset_version,
        "fs": fs,
        "common_channels": common_channels,
        "X_train": train.x,
        "y_train": np.asarray(train.y),
        "train_site": train.site,
        "train_source": train.source,
        "X_test": test.x,
        "y_test": np.asarray(test.y),
        "test_site": test.site,
        "test_source": test.source,
        "notes": notes,
    }
    if include_legacy_aliases:
        payload.update(
            {
                "X_jim": payload["X_train"],
                "y_jim": payload["y_train"],
                "jim_alias_for": "train",
                "X_iowa": payload["X_test"],
                "y_iowa": payload["y_test"],
                "iowa_alias_for": "test",
            }
        )
    return payload


def normalize_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Return a payload with standard train/test keys, preserving old data."""

    if "X_train" in payload and "X_test" in payload:
        return payload

    if "X_jim" not in payload or "X_iowa" not in payload:
        raise KeyError("Payload must contain either X_train/X_test or X_jim/X_iowa")

    normalized = dict(payload)
    normalized.setdefault("schema_version", 1)
    normalized["X_train"] = payload["X_jim"]
    normalized["y_train"] = payload["y_jim"]
    normalized["train_site"] = payload.get("train_site", "jim")
    normalized["train_source"] = payload.get("train_source", "legacy_X_jim")
    normalized["X_test"] = payload["X_iowa"]
    normalized["y_test"] = payload["y_iowa"]
    normalized["test_site"] = payload.get("test_site", "iowa")
    normalized["test_source"] = payload.get("test_source", "legacy_X_iowa")
    normalized["jim_alias_for"] = "train"
    normalized["iowa_alias_for"] = "test"
    return normalized


def get_split(payload: dict[str, Any], split: SplitName | LegacySplitName) -> tuple[list[np.ndarray], np.ndarray]:
    payload = normalize_payload(payload)
    standard = LEGACY_ALIAS.get(split, split)
    return payload[f"X_{standard}"], np.asarray(payload[f"y_{standard}"])


def label_to_binary(y: list[Any] | np.ndarray) -> np.ndarray:
    labels = [str(v).upper() for v in y]
    return np.asarray([1 if label in {"PD", "1", "TRUE"} else 0 for label in labels])
