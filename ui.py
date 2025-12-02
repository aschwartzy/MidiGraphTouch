from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Tuple

import pygame

from config import Config
from controller import TouchController

logger = logging.getLogger(__name__)


@dataclass
class TouchUI:
    config: Config
    controller: TouchController
    screen: pygame.Surface | None = None
    clock: pygame.time.Clock | None = None
    font: pygame.font.Font | None = None
    last_cc: Tuple[int, int] = (0, 0)

    def setup(self) -> None:
        pygame.init()
        flags = pygame.FULLSCREEN if self.config.ui.full_screen else 0
        self.screen = pygame.display.set_mode((0, 0), flags)
        pygame.display.set_caption("MidiGraphTouch")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, self.config.ui.font_size)
        logger.info("Pygame initialized %sx%s", *self.screen.get_size())

    def _draw_axes(self) -> None:
        assert self.screen
        width, height = self.screen.get_size()
        cx, cy = width // 2, height // 2
        pygame.draw.line(self.screen, self.config.ui.axis_color, (0, cy), (width, cy), 2)
        pygame.draw.line(self.screen, self.config.ui.axis_color, (cx, 0), (cx, height), 2)

    def _draw_touch(self) -> None:
        assert self.screen
        width, height = self.screen.get_size()
        cx, cy = width // 2, height // 2
        x, y = self.controller.position
        px = cx + int(x * cx)
        py = cy - int(y * cy)
        pygame.draw.circle(self.screen, self.config.ui.touch_color, (px, py), 16)

    def _draw_meters(self) -> None:
        if not self.config.ui.show_cc_meters:
            return
        assert self.screen and self.font
        width, height = self.screen.get_size()
        meter_h = height - self.config.ui.meter_padding * 2
        base_x = self.config.ui.meter_padding
        labels = [("X", self.last_cc[0]), ("Y", self.last_cc[1])]

        for idx, (label, value) in enumerate(labels):
            x = base_x + idx * (self.config.ui.meter_width + self.config.ui.meter_padding)
            rect_bg = pygame.Rect(x, self.config.ui.meter_padding, self.config.ui.meter_width, meter_h)
            pygame.draw.rect(self.screen, self.config.ui.axis_color, rect_bg, 1)
            fill_h = int((value / 127) * (meter_h - 4))
            rect_fill = pygame.Rect(x + 2, height - self.config.ui.meter_padding - fill_h, self.config.ui.meter_width - 4, fill_h)
            pygame.draw.rect(self.screen, self.config.ui.meter_color, rect_fill)
            text = self.font.render(f"{label}:{value:03d}", True, self.config.ui.text_color)
            self.screen.blit(text, (x - 2, height - text.get_height() - 4))

    def _draw_labels(self) -> None:
        assert self.screen and self.font
        width, height = self.screen.get_size()
        cx, cy = width // 2, height // 2
        axis_label = self.font.render("Center", True, self.config.ui.text_color)
        self.screen.blit(axis_label, (cx + 10, cy + 10))
        cc_label = self.font.render(
            f"CC X:{self.config.midi.cc_x} Y:{self.config.midi.cc_y} CH:{self.config.midi.channel}",
            True,
            self.config.ui.text_color,
        )
        self.screen.blit(cc_label, (10, 10))

    def _handle_touch_event(self, pos: Tuple[int, int]) -> None:
        assert self.screen
        width, height = self.screen.get_size()
        cx, cy = width / 2, height / 2
        norm_x = (pos[0] - cx) / cx
        norm_y = (cy - pos[1]) / cy
        self.last_cc = self.controller.update_touch((norm_x, norm_y))

    def run(self) -> None:
        self.setup()
        assert self.screen and self.clock
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self._handle_touch_event(event.pos)
                elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
                    self._handle_touch_event(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP:
                    self.last_cc = self.controller.release()

            self.screen.fill(self.config.ui.background_color)
            self._draw_axes()
            if self.controller.active:
                self._draw_touch()
            self._draw_meters()
            self._draw_labels()

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
