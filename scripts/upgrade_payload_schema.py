#!/usr/bin/env python
from __future__ import annotations

import pickle

from script_bootstrap import add_project_paths

add_project_paths(__file__)

from eeg_pd_hjorth.payload import normalize_payload
from pipeline_cli_args import parse_upgrade_payload_schema_args


def main() -> None:
    args = parse_upgrade_payload_schema_args()

    with open(args.input, "rb") as f:
        payload = pickle.load(f)

    upgraded = normalize_payload(payload)
    upgraded["schema_version"] = 2
    if args.dataset_version:
        upgraded["dataset_version"] = args.dataset_version
    if args.train_site:
        upgraded["train_site"] = args.train_site
    if args.test_site:
        upgraded["test_site"] = args.test_site

    with open(args.output, "wb") as f:
        pickle.dump(upgraded, f)

    print(f"Saved upgraded payload to {args.output}")
    print("Use X_train/y_train and X_test/y_test in new code.")
    print("Legacy X_jim/y_jim and X_iowa/y_iowa aliases were preserved.")


if __name__ == "__main__":
    main()
