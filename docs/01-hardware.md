# 01 · Hardware

Everything that goes into the box, and the quirks that will bite you if you ignore them.

## The brain

**Raspberry Pi Zero 2 W** — BCM2837 (same SoC as the Pi 3), quad-core Cortex-A53 @ 1 GHz, 512 MB RAM, aarch64.

- Needs the **40-pin header soldered on** (some Zero 2 W boards ship bare).
- Power goes into the **PWR** micro-USB port — *not* the data one next to it.
- Video is **mini-HDMI** (the small one). Not micro-HDMI, not USB-C, not full-size HDMI. Buy a mini-HDMI → HDMI adapter specifically.
- Only speaks **2.4 GHz** Wi-Fi.

## Storage

**microSD, 16 GB or more, class A1/A2.** After flashing, Windows won't read most of it — that's the Linux ext4 partition, and it's completely normal. If Windows offers to "format the disk," decline firmly.

## Controls

| Item | Detail |
|---|---|
| **Joystick** | Arcade digital stick with a small PCB and a 5-pin JST connector: 4 microswitch directions + a common line. Sanwa JLF clones are cheap and fine — but **measure the mounting-hole spacing with calipers**, clones drift 1–2 mm from the datasheet. |
| **6× arcade buttons** | Ø24–30 mm, microswitch type. The two **big** faston tabs are the switch (COM + NO) — order doesn't matter, it's just a switch. The two **small gold** pins are an LED and get ignored. |
| **4× 3D-printed buttons** | 6×6 mm tactile switches under printed caps for △ ✕ □ ○. See [3D printing](../hardware/3d-printing/README.md). |
| **Tactile switches** | For Start, Select, L2, R2. Note: a 4-leg 6×6 mm tact switch is really **2 contacts** — legs on the same side are already shorted. Use two **diagonally opposite** legs. |

## Audio

| Item | Detail |
|---|---|
| **MAX98357A** | Mono I2S class-D amp. Turns the Pi's digital I2S stream into speaker-level audio. Driven by the standard `hifiberry-dac` overlay. |
| **Speaker** | 3 W, 4 Ω, 40 mm. Wires straight to the amp's +/− terminals. Don't parallel two 4 Ω speakers on one amp — it drops to 2 Ω and risks the chip. |

## Power

**5V / 2A wall supply + micro-USB cable.** A PC USB port (500–900 mA) *can* work but may brown out once the display and amp are drawing current — if you see the undervoltage lightning-bolt icon, switch to the wall supply.

## Case & tools

- **3 mm plywood or MDF** for the [laser-cut case](../hardware/case/README.md).
- A **laser cutter** with a ≥ 400 × 400 mm bed.
- A **3D printer** for the button caps.
- A soldering iron, calipers, and a multimeter (invaluable for identifying joystick pins — see [troubleshooting](05-troubleshooting.md)).

## The display

Use any **HDMI monitor that has its own stand**, so none of its weight hangs off the console. The Pi's port is **mini-HDMI** — you need a mini-HDMI → HDMI adapter (not USB-C, not full-size HDMI).

> 🖥️ **Don't try to drive a small SPI TFT screen directly from the Pi for gaming.** It can be made to work, but SPI bandwidth caps a full frame at ~3 fps — fine for menus, useless for emulation. Go HDMI and don't look back.

---

Next: [02 · Software setup →](02-software-setup.md)
