#!/usr/bin/env python
from __future__ import annotations

import pickle

from script_bootstrap import add_project_paths

add_project_paths(__file__)

from eeg_pd_hjorth.data_audit import format_audit_report
from pipeline_cli_args import parse_audit_raw_payload_args


def main() -> None:
    args = parse_audit_raw_payload_args()

    with open(args.payload, "rb") as f:
        payload = pickle.load(f)
    print(format_audit_report(payload))


if __name__ == "__main__":
    main()
