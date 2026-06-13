import numpy as np
import pandas as pd
import pytest

from eeg_pd_hjorth.preprocessing import ArtifactQC, ArtifactQCConfig, RobustScalerConfig, TrainFittedRobustScaler


def test_artifact_qc_refuses_fit_on_test_split():
    windows = np.zeros((2, 2, 100), dtype=np.float32)
    metadata = pd.DataFrame({"split": ["test", "test"], "subject_id": ["a", "b"]})

    with pytest.raises(ValueError, match="ArtifactQC.fit"):
        ArtifactQC().fit(windows, metadata)


def test_train_fitted_scaler_refuses_fit_on_test_split():
    windows = np.zeros((2, 2, 100), dtype=np.float32)
    metadata = pd.DataFrame({"split": ["heldout", "heldout"], "subject_id": ["a", "b"]})

    with pytest.raises(ValueError, match="TrainFittedRobustScaler.fit"):
        TrainFittedRobustScaler().fit(windows, metadata)


def test_scaler_parameters_do_not_change_when_test_distribution_changes():
    rng = np.random.default_rng(42)
    train = rng.normal(size=(4, 2, 100)).astype(np.float32)
    meta = pd.DataFrame({"split": ["train"] * len(train), "subject_id": [f"s{i}" for i in range(len(train))]})
    scaler = TrainFittedRobustScaler(RobustScalerConfig(scope="global")).fit(train, meta)
    original_params = dict(scaler.params_)

    test_a = rng.normal(loc=0, scale=1, size=(2, 2, 100)).astype(np.float32)
    test_b = rng.normal(loc=10_000, scale=1, size=(2, 2, 100)).astype(np.float32)
    _ = scaler.transform(test_a)
    _ = scaler.transform(test_b)

    assert scaler.params_ == original_params


def test_subject_windows_do_not_cross_split_in_grouped_metadata():
    metadata = pd.DataFrame(
        {
            "subject_id": ["s1", "s1", "s2", "s2"],
            "split": ["train", "train", "validation", "validation"],
        }
    )
    split_counts = metadata.groupby("subject_id")["split"].nunique()

    assert int(split_counts.max()) == 1
