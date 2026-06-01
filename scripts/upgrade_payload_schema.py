#!/usr/bin/env python
from __future__ import annotations

import argparse
import pickle

from script_bootstrap import add_project_paths

add_project_paths(__file__)

from eeg_pd_hjorth.payload import normalize_payload


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Add X_train/X_test keys to an old raw_standardized_data.pkl payload."
    )
    parser.add_argument("input", help="Existing raw_standardized_data.pkl")
    parser.add_argument("output", help="Output path for the upgraded payload")
    parser.add_argument("--dataset-version", default=None)
    parser.add_argument("--train-site", default=None)
    parser.add_argument("--test-site", default=None)
    args = parser.parse_args()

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
