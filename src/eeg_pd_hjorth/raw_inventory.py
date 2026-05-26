from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
import re

import pandas as pd


BRAINVISION_EXTENSIONS = {".vhdr", ".vmrk", ".eeg"}


@dataclass(frozen=True)
class RawFileRecord:
    path: Path
    stem: str
    extension: str
    label: str
    source_hint: str
    is_rest1: bool


def infer_label_from_name(filename: str) -> str:
    upper = filename.upper()
    number_match = re.search(r"(\d+)", filename)
    subject_num = int(number_match.group(1)) if number_match else None
    if upper.startswith("PD") or "_PD_" in upper:
        return "PD"
    if upper.startswith("CONTROL") or "CONTROL" in upper:
        return "HC"
    if subject_num is not None and 801 <= subject_num <= 829:
        return "PD"
    return "HC"


def infer_source_hint(filename: str) -> str:
    upper = filename.upper()
    if "REST" in upper or filename.endswith(".mat"):
        return "unm_mat"
    if filename.lower().endswith(tuple(BRAINVISION_EXTENSIONS)):
        return "brainvision"
    return "unknown"


def scan_raw_directory(raw_dir: str | Path) -> list[RawFileRecord]:
    raw_dir = Path(raw_dir)
    records: list[RawFileRecord] = []
    for path in sorted(raw_dir.iterdir()):
        if path.is_dir():
            continue
        ext = path.suffix.lower()
        if ext not in {".mat", ".vhdr", ".vmrk", ".eeg"}:
            continue
        records.append(
            RawFileRecord(
                path=path,
                stem=path.stem,
                extension=ext,
                label=infer_label_from_name(path.name),
                source_hint=infer_source_hint(path.name),
                is_rest1="REST1" in path.name.upper(),
            )
        )
    return records


def inventory_dataframe(raw_dir: str | Path) -> pd.DataFrame:
    return pd.DataFrame([record.__dict__ for record in scan_raw_directory(raw_dir)])


def summarize_inventory(raw_dir: str | Path) -> str:
    records = scan_raw_directory(raw_dir)
    ext_counts = Counter(record.extension for record in records)
    source_counts = Counter(record.source_hint for record in records)
    label_counts = Counter(record.label for record in records)
    rest1_count = sum(record.is_rest1 for record in records)

    brainvision_groups = defaultdict(set)
    for record in records:
        if record.extension in BRAINVISION_EXTENSIONS:
            brainvision_groups[record.stem].add(record.extension)
    missing_triples = {
        stem: sorted(BRAINVISION_EXTENSIONS - exts)
        for stem, exts in brainvision_groups.items()
        if exts != BRAINVISION_EXTENSIONS
    }

    lines = [
        f"Raw inventory: {Path(raw_dir)}",
        f"files: {len(records)}",
        f"extensions: {dict(sorted(ext_counts.items()))}",
        f"sources: {dict(sorted(source_counts.items()))}",
        f"labels: {dict(sorted(label_counts.items()))}",
        f"REST1 files: {rest1_count}",
        f"BrainVision subjects: {len(brainvision_groups)}",
    ]
    if missing_triples:
        lines.append("BrainVision incomplete triples:")
        for stem, missing in sorted(missing_triples.items())[:30]:
            lines.append(f"- {stem}: missing {missing}")
        if len(missing_triples) > 30:
            lines.append(f"- ... {len(missing_triples) - 30} more")
    return "\n".join(lines)
