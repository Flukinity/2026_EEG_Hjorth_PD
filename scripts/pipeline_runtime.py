from __future__ import annotations

import os
import warnings


def configure_runtime(*, matplotlib_backend: bool = False, suppress_common_warnings: bool = True) -> None:
    os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/matplotlib")
    os.environ.setdefault("PYTHONWARNINGS", "ignore")
    if matplotlib_backend:
        os.environ.setdefault("MPLBACKEND", "Agg")

    if not suppress_common_warnings:
        return

    warnings.filterwarnings("ignore", message="X does not have valid feature names.*")
    warnings.filterwarnings("ignore", message=".*sklearn.utils.parallel.delayed.*")
    warnings.filterwarnings("ignore", message="Could not find the number of physical cores.*")
