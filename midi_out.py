from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Optional

import mido

from config import MidiSettings

logger = logging.getLogger(__name__)


@dataclass
class MidiOutput:
    settings: MidiSettings
    port: Optional[mido.ports.BaseOutput] = None

    def __post_init__(self) -> None:
        self._open_port()

    def _open_port(self) -> None:
        try:
            if self.settings.create_virtual and hasattr(mido, "open_output"):
                self.port = mido.open_output(self.settings.port_name, virtual=True)
            else:
                self.port = mido.open_output(self.settings.port_name)
            logger.info("Opened MIDI port: %s", self.settings.port_name)
        except Exception as exc:  # pragma: no cover - runtime guard
            logger.error("Failed to open MIDI port %s: %s", self.settings.port_name, exc)
            self.port = None

    def send_cc(self, cc: int, value: int) -> None:
        if not self.port:
            return
        value = max(0, min(int(value), 127))
        cc = max(0, min(int(cc), 127))
        msg = mido.Message("control_change", channel=self.settings.channel - 1, control=cc, value=value)
        try:
            self.port.send(msg)
        except Exception as exc:  # pragma: no cover - runtime guard
            logger.error("Failed to send MIDI CC %s=%s: %s", cc, value, exc)

    def close(self) -> None:
        if self.port:
            try:
                self.port.close()
            finally:
                self.port = None
