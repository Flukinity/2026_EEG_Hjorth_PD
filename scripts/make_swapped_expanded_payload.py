from __future__ import annotations

import argparse
import pickle
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from eeg_pd_hjorth.payload import SplitData, make_payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Create expanded payload with Iowa as train and Jim as held-out test.")
    parser.add_argument("--input", type=Path, default=Path("data/processed/raw_standardized_data_v2.pkl"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/expanded_iowa_train_jim_test_raw.pkl"))
    args = parser.parse_args()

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
