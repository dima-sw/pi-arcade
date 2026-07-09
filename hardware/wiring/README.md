# Wiring reference

The complete GPIO map as a standalone, printable page. Tape it to the wall next to your soldering iron.

**Golden rule:** every button sits between its **GPIO** and **GND**. Internal pull-ups are on, so *pressed = LOW*. No external resistors.

> ⚠️ **BCM number ≠ physical pin number.** "GPIO 17" lives at physical **pin 11**. Always use the physical-pin column when counting on the board. Pin 1 is the one with the **square** solder pad; numbering zig-zags (odd pins 1,3,5… on one row, even 2,4,6… on the other).

## Buttons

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

## Joystick (D-pad)

| Direction | BCM | Physical pin |
|---|:--:|:--:|
| Up | 4 | 7 |
| Down | 17 | 11 |
| Left | 27 | 13 |
| Right | 22 | 15 |
| Common | GND | pin 39 |

## Audio — MAX98357A (I2S, non-negotiable pins)

| Amp pin | BCM | Physical pin |
|---|:--:|:--:|
| VIN | — | 5V (pin 2) |
| GND | — | GND (pin 9) |
| BCLK | 18 | 12 |
| LRC | 19 | 35 |
| DIN | 21 | 40 |

## Ground strategy

Use a **daisy chain**: a single wire linking all the button COM tabs + the joystick common + the speaker GND, then land 1–2 ends on the Pi's GND pins.

**Pi GND pins:** 6, 9, 14, 20, 25, 30, 34, 39.

## Reserved pins — do not use for buttons

- **I2S audio:** GPIO 18, 19, 21 (pins 12, 35, 40)
- **SPI0** (if you ever add a screen): GPIO 8, 10, 11, 24, 25

The button map above was designed around these deliberately. If you free up the SPI pins (no screen), GPIO 24/25 are reused here for L2/R2.

## The physical header at a glance

Left label = what's wired here in this build; blank = unused/power.

```
                     ┌───┬───┐
              3V3  ──┤ 1 │ 2 ├──  5V
            GPIO2  ──┤ 3 │ 4 ├──  5V
            GPIO3  ──┤ 5 │ 6 ├──  GND
   UP       GPIO4  ──┤ 7 │ 8 ├──  GPIO14
              GND  ──┤ 9 │10 ├──  GPIO15
   DOWN     GPIO17 ──┤11 │12 ├──  GPIO18   BCLK  (audio)
   LEFT     GPIO27 ──┤13 │14 ├──  GND
   RIGHT    GPIO22 ──┤15 │16 ├──  GPIO23   SELECT
              3V3  ──┤17 │18 ├──  GPIO24   L2
            GPIO10 ──┤19 │20 ├──  GND
            GPIO9  ──┤21 │22 ├──  GPIO25   R2
            GPIO11 ──┤23 │24 ├──  GPIO8
              GND  ──┤25 │26 ├──  GPIO7
            GPIO0  ──┤27 │28 ├──  GPIO1
   TRIANGLE GPIO5  ──┤29 │30 ├──  GND
   CIRCLE   GPIO6  ──┤31 │32 ├──  GPIO12   L1
   CROSS    GPIO13 ──┤33 │34 ├──  GND
LRC (audio) GPIO19 ──┤35 │36 ├──  GPIO16   SQUARE
   START    GPIO26 ──┤37 │38 ├──  GPIO20   R1
              GND  ──┤39 │40 ├──  GPIO21   DIN   (audio)
                     └───┴───┘
```
