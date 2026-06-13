from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from script_bootstrap import add_project_paths

add_project_paths(__file__)

from pipeline_io import load_pickle


def config_sort_key(config: str) -> tuple[float, float, str]:
    try:
        window_text, step_text = config.split("_")
        return float(window_text[1:]), float(step_text[1:]), config
    except Exception:
        return (float("inf"), float("inf"), config)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Write a model-wise feature-settings CSV that uses all channels and all bands "
            "for every window/step config in a feature DB."
        )
    )
    parser.add_argument("--base-features", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--prefix", default="", help="Optional setting_id prefix.")
    args = parser.parse_args()

    feature_db = load_pickle(args.base_features)
    configs = sorted([key for key in feature_db if key != "common_channels"], key=config_sort_key)
    if not configs:
        raise ValueError(f"No window/step configs found in {args.base_features}")

    rows = []
    for config in configs:
        setting_id = f"{args.prefix}{config}_all_all" if args.prefix else f"{config}_all_all"
        rows.append(
            {
                "setting_id": setting_id,
                "config": config,
                "channels": "all",
                "bands": "all",
                "note": "Primary full-feature candidate for models without native feature importance.",
            }
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(args.output, index=False)
    print(f"Wrote {len(rows)} all-feature settings to {args.output}")


if __name__ == "__main__":
    main()
