from __future__ import annotations

import pickle

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from eeg_pd_hjorth.payload import SplitData, make_payload
from pipeline_cli_args import parse_make_swapped_expanded_payload_args


def main() -> None:
    args = parse_make_swapped_expanded_payload_args()

    with args.input.open("rb") as f:
        source = pickle.load(f)

    payload = make_payload(
        train=SplitData(
            x=source["X_iowa"],
            y=source["y_iowa"],
            site="Iowa expanded",
            source=str(args.input) + "::X_iowa",
        ),
        test=SplitData(
            x=source["X_jim"],
            y=source["y_jim"],
            site="Jim/UNM expanded",
            source=str(args.input) + "::X_jim",
        ),
        fs=int(source.get("fs", 500)),
        common_channels=list(source["common_channels"]),
        dataset_version="expanded_iowa_train_jim_test",
        notes=(
            "Built from the latest expanded standardized payload. "
            "Iowa subjects are used for training and Jim/UNM subjects are used as the held-out test set."
        ),
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as f:
        pickle.dump(payload, f)

    print(f"Saved: {args.output}")
    print(f"Train Iowa: {len(payload['X_train'])} subjects")
    print(f"Test Jim:   {len(payload['X_test'])} subjects")


if __name__ == "__main__":
    main()
