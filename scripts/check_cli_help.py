from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from script_bootstrap import add_project_paths

ROOT = add_project_paths(__file__)

CLI_SCRIPTS = [
    "scripts/run_drop_mode_comparison.py",
    "scripts/run_model_wise_no_drop_grid.py",
    "scripts/run_model_wise_feature_grid.py",
    "scripts/write_all_feature_settings.py",
    "scripts/rerun_manual_band_k_from_auto.py",
    "scripts/evaluate_saved_ensemble_variants.py",
    "scripts/feature_subset_sweep.py",
    "scripts/run_adversarial_channel_ranking.py",
    "scripts/run_all6_candidate_tuning.py",
    "scripts/run_candidate_stability.py",
    "scripts/build_unified_features_from_payload.py",
    "scripts/compare_refactor_outputs.py",
    "scripts/rescore_candidate_scores.py",
    "scripts/build_gate_policy_shortlist.py",
    "scripts/summarize_tuning_inventory.py",
    "scripts/rebuild_paper_payload.py",
    "scripts/rebuild_expanded_iowa_train_payload.py",
    "scripts/make_swapped_expanded_payload.py",
    "scripts/upgrade_payload_schema.py",
    "scripts/audit_raw_payload.py",
    "scripts/snapshot_raw_payload.py",
    "scripts/inventory_raw_data.py",
]


def main() -> int:
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")
    problems = []

    for rel in CLI_SCRIPTS:
        path = ROOT / rel
        if not path.exists():
            problems.append(f"missing CLI script: {rel}")
            continue

        result = subprocess.run(
            [sys.executable, str(path), "--help"],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            detail = (result.stderr or result.stdout).strip().splitlines()
            problems.append(f"{rel} --help failed with {result.returncode}: {detail[:3]}")
        elif "usage:" not in result.stdout.lower():
            problems.append(f"{rel} --help did not print usage text")

    if problems:
        print("CLI help check: FAIL")
        for problem in problems:
            print(f"- {problem}")
        return 1

    print(f"CLI help check: OK ({len(CLI_SCRIPTS)} scripts)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
