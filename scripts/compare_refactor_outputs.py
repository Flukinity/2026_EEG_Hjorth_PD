from __future__ import annotations

import argparse
import json
import pickle
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def normalize_scalar(value: Any) -> Any:
    if isinstance(value, np.generic):
        return value.item()
    return value


def compare_json(left: Path, right: Path) -> list[str]:
    left_obj = load_json(left)
    right_obj = load_json(right)
    if left_obj == right_obj:
        return []
    return [f"JSON differs: {left} vs {right}"]


def compare_csv(left: Path, right: Path, *, rtol: float, atol: float) -> list[str]:
    left_df = pd.read_csv(left)
    right_df = pd.read_csv(right)
    problems: list[str] = []

    if list(left_df.columns) != list(right_df.columns):
        problems.append(f"CSV columns differ: {left} vs {right}")
        problems.append(f"left columns: {list(left_df.columns)}")
        problems.append(f"right columns: {list(right_df.columns)}")
        return problems

    if left_df.shape != right_df.shape:
        problems.append(f"CSV shape differs: {left_df.shape} vs {right_df.shape}")
        return problems

    for column in left_df.columns:
        left_col = left_df[column]
        right_col = right_df[column]
        if pd.api.types.is_numeric_dtype(left_col) and pd.api.types.is_numeric_dtype(right_col):
            left_values = left_col.to_numpy(dtype=float)
            right_values = right_col.to_numpy(dtype=float)
            equal = np.isclose(left_values, right_values, rtol=rtol, atol=atol, equal_nan=True)
            if not bool(np.all(equal)):
                first = int(np.where(~equal)[0][0])
                problems.append(
                    f"CSV numeric value differs in {column!r} at row {first}: "
                    f"{left_values[first]!r} vs {right_values[first]!r}"
                )
        else:
            equal = left_col.fillna("<NA>").astype(str).to_numpy() == right_col.fillna("<NA>").astype(str).to_numpy()
            if not bool(np.all(equal)):
                first = int(np.where(~equal)[0][0])
                problems.append(
                    f"CSV text value differs in {column!r} at row {first}: "
                    f"{left_col.iloc[first]!r} vs {right_col.iloc[first]!r}"
                )
    return problems


def compare_pickle(left: Path, right: Path) -> list[str]:
    with left.open("rb") as f:
        left_obj = pickle.load(f)
    with right.open("rb") as f:
        right_obj = pickle.load(f)

    if isinstance(left_obj, (list, tuple)) and isinstance(right_obj, (list, tuple)):
        if len(left_obj) != len(right_obj):
            return [f"pickle sequence length differs: {len(left_obj)} vs {len(right_obj)}"]
        problems = []
        for i, (a, b) in enumerate(zip(left_obj, right_obj)):
            if isinstance(a, np.ndarray) and isinstance(b, np.ndarray):
                if a.shape != b.shape or not np.array_equal(a, b):
                    problems.append(f"pickle ndarray differs at index {i}")
            elif normalize_scalar(a) != normalize_scalar(b):
                problems.append(f"pickle value differs at index {i}: {a!r} vs {b!r}")
        return problems

    if isinstance(left_obj, np.ndarray) and isinstance(right_obj, np.ndarray):
        if left_obj.shape != right_obj.shape:
            return [f"pickle ndarray shape differs: {left_obj.shape} vs {right_obj.shape}"]
        if not np.array_equal(left_obj, right_obj):
            return ["pickle ndarray values differ"]
        return []

    if left_obj == right_obj:
        return []
    return [f"pickle object differs: {left} vs {right}"]


def compare_file(left: Path, right: Path, *, rtol: float, atol: float) -> list[str]:
    if not left.exists():
        return [f"missing left file: {left}"]
    if not right.exists():
        return [f"missing right file: {right}"]
    if left.suffix != right.suffix:
        return [f"file suffix differs: {left.suffix} vs {right.suffix}"]

    if left.suffix == ".csv":
        return compare_csv(left, right, rtol=rtol, atol=atol)
    if left.suffix == ".json":
        return compare_json(left, right)
    if left.suffix == ".pkl":
        return compare_pickle(left, right)

    if left.read_bytes() == right.read_bytes():
        return []
    return [f"file bytes differ: {left} vs {right}"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compare saved outputs before/after behavior-preserving refactors."
    )
    parser.add_argument("left", type=Path, help="Baseline file or directory.")
    parser.add_argument("right", type=Path, help="Refactored file or directory.")
    parser.add_argument("--rtol", type=float, default=1e-12)
    parser.add_argument("--atol", type=float, default=1e-12)
    parser.add_argument(
        "--patterns",
        default="*.csv,*.json,*.pkl",
        help="Comma-separated glob patterns when comparing directories.",
    )
    return parser.parse_args()


def compare_directories(left: Path, right: Path, *, patterns: list[str], rtol: float, atol: float) -> list[str]:
    problems: list[str] = []
    left_files: dict[Path, Path] = {}
    for pattern in patterns:
        for path in left.glob(pattern):
            if path.is_file():
                left_files[path.relative_to(left)] = path

    for rel, left_path in sorted(left_files.items()):
        right_path = right / rel
        problems.extend(compare_file(left_path, right_path, rtol=rtol, atol=atol))
    return problems


def main() -> int:
    args = parse_args()
    patterns = [part.strip() for part in args.patterns.split(",") if part.strip()]

    if args.left.is_dir() and args.right.is_dir():
        problems = compare_directories(args.left, args.right, patterns=patterns, rtol=args.rtol, atol=args.atol)
    else:
        problems = compare_file(args.left, args.right, rtol=args.rtol, atol=args.atol)

    if problems:
        print("Refactor output comparison: FAIL")
        for problem in problems:
            print(f"- {problem}")
        return 1

    print("Refactor output comparison: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

