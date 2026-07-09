# 02 · Software setup

From a blank microSD to a controller you can play with. Tested on **Batocera 43.1** (kernel 6.12, aarch64, Wayland/labwc).

---

## Step 1 — Flash Batocera

1. Download the **Raspberry Pi Zero 2** image from [batocera.org/download](https://batocera.org/download) (internal name `rpizero2`). **Not** "Raspberry Pi 0 W/WH" — that's the *first-gen* Zero. It's a `.img.gz` file.
2. Flash with **Raspberry Pi Imager**:
   - *Choose OS* → scroll to the bottom → **Use custom** → pick the `.img.gz`.
   - **Do not** apply the "OS customization settings." Those are for Raspberry Pi OS and will break Batocera.
3. If your USB card reader throws a **Code 43** error, it's the reader, not the card — use the laptop's built-in SD slot with a full-size adapter instead.

> After flashing, Windows only sees the small **BATOCERA** (FAT) partition. The big **SHARE/userdata** partition is ext4 and invisible to Windows. That's correct. Don't format anything.
>
> If the BATOCERA partition doesn't get a drive letter: *Disk Management* (`Win+X`) → right-click the partition → **Change Drive Letter and Paths** → **Add**.

---

## Step 2 — Wi-Fi (headless)

Edit **`batocera-boot.conf`** on the BATOCERA partition and add:

```ini
wifi.enable=1
wifi.ssid=YourNetwork
wifi.key=YourPassword
```

One key per line, no quotes, no spaces around `=`. Remember: **2.4 GHz only**. Turn on "file name extensions" in Explorer so you don't accidentally save it as `.conf.txt`.

Need your saved Wi-Fi password from Windows? In `cmd`:
```cmd
netsh wlan show profile name="YourNetwork" key=clear
```
(look for "Key Content").

---

## Step 3 — First boot & SSH

1. Plug in the mini-HDMI adapter, a monitor, and power. Batocera boots to EmulationStation.
   - It shows only systems that have at least one game. A lone **Commodore 64 (games: 1)** is Batocera's built-in demo, not an error.
2. Find the Pi's IP (router client list, or the extender's client list), then:
   ```bash
   ssh root@batocera        # or ssh root@<IP>   — password: linux
   ```
   > ⚠️ Verify you're actually talking to the Pi and not some other device on the network. See the [build log](04-build-log.md) for the evening we spent SSHing into a security camera. Confirm by MAC address *and* by physically powering the Pi off.

---

## Step 4 — Disable the built-in GPIO driver

We use our own Python gamepad, so the stock driver must be off (or the two will fight over the pins):

```bash
batocera-settings-set controllers.gpio.enabled 0
```

---

## Step 5 — Install the gamepad script

Copy both files onto the Pi. Easiest is the network share: open `\\batocera` in Windows **File Explorer** (not a browser), user `root` / pass `linux`.

Target locations:
```
/userdata/system/scripts/gamepad_gpio.py
/userdata/system/custom.sh
```

Then make the boot hook executable and restart:
```bash
chmod +x /userdata/system/custom.sh
reboot
```

`custom.sh` launches the script on every boot; the script logs to `/userdata/system/logs/gamepad.log` if you need to debug it.

---

## Step 6 — Map the controller in EmulationStation

1. *Main Menu → Controller & Bluetooth Settings → Configure a Controller.*
2. Press each physical button when prompted:
   - **South → Cross ✕ · East → Circle ○ · North → Triangle △ · West → Square □**
   - Select → Select · Start → Start *(careful not to hit L1 here — a classic mix-up)*
   - L1 / R1 / L2 / R2 → the respective buttons
   - **Hotkey → Select** (enables the exit combos)
   - Analog sticks / L3 / R3 → hold any button to skip them
3. Assign the controller to **Player 1**.

If a previous mapping is haunted, reset it:
```bash
mv /userdata/system/configs/emulationstation/es_input.cfg{,.bak}
batocera-es-swissknife --restart
```

---

## Step 7 — BIOS & games

**PS1 BIOS** go straight into the root of `share/bios/` (no subfolder), lowercase, exact names:
```
share/bios/scph5501.bin   (US)
share/bios/scph5502.bin   (EU)
share/bios/scph1001.bin
```
Verify: *Menu → System Settings → BIOS Check* (green = good).

**Games** go in `share/roms/psx/` (the folder is `psx`, not `ps1`). Prefer **`.chd`** (compressed, handles multi-disc). Then *Menu → Game Settings → Update Gamelists*.

Recommended PS1 core for the Zero 2 W: **PCSX ReARMed** (light, ARM-optimized). Avoid Beetle PSX HW — too heavy for this chip.

> Legal reminder: dump BIOS and games from hardware you own. This repo ships neither.

---

## Step 8 — Audio

The MAX98357A gets its own page: **[03 · Audio →](03-audio.md)**.

---

## Handy commands

```bash
batocera-es-swissknife --emukill     # cleanly quit a running game
batocera-es-swissknife --restart     # restart EmulationStation
batocera-save-overlay                # persist changes to config.txt etc.
vcgencmd get_throttled               # 0x0 = power is fine
vcgencmd measure_temp                # temperature
cat /userdata/system/logs/gamepad.log  # gamepad script log
```
