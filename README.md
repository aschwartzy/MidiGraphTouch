# MidiGraphTouch

A simple touch-to-MIDI CC controller with a fullscreen Pygame UI. Drag on the screen to send MIDI CC values from a virtual port (useful on Raspberry Pi touch displays) with visual feedback.

## Running

```bash
python3 main.py
```

On Raspberry Pi OS, install dependencies first:

```bash
sudo apt-get update
sudo apt-get install -y python3-pygame python3-mido python3-rtmidi
```

If you prefer `pip`, ensure the system packages for `rtmidi` are available and install:

```bash
python3 -m pip install pygame mido python-rtmidi pyyaml
```

## Configuration

Settings live in `config.yaml` and include MIDI channel/CC numbers, deadzones, smoothing, and UI colors. Defaults are written on first run.
