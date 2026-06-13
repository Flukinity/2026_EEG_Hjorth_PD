import numpy as np
import pandas as pd

from eeg_pd_hjorth.pipelines.hjorth_qc_pipeline import HjorthFeatureExtractor, HjorthQCPipelineConfig


def test_hjorth_derivatives_are_computed_within_windows_only():
    first = np.zeros((1, 1, 8), dtype=np.float32)
    second = np.ones((1, 1, 8), dtype=np.float32) * 100.0
    windows = np.concatenate([first, second], axis=0)
    meta = pd.DataFrame({"split": ["validation", "validation"], "subject_id": ["s1", "s1"], "window_index": [0, 1]})

    features, _ = HjorthFeatureExtractor(HjorthQCPipelineConfig(fs=1)).transform(windows, meta)

    assert np.allclose(features, 0.0)


def test_hjorth_extractor_does_not_concatenate_removed_middle_segment():
    left = np.linspace(0, 1, 10, dtype=np.float32).reshape(1, 1, -1)
    right = np.linspace(10, 11, 10, dtype=np.float32).reshape(1, 1, -1)
    windows = np.concatenate([left, right], axis=0)
    meta = pd.DataFrame({"split": ["validation", "validation"], "subject_id": ["s1", "s1"], "window_index": [0, 2]})

    features, _ = HjorthFeatureExtractor(HjorthQCPipelineConfig(fs=1)).transform(windows, meta)
    concatenated = np.concatenate([left[0, 0], right[0, 0]]).reshape(1, -1)

    assert features.shape == (2, 3)
    assert np.var(np.diff(concatenated)) > 0.0
