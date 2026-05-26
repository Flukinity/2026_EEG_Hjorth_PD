import numpy as np

from eeg_pd_hjorth.features import compute_hjorth_params, segment_and_extract


def test_hjorth_constant_signal_is_finite():
    segment = np.ones((2, 100))

    params = compute_hjorth_params(segment)

    assert params.shape == (2, 3)
    assert np.all(np.isfinite(params))
    assert np.allclose(params, 0.0)


def test_segment_and_extract_returns_subject_arrays():
    subjects = [np.random.default_rng(42).normal(size=(3, 1000))]

    features = segment_and_extract(subjects, fs=100, window_seconds=2, step_seconds=1)

    assert len(features) == 1
    assert features[0].shape == (9, 9)
