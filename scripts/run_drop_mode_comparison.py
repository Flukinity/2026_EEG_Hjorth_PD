from __future__ import annotations

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from pipeline_cli_args import parse_drop_mode_comparison_args
from pipeline_drop_comparison import run_drop_mode_comparison
from pipeline_runtime import configure_runtime

configure_runtime()


def main() -> None:
    args = parse_drop_mode_comparison_args()
    run_drop_mode_comparison(args)


if __name__ == "__main__":
    main()
