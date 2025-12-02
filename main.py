import logging
from pathlib import Path

from config import Config, load_config
from controller import TouchController
from midi_out import MidiOutput
from ui import TouchUI

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")


def main() -> None:
    config_path = Path("config.yaml")
    cfg: Config = load_config(config_path)
    midi = MidiOutput(cfg.midi)
    controller = TouchController(cfg, midi)

    ui = TouchUI(cfg, controller)
    try:
        ui.run()
    finally:
        midi.close()


if __name__ == "__main__":
    main()
