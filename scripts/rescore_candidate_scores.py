from __future__ import annotations

from pathlib import Path

import pandas as pd

from script_bootstrap import add_project_paths

PROJECT_ROOT = add_project_paths(__file__)

from pipeline_candidate_eval import candidate_selection_score
from pipeline_cli_args import parse_rescore_candidates_args


def default_output_path(path: Path, rule: str) -> Path:
    return path.with_name(f"{path.stem}_rescored_{rule}{path.suffix}")


def main() -> None:
    args = parse_rescore_candidates_args()
    df = pd.read_csv(args.input)
    rows = []

    for _, row in df.iterrows():
        train_acc = float(row["Train_Acc"])
        val_acc = float(row["Val_Acc"])
        gap = float(row["Gap"])
        val_std = float(row["Val_Std"]) if "Val_Std" in df.columns and pd.notna(row.get("Val_Std")) else 0.0
        score, passed = candidate_selection_score(
            train_acc=train_acc,
            val_acc=val_acc,
            val_std=val_std,
            gap=gap,
            overfit_penalty_weight=args.overfit_penalty_weight,
            selection_rule=args.candidate_selection_rule,
            min_val_acc=args.candidate_min_val_acc,
            max_gap=args.candidate_max_gap,
            min_train_acc=args.candidate_min_train_acc,
            gap_scale=args.candidate_gap_scale,
            val_std_scale=args.candidate_val_std_scale,
        )
        out = row.to_dict()
        out["Rescore_Rule"] = args.candidate_selection_rule
        out["Rescored_Selection_Score"] = score
        out["Rescore_Passed_Gates"] = bool(passed)
        rows.append(out)

    out_df = pd.DataFrame(rows).sort_values(
        ["Rescored_Selection_Score", "Val_Acc", "Gap"],
        ascending=[False, False, True],
    )
    output = args.output or default_output_path(args.input, args.candidate_selection_rule)
    output.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(output, index=False)
    print(f"Saved rescored candidates: {output}")
    print(out_df.head(10)[["Model_Type", "Rank", "Rescored_Selection_Score", "Val_Acc", "Train_Acc", "Gap"]].to_string(index=False))


if __name__ == "__main__":
    main()
