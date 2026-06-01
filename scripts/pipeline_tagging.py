from __future__ import annotations


def format_seconds_for_key(value: float) -> str:
    value = float(value)
    return str(int(value)) if value.is_integer() else str(value).rstrip("0").rstrip(".")


def make_config_key(window_sec: float, step_sec: float) -> str:
    return f"w{format_seconds_for_key(window_sec)}_s{format_seconds_for_key(step_sec)}"


def parse_list(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def parse_manual_band_k(value: str) -> dict[str, int]:
    if not value.strip():
        return {}
    parsed: dict[str, int] = {}
    for part in value.split(","):
        if not part.strip():
            continue
        if ":" not in part:
            raise ValueError(f"manual band spec must look like drop7:3, got {part!r}")
        mode, count = part.split(":", 1)
        parsed[mode.strip()] = int(count.strip())
    return parsed


def parse_config_overrides(value: str) -> dict[str, str]:
    if not value.strip():
        return {}
    parsed: dict[str, str] = {}
    for part in value.split(","):
        if not part.strip():
            continue
        if ":" not in part:
            raise ValueError(f"config override must look like drop7:w60_s15, got {part!r}")
        mode, config = part.split(":", 1)
        parsed[mode.strip()] = config.strip()
    return parsed


def parse_int_list(value: str) -> list[int]:
    if not value.strip():
        return []
    return [int(part.strip()) for part in value.split(",") if part.strip()]


def experiment_tag(base_tag: str, drop_mode: str, run_tag: str) -> str:
    tag = base_tag if drop_mode == "none" else f"{base_tag}_{drop_mode}"
    return f"{tag}_{run_tag}" if run_tag else tag
