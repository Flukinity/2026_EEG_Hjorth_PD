from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path


class UnmVariant(StrEnum):
    """Available UNM/Jim exports seen in this project.

    The Lee et al. paper describes UNM as containing eyes-open/eyes-closed
    recordings and medication-state considerations, but the distributed local
    exports are already pre-organized. Keep the choice explicit so runs are
    comparable instead of silently mixing versions.
    """

    OFF_REST = "off_rest"
    EYES_CLOSED = "eyes_closed"


UNM_FILENAMES: dict[UnmVariant, str] = {
    UnmVariant.OFF_REST: "EEG_Jim_rest_OFF_Unsegmented_WithAllChannels.mat",
    UnmVariant.EYES_CLOSED: "EEG_Jim_rest_Unsegmented_WithAllChannelsEYESCLOSED.mat",
}


@dataclass(frozen=True)
class HjorthConfig:
    fs: int = 500
    low_hz: float = 0.1
    high_hz: float = 30.0
    band_width_hz: int = 2
    bands: tuple[tuple[int, int], ...] = field(
        default_factory=lambda: tuple((i, i + 2) for i in range(0, 30, 2))
    )
    window_seconds: tuple[int, ...] = (20, 30, 40, 50, 60, 70)
    step_seconds: tuple[int, ...] = (10, 20, 30)
    derivative_scale_by_fs: bool = False


@dataclass(frozen=True)
class ExperimentConfig:
    project_root: Path = Path(".")
    processed_dir: Path = Path("data/processed")
    raw_payload_name: str = "raw_standardized_data.pkl"
    unm_variant: UnmVariant = UnmVariant.OFF_REST
    hjorth: HjorthConfig = field(default_factory=HjorthConfig)
    expected_jim_counts: tuple[int, int] = (27, 27)
    expected_iowa_counts: tuple[int, int] = (14, 14)

    @property
    def raw_payload_path(self) -> Path:
        return self.project_root / self.processed_dir / self.raw_payload_name

    @property
    def unm_filename(self) -> str:
        return UNM_FILENAMES[self.unm_variant]

    def with_processed_dir(self, processed_dir: str | Path) -> "ExperimentConfig":
        return ExperimentConfig(
            project_root=self.project_root,
            processed_dir=Path(processed_dir),
            raw_payload_name=self.raw_payload_name,
            unm_variant=self.unm_variant,
            hjorth=self.hjorth,
            expected_jim_counts=self.expected_jim_counts,
            expected_iowa_counts=self.expected_iowa_counts,
        )
