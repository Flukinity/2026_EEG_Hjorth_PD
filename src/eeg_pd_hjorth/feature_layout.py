from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

HJORTH_NAMES = ("activity", "mobility", "complexity")


@dataclass(frozen=True)
class FeatureLayout:
    """Index helper for flattened `(band, channel, hjorth)` feature matrices."""

    channels: tuple[str, ...]
    bands: tuple[str, ...]
    hjorth_names: tuple[str, ...] = HJORTH_NAMES

    @property
    def n_channels(self) -> int:
        return len(self.channels)

    @property
    def n_bands(self) -> int:
        return len(self.bands)

    @property
    def n_hjorth(self) -> int:
        return len(self.hjorth_names)

    @property
    def n_features(self) -> int:
        return self.n_bands * self.n_channels * self.n_hjorth

    @classmethod
    def from_counts(cls, n_channels: int, n_bands: int) -> "FeatureLayout":
        return cls(
            channels=tuple(f"Channel_{i + 1}" for i in range(n_channels)),
            bands=tuple(f"{2 * i}-{2 * i + 2}Hz" for i in range(n_bands)),
        )

    def flat_index(self, band_idx0: int, channel_idx0: int, hjorth_idx0: int) -> int:
        self._check_range("band", band_idx0, self.n_bands)
        self._check_range("channel", channel_idx0, self.n_channels)
        self._check_range("hjorth", hjorth_idx0, self.n_hjorth)
        return (
            band_idx0 * self.n_channels * self.n_hjorth
            + channel_idx0 * self.n_hjorth
            + hjorth_idx0
        )

    def channel_feature_indices(
        self,
        channels: Sequence[int | str],
        *,
        one_based: bool = True,
    ) -> list[int]:
        indices: list[int] = []
        for channel in channels:
            ch_idx0 = self.channel_to_index0(channel, one_based=one_based)
            for band_idx0 in range(self.n_bands):
                for hjorth_idx0 in range(self.n_hjorth):
                    indices.append(self.flat_index(band_idx0, ch_idx0, hjorth_idx0))
        return indices

    def band_feature_indices(
        self,
        bands: Sequence[int | str],
        *,
        one_based: bool = False,
    ) -> list[int]:
        indices: list[int] = []
        for band in bands:
            band_idx0 = self.band_to_index0(band, one_based=one_based)
            for channel_idx0 in range(self.n_channels):
                for hjorth_idx0 in range(self.n_hjorth):
                    indices.append(self.flat_index(band_idx0, channel_idx0, hjorth_idx0))
        return indices

    def channel_to_index0(self, channel: int | str, *, one_based: bool = True) -> int:
        if isinstance(channel, str):
            if channel in self.channels:
                return self.channels.index(channel)
            if channel.lower().startswith(("ch_", "channel_")):
                channel = int(channel.rsplit("_", 1)[1])
            else:
                raise ValueError(f"Unknown channel name: {channel}")
        idx = int(channel) - 1 if one_based else int(channel)
        self._check_range("channel", idx, self.n_channels)
        return idx

    def band_to_index0(self, band: int | str, *, one_based: bool = False) -> int:
        if isinstance(band, str):
            if band in self.bands:
                return self.bands.index(band)
            raise ValueError(f"Unknown band name: {band}")
        idx = int(band) - 1 if one_based else int(band)
        self._check_range("band", idx, self.n_bands)
        return idx

    @staticmethod
    def _check_range(name: str, value: int, size: int) -> None:
        if not 0 <= value < size:
            raise IndexError(f"{name} index {value} out of range for size {size}")
