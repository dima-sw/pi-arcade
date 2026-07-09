# 04 · Build log — the whole story

This is the honest version: the dead ends, the two-day rabbit holes, and the moment physics quietly won. Reconstructed from the working sessions, in order.

The project started as one line on a "build a console" mission wheel. It did not stay one line.

---

## Act I — "How do I wire a button without soldering?" (July 4)

The original dream: a **PlayStation handheld**, Game Boy shape, tiny SPI screen, 14 buttons. We got the fundamentals working fast on a breadboard:

- Batocera flashed and booting (after learning the hard way that the USB card reader was dead — Code 43 — and the laptop's SD slot worked fine).
- Wi-Fi configured headless via `batocera-boot.conf`.
- A PS1 BIOS and one game loaded; **PCSX ReARMed** ran it. 🎉
- **12 of 14 buttons** working through Batocera's built-in `mk_arcade_joystick_rpi` driver.

But two buttons refused to exist: **L2 and R2.** The stock driver's button set is hard-coded and simply doesn't have them. And on a PlayStation console, that's not optional. This became *the* open problem.

> **Detour of the day — pin confusion.** "GPIO 17" is not "physical pin 17." Half a wiring session evaporated because the two rows of the header were being counted upside down. Every DIY GPIO project pays this tax once.

---

## Act II — The camera that pretended to be a Raspberry Pi (July 4)

For one memorable evening, the Pi appeared to live at `192.168.1.38`. It answered pings. It had the right Wi-Fi chip vendor (FN-LINK). Every `ssh root@192.168.1.38` got *Connection refused*, but surely that was a config issue...

It was a **TP-Link Tapo C200 security camera.** Same Wi-Fi module vendor, completely different device. We confirmed it by pinging that IP **with the Pi physically switched off** — still alive. The camera had been impersonating our console the whole time.

**Lesson, carved in stone:** verify a device by MAC address *and* by pulling its power. Never trust a ping and a hostname.

The actual unlock was boring and physical: buying the right **mini-HDMI → HDMI adapter** (not USB-C, not full-size HDMI, not the Nintendo Switch's cable). With a screen attached, the Pi booted perfectly to EmulationStation. It had been working all along — we just couldn't see it.

---

## Act III — The display saga (the three-day one)

Here's where the handheld dream met the SPI display, and the SPI display met reality. Three drivers, in escalating sophistication:

1. **`fbcp-ili9341`** — dead on arrival. Depends on DispmanX / VideoCore (`bcm_host.h`), which is deprecated and gone from modern Raspberry Pi OS and Batocera 43's Wayland/KMS stack. `libraspberrypi-dev` is no longer installable. Abandoned.
2. **`fbtft` (`fb_ili9341`, staging)** — half-worked. Created `/dev/fb1`, but the panel's rigid init (MADCTL/offsets) left the image shifted by a quarter-screen with wrong colors. Deprecated anyway.
3. **`mipi-dbi-spi` (`panel-mipi-dbi`, DRM/KMS)** — the *correct* modern approach. This one **actually worked**: a real DRM display (`card1`), Wayland driving it, custom init firmware generated with `mipi-dbi-cmd`. A genuine, beautiful little screen.

And then we tried to *play a game on it.*

A full 320×240×2 frame is ~150 KB. SPI at 4 MHz pushes ~500 KB/s. That's about **3 fps at full screen** versus the 30–60 games expect. The menus were fine; the moment PS1 emulation kicked in, the screen froze with a quarter-frame offset and gave up. This is not a software bug — it's the **bandwidth of the wire.** No amount of cleverness fixes a physics problem.

> The full SPI setup that worked (for anyone who wants a *slow status display*, not a game screen) is archived in [`firmware/README.md`](../firmware/README.md). It was too good to delete.

**Decision:** drop the tiny screen, output over **HDMI to a real monitor**, and rebrand the project from "PS1 handheld" to **"retro arcade console"** — lean into light retro/arcade titles that the Zero 2 W runs beautifully. Clarity beats stubbornness.

---

## Act IV — A gamepad that actually has 14 buttons (July 6)

With the handheld constraint gone, the L2/R2 problem got solved properly. Instead of fighting the stock driver, we wrote our own:

- **[`gamepad_gpio.py`](../scripts/gamepad_gpio.py)** — reads all 14 GPIO lines with `gpiod` v2 (pull-ups on), debounces in software, and publishes a **virtual gamepad via evdev/uinput**. Full PlayStation layout, L2 and R2 included at last.
- **System combos** so the console never needs the PC again: **Select + L2 = quit game**, **Select + R2 = reboot**, each with a 0.6 s hold so you don't trigger them by accident.
- **[`custom.sh`](../scripts/custom.sh)** launches it at boot — with a `pkill` guard, because two copies of the script grabbing the same GPIO lines throws `Device or resource busy` and puts EmulationStation into a crash loop. (Yes, we found that out the fun way.)

The stock driver was switched off (`controllers.gpio.enabled 0`) so the two wouldn't fight. All the earlier "Select goes right" weirdness? That was the hard-coded driver pinout the entire time.

---

## Act V — Sound, and the ghost sink (July 6)

The **MAX98357A** I2S amp wired up clean, the card showed in `aplay -l`... and made no sound at all. The culprit: PipeWire had routed everything to a **"Dummy Output"** and never built a real sink for the amp. A reboot with the correct `audio.device` set, and the speaker finally spoke. Full details in [03 · Audio](03-audio.md).

---

## Act VI — The case (July 9)

With the electronics done and verified, attention turned to the enclosure: a **laser-cut plywood fight-stick case**, 350 × 200 mm, top tilted 10° for the wrists, finger-jointed, sized to fit a 400 × 400 mm laser bed. The heavy drawing-tablet monitor rides on its own stand so it can't tip the console over. Dimensions and cut notes: [`hardware/case/README.md`](../hardware/case/README.md).

---

## Where it stands

- ✅ Full gamepad: joystick + 6 actions + L1/R1/L2/R2 + Start/Select, mapped and playing.
- ✅ I2S audio working.
- ✅ PC-free exit/reboot combos.
- ✅ Robust autostart (single instance, no GPIO conflicts).
- ✅ System cleaned of all the abandoned SPI-display cruft, saved with `batocera-save-overlay`.
- ⚠️ Emulation: light retro/arcade is buttery; PS1 runs but sits right at the edge of what a Zero 2 W can do.

### Still on the workbench

- Final assembly of electronics into the laser-cut case.
- 3D-printed caps for Start/Select.
- Maybe stereo audio someday (a second MAX98357A — *not* two speakers paralleled on one amp).
