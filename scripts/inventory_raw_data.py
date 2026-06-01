#!/usr/bin/env python
from __future__ import annotations

import argparse

from script_bootstrap import add_project_paths

add_project_paths(__file__)

from eeg_pd_hjorth.raw_inventory import inventory_dataframe, summarize_inventory


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize raw EEG files in one directory.")
    parser.add_argument("raw_dir", nargs="?", default="data/interim/raw")
    parser.add_argument("--csv", help="Optional CSV path for the detailed inventory table.")
    args = parser.parse_args()

    print(summarize_inventory(args.raw_dir))
    if args.csv:
        inventory_dataframe(args.raw_dir).to_csv(args.csv, index=False)
        print(f"\nSaved detailed inventory to {args.csv}")


if __name__ == "__main__":
    main()
