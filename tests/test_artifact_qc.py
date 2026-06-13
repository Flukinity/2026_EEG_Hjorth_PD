import numpy as np
import pandas as pd

from eeg_pd_hjorth.preprocessing import ArtifactQC, ArtifactQCConfig


def test_spike_window_is_rejected_without_sample_replacement():
    clean = np.zeros((1, 2, 100), dtype=np.float32)
    spiky = clean.copy()
    spiky[0, 0, 50] = 1_000.0
    train = np.concatenate([clean, clean], axis=0)
    train_meta = pd.DataFrame({"split": ["train", "train"], "subject_id": ["a", "b"]})
    test_meta = pd.DataFrame({"split": ["validation"], "subject_id": ["c"]})

    qc = ArtifactQC(
        ArtifactQCConfig(
            threshold_mode="fixed",
            threshold_scope="global",
            fixed_thresholds={
                "max_abs": 100.0,
                "peak_to_peak": 100.0,
                "robust_dispersion": 100.0,
                "diff_max_abs": 100.0,
                "diff_peak_to_peak": 100.0,
                "flatline_fraction": 1.1,
            },
        )
    ).fit(train, train_meta)
    retained, score_df, rejected_df = qc.transform(spiky, test_meta)

    assert retained.tolist() == [False]
    assert bool(rejected_df.loc[0, "rejected_window"])
    assert spiky[0, 0, 50] == 1_000.0
    assert score_df["bad_channel_window"].any()


def test_train_quantile_thresholds_are_saved_after_fit():
    rng = np.random.default_rng(42)
    train = rng.normal(size=(5, 3, 100)).astype(np.float32)
    meta = pd.DataFrame({"split": ["train"] * 5, "subject_id": [f"s{i}" for i in range(5)]})

    qc = ArtifactQC(ArtifactQCConfig(threshold_mode="train_quantile", threshold_scope="channelwise")).fit(train, meta)

    assert qc.thresholds_ is not None
    assert qc.thresholds_["mode"] == "train_quantile"
    assert len(qc.thresholds_["thresholds"]["max_abs"]) == 3
