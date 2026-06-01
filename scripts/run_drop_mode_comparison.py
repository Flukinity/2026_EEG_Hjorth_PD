from __future__ import annotations

import os
import warnings

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from pipeline_cli_args import parse_drop_mode_comparison_args
from pipeline_drop_comparison import run_drop_mode_comparison

warnings.filterwarnings("ignore")
warnings.filterwarnings("ignore", message=".*sklearn.utils.parallel.delayed.*")
warnings.filterwarnings("ignore", message="X does not have valid feature names.*")


def main() -> None:
    args = parse_drop_mode_comparison_args()
    run_drop_mode_comparison(args)


if __name__ == "__main__":
    main()
