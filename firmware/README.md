# Archived: the SPI display experiment

> **This is not part of the working build.** It's kept for reference because it took three days and *did* eventually work — just not fast enough to play games on. If you want a small, low-refresh **status display** (not a game screen), this is a real, modern, working recipe. If you want to game, use HDMI. See [the build log](../docs/04-build-log.md) for the full saga.

## Why it was abandoned

A tiny ILI9341 SPI panel over SPI at ~4 MHz pushes roughly **500 KB/s**. A full 320×240×16-bit frame is ~150 KB, so you get about **3 fps** at full screen — versus the 30–60 fps games need. Menus were fine; PS1 emulation froze the panel. This is a **bandwidth-of-the-wire** limit, not a software bug. No STL, driver, or overclock fixes it.

## What actually worked: `mipi-dbi-spi` (DRM/KMS)

The correct modern approach on Batocera 43 / Wayland. It creates a real DRM display (`card1`) that Wayland can use — no deprecated DispmanX (`fbcp`) and no rigid `fbtft` geometry.

### `/boot/config.txt`

```ini
dtparam=spi=on
dtoverlay=mipi-dbi-spi,spi0-0,speed=32000000
dtparam=compatible=ili9341bat\0panel-mipi-dbi-spi
dtparam=write-only,cpha,cpol
dtparam=width=320,height=240
dtparam=reset-gpio=25,dc-gpio=24
```

Firmware blob goes in `/lib/firmware/ili9341bat.bin`.

### Generating the init firmware

Using `mipi-dbi-cmd` from [github.com/notro/panel-mipi-dbi](https://github.com/notro/panel-mipi-dbi):

```bash
python3 mipi-dbi-cmd ili9341bat.bin init.txt
```

`init.txt` (ILI9341, landscape 320×240, MADCTL 0xA0, no colour inversion):

```
command 0x11
delay 120
command 0x26 0x04
command 0x3A 0x05
delay 20
command 0x36 0xA0
command 0xBA 0x04
command 0x13
delay 10
command 0xB1 0x06 0x01 0x01
command 0x29
delay 20
```

## Hard-won lessons

- **Name collision:** using `compatible=ili9341` made the old `fb_ili9341` (fbtft) grab the panel before the mipi driver. Renaming to **`ili9341bat`** (a name fbtft doesn't recognise) fixed it.
- **`dtparam=spi=on` is required** for the overlay to attach at all.
- **`/lib/firmware` is volatile on Batocera** — it resets on reboot. Keep the `.bin` in `/userdata` (persistent) and copy it into place via `custom.sh` at boot, then re-probe:
  ```bash
  rmmod panel_mipi_dbi; modprobe panel-mipi-dbi
  ```

## Removing it cleanly (what the final system did)

```bash
mount -o remount,rw /boot
sed -i '/mipi-dbi-spi/d; /compatible=ili9341/d; /write-only,cpha,cpol/d; /width=320,height=240/d; /reset-gpio=25,dc-gpio=24/d' /boot/config.txt
sed -i '/^dtparam=spi=on/d' /boot/config.txt
rm -f /lib/firmware/ili9341bat.bin /lib/firmware/updates/ili9341bat.bin /userdata/system/ili9341bat.bin
rm -f /etc/modprobe.d/blacklist-fbtft.conf
batocera-save-overlay
```

Removing the SPI overlay also frees **GPIO 8, 10, 11, 24, 25** — which is exactly why L2/R2 in the final build can live on GPIO 24/25.
