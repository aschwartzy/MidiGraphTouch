from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Tuple

from config import Config
from midi_out import MidiOutput


@dataclass
class AxisState:
    value: float = 0.0  # normalized -1..1
    cc_value: int = 0


class TouchController:
    def __init__(self, config: Config, midi: MidiOutput):
        self.config = config
        self.midi = midi
        self.active = False
        self.position: Tuple[float, float] = (0.0, 0.0)
        self.smoothed: Tuple[float, float] = (0.0, 0.0)
        self.axis_x = AxisState()
        self.axis_y = AxisState()

    def _apply_deadzone(self, x: float, y: float) -> Tuple[float, float]:
        radius = math.hypot(x, y)
        if radius < self.config.touch.deadzone:
            return 0.0, 0.0
        scaled_radius = min(radius, self.config.touch.clamp_radius)
        denom = max(self.config.touch.clamp_radius - self.config.touch.deadzone, 1e-6)
        normalized_radius = (scaled_radius - self.config.touch.deadzone) / denom
        if radius == 0:
            return 0.0, 0.0
        factor = normalized_radius / radius
        return x * factor, y * factor

    def _smooth(self, target: Tuple[float, float]) -> Tuple[float, float]:
        alpha = self.config.touch.smoothing
        if alpha <= 0:
            self.smoothed = target
            return target
        sx, sy = self.smoothed
        tx, ty = target
        smoothed = (sx + (tx - sx) * (1 - alpha), sy + (ty - sy) * (1 - alpha))
        self.smoothed = smoothed
        return smoothed

    def _normalized_to_cc(self, axis_value: float) -> int:
        scaled = (axis_value + 1) * 0.5
        return int(min(max(round(scaled * 127), 0), 127))

    def _send_if_needed(self, axis: AxisState, cc: int, new_value: int) -> None:
        if abs(new_value - axis.cc_value) >= self.config.touch.threshold:
            axis.cc_value = new_value
            self.midi.send_cc(cc, new_value)

    def update_touch(self, position: Tuple[float, float]) -> Tuple[int, int]:
        self.active = True
        x, y = position
        if self.config.touch.invert_y:
            y = -y
        x, y = self._apply_deadzone(x, y)
        x, y = self._smooth((x, y))
        self.position = (x, y)

        self.axis_x.value = x
        self.axis_y.value = y

        cc_x_val = self._normalized_to_cc(x)
        cc_y_val = self._normalized_to_cc(y)

        self._send_if_needed(self.axis_x, self.config.midi.cc_x, cc_x_val)
        self._send_if_needed(self.axis_y, self.config.midi.cc_y, cc_y_val)

        return cc_x_val, cc_y_val

    def release(self) -> Tuple[int, int]:
        cc_x_val, cc_y_val = self.axis_x.cc_value, self.axis_y.cc_value
        if self.config.touch.zero_on_release:
            cc_x_val = cc_y_val = 0
            self.axis_x = AxisState(value=0.0, cc_value=cc_x_val)
            self.axis_y = AxisState(value=0.0, cc_value=cc_y_val)
            self.midi.send_cc(self.config.midi.cc_x, cc_x_val)
            self.midi.send_cc(self.config.midi.cc_y, cc_y_val)
        self.active = False
        self.position = (0.0, 0.0)
        self.smoothed = (0.0, 0.0)
        return cc_x_val, cc_y_val
