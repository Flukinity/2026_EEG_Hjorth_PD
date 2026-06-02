from __future__ import annotations

import importlib
import os
from pathlib import Path

from script_bootstrap import add_project_paths

ROOT = add_project_paths(__file__)
os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")


REQUIRED_PATHS = [
    "AGENTS.md",
    "README.md",
    "docs/project_status.md",
    "docs/decision_log.md",
    "docs/script_map.md",
    "reports/current_project_map.md",
    "reports/refactor_baseline.md",
    "reports/refactor_backlog.md",
    "reports/refactor_summary.md",
    "reports/leakage_checklist.md",
    "reports/behavior_preserving_refactor_plan.md",
    "reports/behavior_preserving_refactor_progress.md",
    "reports/payload_rebuild_refactor_plan.md",
    "reports/report_figures/figure_captions.md",
    "scripts/script_bootstrap.py",
    "scripts/compare_refactor_outputs.py",
    "scripts/check_cli_help.py",
    "scripts/rescore_candidate_scores.py",
    "scripts/build_gate_policy_shortlist.py",
    "scripts/summarize_tuning_inventory.py",
    "scripts/snapshot_raw_payload.py",
    "scripts/run_grid_helpers.py",
    "scripts/run_drop_mode_comparison.py",
    "scripts/pipeline_cli_args.py",
    "scripts/pipeline_drop_comparison.py",
    "scripts/pipeline_drop_runner.py",
    "scripts/payload_expanded_selection.py",
    "scripts/payload_rebuild_helpers.py",
    "scripts/payload_paper_mat.py",
    "scripts/payload_signal_processing.py",
    "scripts/pipeline_manual_band_rerun.py",
    "scripts/pipeline_saved_ensemble_eval.py",
    "scripts/pipeline_report_plotting.py",
    "scripts/pipeline_report_captions.py",
    "scripts/pipeline_runtime.py",
    "scripts/pipeline_params.py",
    "scripts/pipeline_training.py",
    "scripts/pipeline_candidate_eval.py",
    "scripts/pipeline_ensemble.py",
    "scripts/pipeline_final_eval.py",
    "scripts/make_report_figures.py",
    "src/eeg_pd_hjorth/payload.py",
    "src/eeg_pd_hjorth/features.py",
    "src/eeg_pd_hjorth/feature_layout.py",
]

REQUIRED_FIGURES = [
    "figure1_gb3_window_step_heatmap.png",
    "figure2_gb3_band_importance.png",
    "figure3_all6_window_step_heatmap.png",
    "figure4_all6_band_importance.png",
    "figure5_gb3_performance_table.png",
    "figure6_expanded_gb3_window_step_heatmap.png",
    "figure7_expanded_gb3_band_importance.png",
    "figure8_expanded_all6_window_step_heatmap.png",
    "figure9_expanded_all6_band_importance.png",
    "figure10_expanded_performance_table.png",
]

REQUIRED_MODULES = [
    "eeg_pd_hjorth.payload",
    "eeg_pd_hjorth.features",
    "eeg_pd_hjorth.feature_layout",
    "eeg_pd_hjorth.evaluation",
]

REQUIRED_SCRIPT_MODULES = [
    "pipeline_candidate_eval",
    "pipeline_cli_args",
    "pipeline_drop_comparison",
    "pipeline_drop_runner",
    "pipeline_ensemble",
    "pipeline_features",
    "pipeline_final_eval",
    "pipeline_importance",
    "pipeline_io",
    "pipeline_manual_band_rerun",
    "pipeline_model_helpers",
    "pipeline_model_registry",
    "pipeline_params",
    "pipeline_report_captions",
    "pipeline_report_plotting",
    "pipeline_runtime",
    "pipeline_saved_ensemble_eval",
    "pipeline_selection",
    "pipeline_tagging",
    "pipeline_training",
    "pipeline_window_search",
    "build_gate_policy_shortlist",
    "summarize_tuning_inventory",
]

CONFIG_TEMPLATES = [
    "configs/baseline.yaml",
    "configs/dataset_original.yaml",
    "configs/dataset_expanded.yaml",
    "configs/model_grid.yaml",
]


def missing_paths(paths: list[str], *, label: str) -> list[str]:
    problems = []
    for rel in paths:
        path = ROOT / rel
        if not path.exists():
            problems.append(f"missing {label}: {rel}")
    return problems


def check_paths() -> list[str]:
    problems = []
    problems.extend(missing_paths(REQUIRED_PATHS, label="required path"))
    figure_dir = ROOT / "reports" / "report_figures"
    for name in REQUIRED_FIGURES:
        path = figure_dir / name
        if not path.exists():
            problems.append(f"missing report figure: {path.relative_to(ROOT)}")
    problems.extend(missing_paths(CONFIG_TEMPLATES, label="config template"))
    return problems


def check_imports() -> list[str]:
    problems = []
    for module in [*REQUIRED_MODULES, *REQUIRED_SCRIPT_MODULES]:
        try:
            importlib.import_module(module)
        except Exception as exc:  # pragma: no cover - diagnostic script
            problems.append(f"failed import {module}: {exc}")
    return problems


def main() -> int:
    problems = []
    problems.extend(check_paths())
    problems.extend(check_imports())

    if problems:
        print("Pipeline sanity check: FAIL")
        for problem in problems:
            print(f"- {problem}")
        return 1

    print("Pipeline sanity check: OK")
    print("No data, result, preprocessing, feature, split, model, or metric files were modified by this script.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
