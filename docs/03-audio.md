# 03 · Audio (MAX98357A over I2S)

Getting a small I2S amplifier to make noise on Batocera 43. It's easy once you know the two gotchas.

## Wiring

| MAX98357A | Pi (BCM / physical pin) |
|---|---|
| VIN | 5V (pin 2) |
| GND | GND (pin 9) |
| BCLK | GPIO18 (pin 12) |
| LRC | GPIO19 (pin 35) |
| DIN | GPIO21 (pin 40) |
| GAIN / SD | leave unconnected (mono default) |

These I2S pins are fixed by the Pi's hardware — you can't move them, so plan the button map around them (this project already does).

The speaker connects directly to the amp's **+ / −** output terminals.

## Enable the overlay

Edit `/boot/config.txt`:

```ini
dtparam=audio=off
dtoverlay=hifiberry-dac
```

Remove any conflicting `dtparam=audio=on` line — leave only `off`. The MAX98357A is driven by the standard `hifiberry-dac` overlay and shows up as `card 0: sndrpihifiberry`.

Make `/boot` writable first if needed, and save afterwards:
```bash
mount -o remount,rw /boot
# ...edit config.txt...
batocera-save-overlay
reboot
```

## Point Batocera at it

```bash
batocera-settings-set audio.device "sndrpihifiberry"
batocera-settings-set audio.bgmusic 1
```

## Gotcha #1 — "Dummy Output"

Symptom: the card shows up in `aplay -l`, but there's no sound. Check with:

```bash
wpctl status
```

If the only active **Sink** is **"Dummy Output,"** PipeWire never created a real sink for the amp. A reboot after setting `audio.device` fixes it — the real sink appears and sound comes out.

## Gotcha #2 — no volume control is normal

The MAX98357A has **no ALSA volume control** (`amixer scontrols` is empty). That's expected — volume is handled in software upstream. Don't go hunting for a hardware mixer that doesn't exist.

Also: a direct `aplay` may return `Invalid argument` because PipeWire owns the card. Test through PipeWire instead:

```bash
pw-play /usr/share/sounds/Mallet.wav
fuser -v /dev/snd/*     # see who's holding the card
```
