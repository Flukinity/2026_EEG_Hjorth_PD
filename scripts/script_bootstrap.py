from __future__ import annotations

import sys
from pathlib import Path


def add_project_paths(file: str) -> Path:
    """Add project `src` and `scripts` directories for direct script execution."""
    project_root = Path(file).resolve().parents[1]
    for path in [project_root / "src", project_root / "scripts"]:
        path_str = str(path)
        if path_str not in sys.path:
            sys.path.insert(0, path_str)
    return project_root

