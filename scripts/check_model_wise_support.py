from __future__ import annotations

import numpy as np

from script_bootstrap import add_project_paths

add_project_paths(__file__)

from pipeline_model_registry import MODEL_WISE_TYPES, model_templates_for_importance, set_enabled_models
from pipeline_params import sample_params
from pipeline_training import fit_boosting_model


def main() -> int:
    rng = np.random.default_rng(42)
    x = rng.normal(size=(48, 12))
    y = np.array([0, 1] * 24)
    problems: list[str] = []

    for model_name in MODEL_WISE_TYPES:
        model_set = model_name.lower()
        if model_name == "LogReg":
            model_set = "logreg"
        elif model_name == "ExtraTrees":
            model_set = "extratrees"

        try:
            set_enabled_models(model_set)
            params = sample_params(1, base_seed=42)[model_name][0]
            model = fit_boosting_model(model_name, params, x, y, rounds=20, early=5)
            preds = np.asarray(model.predict(x[:4]))
            if preds.shape[0] != 4:
                problems.append(f"{model_name}: unexpected prediction shape {preds.shape}")
            if model_name in {"RF", "ExtraTrees"} and "n_estimators" in params:
                if getattr(model, "n_estimators", None) != params["n_estimators"]:
                    problems.append(
                        f"{model_name}: n_estimators not applied "
                        f"({getattr(model, 'n_estimators', None)} != {params['n_estimators']})"
                    )
        except Exception as exc:  # pragma: no cover - diagnostic script
            problems.append(f"{model_name}: fit/predict failed: {type(exc).__name__}: {exc}")

    for model_set in ("gnb", "knn"):
        try:
            set_enabled_models(model_set)
            model_templates_for_importance()
            problems.append(f"{model_set}: native-importance path should be blocked")
        except ValueError as exc:
            if "Native feature-importance selection is not supported" not in str(exc):
                problems.append(f"{model_set}: unexpected native-importance error: {exc}")

    if problems:
        print("Model-wise support check: FAIL")
        for problem in problems:
            print(f"- {problem}")
        return 1

    print(f"Model-wise support check: OK ({len(MODEL_WISE_TYPES)} models)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
