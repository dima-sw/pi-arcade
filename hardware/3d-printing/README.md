# 3D-printed parts

The parts you print rather than cut. No STLs are bundled here — these are the sources they came from, so you always get the latest version and proper attribution.

## Parts to print

| Part | Source |
|---|---|
| **Arcade button caps** (for the tactile-switch buttons: △ ✕ □ ○, Start, Select) | [Thingiverse #6052237](https://www.thingiverse.com/thing:6052237) |
| **40 mm speaker enclosure** | [Printables — 40 mm speaker enclosure](https://www.printables.com/model/1212645-40mm-speaker-enclosure/files) |

## Printed button design notes

The 3D-printed buttons ride on **6×6×6 mm tactile switches**:

- Moving top **12 mm**, **panel hole 18 mm**, crown **22 mm**.
- Assembly: tactile switch in the "well", plunger on top, crown snapped on, a drop of superglue from below.
- ⚠️ The plunger's shoulders must sit **below** the well's rim at rest — otherwise the tactile switch stays under tension and won't click reliably. Sand the crown holes if the buttons bind.
- The well should be parameterised for the **actual panel thickness** you use (3 mm here).

## General model sources

If you want to remix or find alternatives:

- [Printables](https://www.printables.com/)
- [Thingiverse](https://www.thingiverse.com/)
- [Cults3D](https://cults3d.com/)

### Handheld references (from the earlier handheld concept)

The project briefly aimed at a Game Boy-style handheld before becoming an arcade console. If you go that route, these are excellent starting-point cases:

- **PiGRRL Zero** (Adafruit) — Pi Zero + small SPI screen + 14 printed buttons, landscape. `dpad.stl`, `buttons.stl`, `shoulder-button.stl`, `case-top.stl`, `case-bot.stl`. CC BY-SA. Guide: [learn.adafruit.com/pigrrl-zero](https://learn.adafruit.com/pigrrl-zero).
- **Pirakeet / Pirakeet V2** (Thingiverse) — compact, made for the Pi Zero (80 × 104 mm).
- **Pocket PiGRRL** (Adafruit) — great slicer/material reference.

> Tip: grab the CAD source (Fusion 360 / STEP), not just the STL mesh — Adafruit often publishes it on GitHub, and it's far easier to resize a screen window or move button holes in CAD than in a mesh.
