from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

FORBIDDEN_FIT_SPLITS = {"validation", "val", "test", "heldout", "holdout"}


def split_name(metadata: Mapping[str, Any] | None) -> str:
    if metadata is None:
        return ""
    return str(metadata.get("split", "")).lower()


def assert_fit_allowed(metadata: Mapping[str, Any] | None, *, component: str) -> None:
    split = split_name(metadata)
    if split in FORBIDDEN_FIT_SPLITS:
        raise ValueError(f"{component}.fit() cannot be called on split={split!r}")


def assert_no_forbidden_fit_splits(rows: Iterable[Mapping[str, Any]], *, component: str) -> None:
    for row in rows:
        split = split_name(row)
        if split in FORBIDDEN_FIT_SPLITS:
            raise ValueError(f"{component}.fit() received metadata row with split={split!r}")


def require_fitted(value: bool, *, component: str) -> None:
    if not value:
        raise RuntimeError(f"{component} must be fitted before transform()")
