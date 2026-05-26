import numpy as np

from eeg_pd_hjorth.payload import SplitData, get_split, label_to_binary, make_payload, normalize_payload


def test_make_payload_keeps_legacy_aliases():
    train = SplitData(x=[np.zeros((1, 3))], y=["PD"], site="expanded", source="train")
    test = SplitData(x=[np.ones((1, 3))], y=["HC"], site="paper", source="test")

    payload = make_payload(
        train=train,
        test=test,
        fs=500,
        common_channels=["Cz"],
        dataset_version="unit",
    )

    assert payload["X_jim"] is payload["X_train"]
    assert payload["X_iowa"] is payload["X_test"]
    assert payload["jim_alias_for"] == "train"
    assert payload["iowa_alias_for"] == "test"


def test_normalize_legacy_payload_maps_jim_to_train_and_iowa_to_test():
    legacy = {
        "X_jim": [np.zeros((1, 3))],
        "y_jim": ["PD"],
        "X_iowa": [np.ones((1, 3))],
        "y_iowa": ["HC"],
    }

    payload = normalize_payload(legacy)

    x_train, y_train = get_split(payload, "train")
    x_test, y_test = get_split(payload, "iowa")
    assert x_train is legacy["X_jim"]
    assert x_test is legacy["X_iowa"]
    assert y_train.tolist() == ["PD"]
    assert y_test.tolist() == ["HC"]


def test_label_to_binary():
    assert label_to_binary(["PD", "HC", "Control", 1, 0]).tolist() == [1, 0, 0, 1, 0]
