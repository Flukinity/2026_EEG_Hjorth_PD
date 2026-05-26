import pytest

from eeg_pd_hjorth.feature_layout import FeatureLayout


def test_channel_indices_are_explicitly_one_based_by_default():
    layout = FeatureLayout.from_counts(n_channels=4, n_bands=2)

    assert layout.channel_to_index0(1) == 0
    assert layout.channel_to_index0("Channel_4") == 3
    assert layout.channel_feature_indices([1]) == [0, 1, 2, 12, 13, 14]


def test_zero_based_channel_indices_require_flag():
    layout = FeatureLayout.from_counts(n_channels=4, n_bands=2)

    assert layout.channel_to_index0(0, one_based=False) == 0
    with pytest.raises(IndexError):
        layout.channel_to_index0(0)


def test_band_indices_accept_names():
    layout = FeatureLayout.from_counts(n_channels=2, n_bands=3)

    assert layout.band_to_index0("4-6Hz") == 2
    assert layout.band_feature_indices(["2-4Hz"]) == [6, 7, 8, 9, 10, 11]
