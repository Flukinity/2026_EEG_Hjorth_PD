#!/usr/bin/env python
from __future__ import annotations

from script_bootstrap import add_project_paths

add_project_paths(__file__)

from eeg_pd_hjorth.raw_inventory import inventory_dataframe, summarize_inventory
from pipeline_cli_args import parse_inventory_raw_data_args


def main() -> None:
    args = parse_inventory_raw_data_args()

    print(summarize_inventory(args.raw_dir))
    if args.csv:
        inventory_dataframe(args.raw_dir).to_csv(args.csv, index=False)
        print(f"\nSaved detailed inventory to {args.csv}")


if __name__ == "__main__":
    main()
