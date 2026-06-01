#!/usr/bin/env python
from __future__ import annotations

import argparse
import pickle

from script_bootstrap import add_project_paths

add_project_paths(__file__)

from eeg_pd_hjorth.data_audit import format_audit_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit an EEG raw_standardized_data.pkl payload.")
    parser.add_argument("payload", help="Path to raw_standardized_data.pkl")
    args = parser.parse_args()

    with open(args.payload, "rb") as f:
        payload = pickle.load(f)
    print(format_audit_report(payload))


if __name__ == "__main__":
    main()
