from __future__ import annotations

from pathlib import Path

import pandas as pd


def parse_ints(value: str) -> list[int]:
    """Parse a comma-separated integer list used by grid runner scripts."""
    return [int(part.strip()) for part in value.split(",") if part.strip()]


def print_run_banner(title: str) -> None:
    print("\n" + "=" * 80, flush=True)
    print(title, flush=True)
    print("=" * 80, flush=True)


def read_summary_with_grid_metadata(path: Path, *, n_candidates: int, seed: int) -> pd.DataFrame:
    summary = pd.read_csv(path)
    summary["n_candidates"] = n_candidates
    summary["base_seed"] = seed
    return summary


def concat_and_sort(rows: list[pd.DataFrame], sort_columns: list[str]) -> pd.DataFrame:
    out = pd.concat(rows, ignore_index=True)
    return out.sort_values(sort_columns, ascending=False)

