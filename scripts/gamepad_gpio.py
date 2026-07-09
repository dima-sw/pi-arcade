#!/usr/bin/env python3
# =============================================================================
#  gamepad_gpio.py  -  GPIO buttons -> virtual gamepad for Batocera
# -----------------------------------------------------------------------------
#  A tiny, self-contained "virtual controller" that reads physical arcade
#  buttons + a joystick wired straight to the Raspberry Pi GPIO header and
#  exposes them to the OS as a normal gamepad via uinput.
#
#  Why this exists instead of Batocera's built-in GPIO driver:
#    - The stock `mk_arcade_joystick_rpi` (map=1) has a HARD-CODED pinout and
#      no L2/R2 (only 12 buttons). We want all 14. So we roll our own.
#
#  Stack it was written and verified on:
#    - Raspberry Pi Zero 2 W  (BCM2837, aarch64)
#    - Batocera 43.1  (kernel 6.12, Wayland/labwc/KMS)
#    - Python 3.12  +  python-gpiod v2.x  +  python-evdev  (uinput)
#
#  Wiring model: every button sits between its GPIO and GND. Internal pull-ups
#  are enabled, so "pressed" reads LOW. No external resistors needed.
#
#  Bonus system combos (so you never need the PC again):
#    Select + L2 (hold 0.6s) -> quit the running game  (emukill)
#    Select + R2 (hold 0.6s) -> reboot
# =============================================================================

import time
import subprocess

import gpiod
from gpiod.line import Direction, Bias, Value
from evdev import UInput, ecodes as e, AbsInfo

CHIP = "/dev/gpiochip0"

# --- Button map: GPIO (BCM) -> evdev button code --------------------------- #
BUTTONS = {
    5:  e.BTN_NORTH,   # Triangle
    6:  e.BTN_EAST,    # Circle
    13: e.BTN_SOUTH,   # Cross
    16: e.BTN_WEST,    # Square
    12: e.BTN_TL,      # L1
    20: e.BTN_TR,      # R1
    24: e.BTN_TL2,     # L2
    25: e.BTN_TR2,     # R2
    26: e.BTN_START,   # Start
    23: e.BTN_SELECT,  # Select
}

# --- D-pad / joystick: GPIO (BCM) -> (axis, value) ------------------------- #
DPAD = {
    4:  ("Y", -1),   # Up
    17: ("Y",  1),   # Down
    27: ("X", -1),   # Left
    22: ("X",  1),   # Right
}

# --- System combo config --------------------------------------------------- #
SELECT_PIN = 23
L2_PIN = 24
R2_PIN = 25
COMBO_HOLD = 0.6          # seconds you must hold the combo (avoids fat-fingers)

DEBOUNCE = 0.008          # 8 ms software debounce per line
POLL = 0.01               # ~100 Hz polling loop (kind to the CPU)

ALL = list(BUTTONS.keys()) + list(DPAD.keys())

# --- Create the virtual gamepad -------------------------------------------- #
caps = {
    e.EV_KEY: list(BUTTONS.values()),
    e.EV_ABS: [
        (e.ABS_HAT0X, AbsInfo(0, -1, 1, 0, 0, 0)),
        (e.ABS_HAT0Y, AbsInfo(0, -1, 1, 0, 0, 0)),
    ],
}
ui = UInput(caps, name="dima-adhd-gamepad", vendor=0x1234, product=0x5678)

# --- Grab all GPIO lines as pulled-up inputs ------------------------------- #
settings = gpiod.LineSettings(direction=Direction.INPUT, bias=Bias.PULL_UP)
req = gpiod.request_lines(
    CHIP, consumer="dima-gamepad", config={tuple(ALL): settings}
)

state = {o: False for o in ALL}
last = {o: 0.0 for o in ALL}
prev_x = prev_y = 0
combo_since = {"exit": None, "reboot": None}
combo_done = {"exit": False, "reboot": False}


def is_pressed(v):
    # PULL_UP + button-to-GND => pressed reads INACTIVE (LOW)
    return v == Value.INACTIVE


def run(cmd):
    try:
        subprocess.Popen(cmd, shell=True)
    except Exception:
        pass


try:
    while True:
        now = time.monotonic()
        vals = req.get_values(ALL)
        dirty = False

        # buttons
        for o, v in zip(ALL, vals):
            p = is_pressed(v)
            if p != state[o] and (now - last[o]) >= DEBOUNCE:
                state[o] = p
                last[o] = now
                if o in BUTTONS:
                    ui.write(e.EV_KEY, BUTTONS[o], 1 if p else 0)
                    dirty = True

        # d-pad -> HAT axes
        x = y = 0
        for o, (axis, val) in DPAD.items():
            if state[o]:
                if axis == "X":
                    x = val
                else:
                    y = val
        if x != prev_x:
            ui.write(e.EV_ABS, e.ABS_HAT0X, x); prev_x = x; dirty = True
        if y != prev_y:
            ui.write(e.EV_ABS, e.ABS_HAT0Y, y); prev_y = y; dirty = True

        if dirty:
            ui.syn()

        # system combos
        sel = state[SELECT_PIN]
        if sel and state[L2_PIN]:
            if combo_since["exit"] is None:
                combo_since["exit"] = now
            elif not combo_done["exit"] and (now - combo_since["exit"]) >= COMBO_HOLD:
                combo_done["exit"] = True
                run("batocera-es-swissknife --emukill")
        else:
            combo_since["exit"] = None
            combo_done["exit"] = False

        if sel and state[R2_PIN]:
            if combo_since["reboot"] is None:
                combo_since["reboot"] = now
            elif not combo_done["reboot"] and (now - combo_since["reboot"]) >= COMBO_HOLD:
                combo_done["reboot"] = True
                run("reboot")
        else:
            combo_since["reboot"] = None
            combo_done["reboot"] = False

        time.sleep(POLL)

except KeyboardInterrupt:
    pass
finally:
    ui.close()
    req.release()
