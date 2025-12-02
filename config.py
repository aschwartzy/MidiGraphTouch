from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Tuple

import yaml


@dataclass
class MidiSettings:
    port_name: str = "MidiGraphTouch"
    channel: int = 1
    cc_x: int = 1
    cc_y: int = 74
    create_virtual: bool = True

    def validate(self) -> None:
        self.channel = int(min(max(self.channel, 1), 16))
        self.cc_x = int(min(max(self.cc_x, 0), 127))
        self.cc_y = int(min(max(self.cc_y, 0), 127))


@dataclass
class TouchSettings:
    deadzone: float = 0.05
    clamp_radius: float = 1.0
    smoothing: float = 0.2
    threshold: int = 1
    zero_on_release: bool = True
    invert_y: bool = True

    def validate(self) -> None:
        self.deadzone = max(0.0, min(self.deadzone, 0.9))
        self.clamp_radius = max(0.1, min(self.clamp_radius, 2.0))
        self.smoothing = max(0.0, min(self.smoothing, 0.95))
        self.threshold = max(0, min(int(self.threshold), 127))


@dataclass
class UISettings:
    full_screen: bool = True
    show_cc_meters: bool = True
    background_color: Tuple[int, int, int] = (10, 10, 10)
    axis_color: Tuple[int, int, int] = (80, 80, 80)
    touch_color: Tuple[int, int, int] = (0, 200, 255)
    meter_color: Tuple[int, int, int] = (0, 180, 80)
    text_color: Tuple[int, int, int] = (220, 220, 220)
    font_size: int = 24
    meter_width: int = 18
    meter_padding: int = 10

    def validate(self) -> None:
        self.font_size = max(12, min(int(self.font_size), 96))
        self.meter_width = max(8, min(int(self.meter_width), 64))
        self.meter_padding = max(4, min(int(self.meter_padding), 64))


@dataclass
class Config:
    midi: MidiSettings = field(default_factory=MidiSettings)
    touch: TouchSettings = field(default_factory=TouchSettings)
    ui: UISettings = field(default_factory=UISettings)

    def validate(self) -> None:
        self.midi.validate()
        self.touch.validate()
        self.ui.validate()


_DEFAULT_CONFIG = Config()


def _merge_defaults(data: Dict[str, Any], default: Config) -> Config:
    midi_data = data.get("midi", {}) if isinstance(data, dict) else {}
    touch_data = data.get("touch", {}) if isinstance(data, dict) else {}
    ui_data = data.get("ui", {}) if isinstance(data, dict) else {}

    midi = MidiSettings(**{**default.midi.__dict__, **midi_data})
    touch = TouchSettings(**{**default.touch.__dict__, **touch_data})
    ui = UISettings(**{**default.ui.__dict__, **ui_data})

    cfg = Config(midi=midi, touch=touch, ui=ui)
    cfg.validate()
    return cfg


def load_config(path: Path | str = "config.yaml") -> Config:
    path = Path(path)
    if not path.exists():
        save_config(_DEFAULT_CONFIG, path)
        return _DEFAULT_CONFIG

    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}

    return _merge_defaults(data, _DEFAULT_CONFIG)


def save_config(config: Config, path: Path | str = "config.yaml") -> None:
    path = Path(path)
    payload = {
        "midi": config.midi.__dict__,
        "touch": config.touch.__dict__,
        "ui": config.ui.__dict__,
    }
    with path.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(payload, fh, sort_keys=False)
