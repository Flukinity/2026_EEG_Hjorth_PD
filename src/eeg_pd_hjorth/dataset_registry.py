from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DatasetVersion:
    name: str
    description: str
    train_source: str
    test_source: str
    train_site: str
    test_site: str
    expected_train_counts: tuple[int, int] | None = None
    expected_test_counts: tuple[int, int] | None = None


DATASET_VERSIONS = {
    "paper": DatasetVersion(
        name="paper",
        description="Lee et al.-style split using bundled paper data: UNM/Jim train, Iowa test.",
        train_source="eeg_pd_newdata/data/processed/raw_standardized_data.pkl",
        test_source="eeg_pd_newdata/data/processed/raw_standardized_data.pkl",
        train_site="UNM/Jim",
        test_site="Iowa",
        expected_train_counts=(27, 27),
        expected_test_counts=(14, 14),
    ),
    "expanded": DatasetVersion(
        name="expanded",
        description="Expanded local data split. Train/test sites are configurable and may differ from the paper.",
        train_source="data/processed/raw_standardized_data.pkl",
        test_source="data/processed/raw_standardized_data.pkl",
        train_site="expanded-train",
        test_site="expanded-test",
        expected_train_counts=None,
        expected_test_counts=None,
    ),
}


def dataset_version(name: str) -> DatasetVersion:
    try:
        return DATASET_VERSIONS[name]
    except KeyError as exc:
        known = ", ".join(sorted(DATASET_VERSIONS))
        raise KeyError(f"Unknown dataset version {name!r}. Known versions: {known}") from exc


def resolve_dataset_path(project_root: str | Path, name: str, *, split: str = "train") -> Path:
    version = dataset_version(name)
    rel = version.train_source if split == "train" else version.test_source
    return Path(project_root) / rel
