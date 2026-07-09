<div align="center">

# 🕹️ Pi Arcade — a DIY Retro Console

**A hand-built arcade console running on a $15 computer, a pile of buttons, and a stubborn refusal to give up.**

Raspberry Pi Zero 2 W · Batocera · a custom Python gamepad · I2S sound · a laser-cut wooden case

[![Platform](https://img.shields.io/badge/platform-Raspberry%20Pi%20Zero%202%20W-c51a4a)](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/)
[![OS](https://img.shields.io/badge/OS-Batocera%2043.1-5c2d91)](https://batocera.org/)
[![Language](https://img.shields.io/badge/code-Python%203-3776ab)](scripts/gamepad_gpio.py)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/status-it%20actually%20works-success)](docs/04-build-log.md)

</div>

---

## What is this?

It's a homemade arcade stick that thinks it's a PlayStation. Under the hood there's a **Raspberry Pi Zero 2 W** running **Batocera**, fourteen physical buttons wired straight to the GPIO header, a real **joystick**, and a small **I2S amplifier** so it can go *bleep bloop* out loud. The buttons talk to the system through a **tiny custom Python script** (because the built-in driver refused to give us L2 and R2, and this is a PlayStation project — you do not ship a PlayStation project without L2 and R2).

The whole thing lives in a **laser-cut plywood case** you can make yourself, with an external drawing-tablet monitor doing display duty.

> **Fair warning:** the Pi Zero 2 W is a wonderful little chip that costs less than a pizza. It will run NES, SNES, Genesis, arcade, and Game Boy titles all day long. It will *also* run PS1 — right up until *Gran Turismo* asks it politely to reconsider its life choices. Manage your expectations and you'll have a blast.

---

## Table of contents

- [Features](#features)
- [The build in one picture](#the-build-in-one-picture)
- [Bill of materials](#bill-of-materials-what-it-costs-in-parts)
- [Quick start](#quick-start-5-steps)
- [Wiring / GPIO map](#wiring--gpio-map)
- [The software](#the-software)
- [The case](#the-case-laser-cut-plywood)
- [The journey](#the-journey-aka-what-went-wrong)
- [Documentation](#full-documentation)
- [Credits & license](#credits)

---

## Features

- 🎮 **Full 14-button PlayStation layout** — D-pad, Cross/Circle/Square/Triangle, L1/R1, **L2/R2**, Start, Select.
- 🧠 **Custom virtual gamepad** in ~150 lines of Python — no fixed pinout, no external resistors, software debounce included.
- 🔊 **Real sound** via a MAX98357A I2S amplifier and a 3 W speaker (no crackly headphone-jack nonsense).
- 🆘 **PC-free combos** — `Select + L2` quits a game, `Select + R2` reboots. The console is fully self-sufficient.
- 🪵 **Laser-cut wooden case** — full dimensioned design, finger-jointed, fits a 400 × 400 mm laser bed.
- 📚 **A brutally honest build log** — including the display saga that ate three days (spoiler: physics won).

---

## The build in one picture

```
                    ┌─────────────────────────────┐
   External monitor │   Huion GT-191 (HDMI)       │
   on its own stand │   EmulationStation UI       │
                    └──────────────┬──────────────┘
                                   │ mini-HDMI → HDMI
        Laser-cut plywood case     │
     ┌─────────────────────────────┴───────────────────────────┐
     │   🕹 joystick        ○ ○ ○      △                        │
     │                      ○ ○ ○   □     ○   (3D-printed caps)  │
     │                                 ✕                        │
     │  ┌───────────────────────────────────────────────────┐  │
     │  │  Raspberry Pi Zero 2 W   +   MAX98357A  +  speaker │  │
     │  │  buttons ── GPIO ── gamepad_gpio.py ── /dev/uinput │  │
     │  └───────────────────────────────────────────────────┘  │
     └──────────────────────────────────────────────────────────┘
```

*(Photos go in [`assets/`](assets/) — drop your build pics there and they'll show up here.)*

---

## Bill of materials (what it costs in parts)

| Part | Notes |
|---|---|
| **Raspberry Pi Zero 2 W** (soldered 40-pin header) | The brain. BCM2837, quad-core, aarch64. |
| **microSD card** 16 GB+ (A1/A2) | Holds Batocera + games. |
| **Joystick** | Arcade digital stick, 5-pin (4 microswitch directions + common GND). Sanwa JLF clone works. |
| **6× arcade buttons** Ø24–30 mm | Microswitch, 2 real contacts (COM + NO). |
| **4× 3D-printed buttons** | Tactile 6×6 mm switches under printed caps for △ ✕ □ ○. See [3D printing](hardware/3d-printing/). |
| **Extra tactile switches** | For Start, Select, L2, R2. |
| **MAX98357A** I2S amp (mono) | Turns the Pi's digital audio into actual sound. |
| **Speaker** 3 W 4 Ω (40 mm) | The loud part. |
| **Wires / terminal blocks / jumpers** | No breadboard in the final build — screw terminals or solder. |
| **5V / 2A power supply** + micro-USB | Feed the **PWR** port, not the data one. |
| **Plywood / MDF, 3 mm** | For the [laser-cut case](hardware/case/). |
| **A monitor** | The build used a Huion GT-191 drawing tablet (HDMI, has its own stand). Any HDMI screen works. |

Full details with part quirks: [`docs/01-hardware.md`](docs/01-hardware.md).

---

## Quick start (5 steps)

> Full, click-by-click instructions live in [`docs/02-software-setup.md`](docs/02-software-setup.md). This is the elevator version.

**1. Flash Batocera.** Grab the **Raspberry Pi Zero 2** image from [batocera.org](https://batocera.org/) and flash it with Raspberry Pi Imager (*Choose OS → Use custom → the `.img.gz`*). Do **not** apply the "OS customization" settings — those are for Raspberry Pi OS and will break Batocera.

**2. Get on the network.** Edit `batocera-boot.conf` on the readable BATOCERA partition:
```ini
wifi.enable=1
wifi.ssid=YourNetwork
wifi.key=YourPassword
```
The Pi Zero 2 W only sees **2.4 GHz** Wi-Fi. Then `ssh root@batocera` (password `linux`).

**3. Wire the buttons.** Follow the [GPIO map](#wiring--gpio-map). Every button: one leg to its GPIO, the other to a shared GND rail.

**4. Install the gamepad script.**
```bash
# turn OFF the stock driver so it doesn't fight our script
batocera-settings-set controllers.gpio.enabled 0

# copy the two files over the network share (\\batocera) into:
#   /userdata/system/scripts/gamepad_gpio.py
#   /userdata/system/custom.sh
chmod +x /userdata/system/custom.sh
reboot
```

**5. Map it in EmulationStation.** *Controller Settings → Configure a Controller*, press each button when prompted, set **Hotkey → Select**. Add your BIOS + games, and go. 🎉

---

## Wiring / GPIO map

Logic for every button: **GPIO ↔ button ↔ GND**, internal pull-up on, pressed = LOW. No resistors.

> ⚠️ **"GPIO 17" is not "physical pin 17."** BCM numbers ≠ board positions. The number-one killer of DIY gamepads. Use the pin column below and count carefully — pin 1 is the one with the little square pad.

### Buttons

| Function | BCM | Physical pin |
|---|:--:|:--:|
| Triangle △ (North) | 5 | 29 |
| Circle ○ (East) | 6 | 31 |
| Cross ✕ (South) | 13 | 33 |
| Square □ (West) | 16 | 36 |
| L1 | 12 | 32 |
| R1 | 20 | 38 |
| L2 | 24 | 18 |
| R2 | 25 | 22 |
| Start | 26 | 37 |
| Select | 23 | 16 |

### Joystick (D-pad)

| Direction | BCM | Physical pin |
|---|:--:|:--:|
| Up | 4 | 7 |
| Down | 17 | 11 |
| Left | 27 | 13 |
| Right | 22 | 15 |
| Common | GND | pin 39 |

### Audio — MAX98357A (I2S, these pins are mandatory)

| Amp pin | BCM | Physical pin |
|---|:--:|:--:|
| VIN | — | 5V (pin 2) |
| GND | — | GND (pin 9) |
| BCLK | 18 | 12 |
| LRC | 19 | 35 |
| DIN | 21 | 40 |

**Ground:** daisy-chain all the button COMs + joystick common + speaker GND into one wire, then land 1–2 ends on the Pi's GND pins (6, 9, 14, 20, 25, 30, 34, 39).

A printable, copy-paste version lives in [`hardware/wiring/README.md`](hardware/wiring/README.md).

---

## The software

Two files. That's the whole input system.

- **[`scripts/gamepad_gpio.py`](scripts/gamepad_gpio.py)** — reads all 14 GPIO lines with `gpiod` v2, debounces them, and publishes a virtual gamepad through `evdev`/uinput. Also handles the `Select + L2` / `Select + R2` system combos.
- **[`scripts/custom.sh`](scripts/custom.sh)** — Batocera's boot hook. Launches the script on startup (and `pkill`s any stray copy first, because two scripts fighting over the same GPIO lines is a fast route to a boot loop).

Runtime deps are already on Batocera 43.x: `python3`, `python-gpiod` v2.x, `python-evdev`. Nothing to install.

Why not the built-in driver? See the [build log](docs/04-build-log.md) — short version: it has a hard-coded pinout, no L2/R2, and known "reads only 2–3 buttons" bugs on Batocera 41–43. We politely declined.

---

## The case (laser-cut plywood)

A simple, sturdy fight-stick enclosure designed to be cut from **3 mm plywood** on a **400 × 400 mm** laser bed.

- **Footprint:** 350 × 200 mm · **top tilted 10°** for wrist comfort · front 70 mm, back 105 mm tall.
- **Finger joints** on every edge (the teeth on the sloped edge are drawn *perpendicular to that edge* — a detail that trips up every box generator).
- Ventilation grid in the back/bottom (the Pi barely gets warm, natural convection is plenty).

LightBurn source files: [`hardware/case/`](hardware/case/) → `case-top.lbrn2`, `case-sides-front-back.lbrn2`.
Full dimensioned notes, hole sizes, and laser kerf tips: [`hardware/case/README.md`](hardware/case/README.md).

> 🪚 **Cut a test strip first.** Laser kerf makes holes come out 0.1–0.3 mm bigger than drawn. Burn one hole per diameter on a scrap before you commit to the real panel. Measuring twice is cheaper than cutting a 350 mm panel twice.

---

## The journey (aka: what went wrong)

Every good build is 20% building and 80% detective work. The full, unabridged saga is in the **[build log](docs/04-build-log.md)**, but here are the greatest hits:

- 🎥 **A security camera cosplayed as the Raspberry Pi** for an entire evening. Same Wi-Fi chip vendor, answered every ping, sat at the IP we were SSHing into. The Pi was off the whole time. Trust nothing; verify by pulling the plug.
- 🖥️ **The SPI display saga.** Three days, three drivers (`fbcp` → `fbtft` → `mipi-dbi-spi`). We got it *fully working*... and then learned that a tiny SPI screen pushes about 3 fps at full frame. Physics: undefeated. We switched to HDMI and moved on with our dignity mostly intact.
- 🔇 **Silent audio** that turned out to be PipeWire quietly routing everything to a "Dummy Output." The speaker was fine. The software just needed a stern talking-to.
- 🔀 **"Select goes right"** and other haunted-controller behavior — all traced back to that one built-in driver with its immovable pinout.

If you're building your own, [`docs/05-troubleshooting.md`](docs/05-troubleshooting.md) is the file that saves your weekend.

---

## Full documentation

| Doc | What's inside |
|---|---|
| [`docs/01-hardware.md`](docs/01-hardware.md) | Every component, with the quirks that matter. |
| [`docs/02-software-setup.md`](docs/02-software-setup.md) | Batocera install → Wi-Fi → BIOS → games → controller mapping. |
| [`docs/03-audio.md`](docs/03-audio.md) | Getting the MAX98357A I2S amp to make noise. |
| [`docs/04-build-log.md`](docs/04-build-log.md) | The full chronological story, dates and all. |
| [`docs/05-troubleshooting.md`](docs/05-troubleshooting.md) | Symptom → cause → fix, plus a command cheat-sheet. |
| [`hardware/case/README.md`](hardware/case/README.md) | Laser-cut case dimensions & cut notes. |
| [`hardware/3d-printing/README.md`](hardware/3d-printing/README.md) | Which STLs to print and where to get them. |
| [`hardware/wiring/README.md`](hardware/wiring/README.md) | The GPIO map as a standalone reference. |
| [`firmware/README.md`](firmware/README.md) | The archived SPI-display experiment, for the brave. |

---

## Credits

Built by **Dima** ([dima.adhd](https://www.tiktok.com/@dima.adhd)) — a "build a console" mission that got gloriously out of hand.

- 3D-printed button caps: [Thingiverse #6052237](https://www.thingiverse.com/thing:6052237)
- Speaker enclosure: [Printables — 40 mm speaker enclosure](https://www.printables.com/model/1212645-40mm-speaker-enclosure/files)
- Runs on the excellent [Batocera](https://batocera.org/) retro-gaming OS.

**A note on BIOS & ROMs:** PS1 BIOS files are Sony property and games belong to their publishers. Dump them from hardware you own. This project ships neither — just the wires, the code, and the wood.

## License

Code and hardware designs are released under the [MIT License](LICENSE). Build one, remix it, put it in a nicer box than I did.

<div align="center">

*Made with solder smoke, a laser cutter, and an unreasonable number of GND wires.*

</div>
