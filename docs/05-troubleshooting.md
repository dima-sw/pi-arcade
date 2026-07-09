# 05 · Troubleshooting

Symptom → cause → fix. These are all real problems from the build, not hypotheticals.

## Input

| Symptom | Cause | Fix |
|---|---|---|
| "Select goes right," buttons all scrambled | Batocera's built-in `mk_arcade` driver has a fixed pinout that doesn't match your wiring | Disable it (`batocera-settings-set controllers.gpio.enabled 0`) and use [`gamepad_gpio.py`](../scripts/gamepad_gpio.py) |
| Only 2–3 buttons register | Known `mk_arcade` bug on Batocera 41–43 | Same fix — the custom script |
| No L2/R2 | Stock driver only has 12 buttons | Custom script (has all 14) |
| Events only fire when you press "one specific button + another" | GND wire landed on a real GPIO pin instead of a ground pin | Move the ground wire to an actual GND pin (6, 9, 14, 20, 25, 30, 34, 39) |
| Every pin seems wrong | The two header rows were counted upside down / "GPIO n" confused with "physical pin n" | Re-check against the [pin map](../hardware/wiring/README.md); pin 1 has the square pad |
| EmulationStation boot-loops after adding autostart | Two copies of the script fighting over the GPIO lines (`Device or resource busy`) | The `pkill` line in [`custom.sh`](../scripts/custom.sh) prevents this — make sure it's there |
| Can't exit a game / game stays running | Wrong mapping (e.g. L1 mapped as Start) + emulator left hanging | Reset `es_input.cfg`, remap, use `Select + L2` (emukill) |

## Audio

| Symptom | Cause | Fix |
|---|---|---|
| Card in `aplay -l` but silent | PipeWire routed to "Dummy Output" | Reboot with `audio.device=sndrpihifiberry` set; check `wpctl status` |
| No volume slider works | MAX98357A has no ALSA mixer | Normal — volume is software-side upstream |
| `aplay` says "Invalid argument" | PipeWire owns the card | Test with `pw-play` / `paplay` instead |

## Display (only relevant if you attempt the archived SPI screen)

| Symptom | Cause | Fix |
|---|---|---|
| `fbcp` won't compile (`bcm_host.h` missing) | DispmanX deprecated on modern OSes | Don't use fbcp; use `mipi-dbi-spi` (DRM) |
| Image shifted a quarter-screen | `fbtft`'s rigid geometry | Switch to `mipi-dbi-spi` |
| `fb_ili9341` hijacks the panel | `compatible=ili9341` name collision with old fbtft | Rename the compatible to `ili9341bat` |
| Firmware `.bin` vanishes after reboot | `/lib/firmware` is volatile on Batocera | Keep it in `/userdata` and copy it back via `custom.sh` |
| Screen freezes during PS1 | SPI bandwidth can't push full frames (~3 fps) | This is physics. Use HDMI. |

## Network / access

| Symptom | Cause | Fix |
|---|---|---|
| SSH refused at the "Pi's" IP | You're talking to a *different* device (a camera, in our case) | Verify by MAC **and** by powering the Pi off — if it still pings, it's not the Pi |
| microSD card reader shows Code 43 | Faulty USB adapter | Use the laptop's built-in SD slot |
| Windows won't open the SD after flashing | ext4 partition, unreadable by Windows | Normal — don't format. Only the small FAT BATOCERA partition is visible |

## Command cheat-sheet

```bash
# --- game / ES control ---
batocera-es-swissknife --emukill      # cleanly kill the running game
batocera-es-swissknife --restart      # restart EmulationStation
batocera-es-swissknife --espid        # 0 = ES not running
reboot

# --- persistence & health ---
batocera-save-overlay                 # persist /boot changes across reboots
vcgencmd get_throttled                # 0x0 = power OK (no undervoltage)
vcgencmd measure_temp                 # temperature
mount -o remount,rw /boot             # make /boot writable

# --- GPIO diagnostics (libgpiod v1 CLI) ---
gpiomon gpiochip0 4 17 27 22 25 24 23 18 10 9 15 14   # watch edges live
gpioget gpiochip0 4                                    # read one line
jstest /dev/input/js0                                  # test the joystick device

# --- logs ---
cat /userdata/system/logs/gamepad.log                  # gamepad script
tail -30 /userdata/system/logs/es_launch_stderr.log    # ES crashes
```

> `gpiomon` prints an initial edge per line on startup (the resting state) — ignore that first one.
