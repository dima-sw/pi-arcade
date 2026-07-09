# Laser-cut case

A simple, sturdy fight-stick enclosure cut from **3 mm plywood/MDF** on a **400 × 400 mm** laser bed.

## Files

| File | Contents |
|---|---|
| [`case-top.lbrn2`](case-top.lbrn2) | The control panel — all the button/joystick holes. |
| [`case-sides-front-back.lbrn2`](case-sides-front-back.lbrn2) | Front, back and side panels. |

Open them in [LightBurn](https://lightburnsoftware.com/). `.lbrn2` is LightBurn's native format.

## Dimensions (decided during design)

- **Footprint:** 350 × 200 mm.
- **Top tilted 10°** for wrist comfort (recommended range 8–12°, 15° max).
- **Front 70 mm** tall, **back 105 mm** tall (external).
- The 10° tilt makes the top panel **203 mm** deep, not 200 (`200 / cos 10°`), and creates a ~35 mm front-to-back height difference.

### Panel cut list (3 mm ply)

| Piece | Size (mm) | Notes |
|---|---|---|
| Top (control panel) | 350 × 203 | all control holes |
| Bottom | 350 × 200 | Pi mounting holes + intake vent grid |
| Front | 350 × 70 | solid |
| Back | 350 × 105 | exhaust vents + cable pass-through |
| Sides ×2 | trapezoid: base 200, front edge 70, back edge 105, top edge 203 | |

All edges use **finger joints**. Everything fits inside 400 × 400 mm — the biggest piece (350 × 203) leaves room for two per pass.

## Hole sizes

| Hole | Diameter | Notes |
|---|---|---|
| Ø24 arcade buttons | **24.0 mm** | 33 mm centre-to-centre spacing |
| 3D-printed button panel hole | **18.0 mm** | Ø22 crown rests on top; 28–30 mm spacing |
| Joystick shaft | **24.0 mm** | dust washer (~Ø40) covers the margin |
| Joystick mounting screws (M4) | **5.0 mm** ×4 | plate spacing nominally 85 × 40 mm — **measure your clone with calipers**, clones drift 1–2 mm. Or cut 5 × 7 mm slots. |
| Pi mounting (M2.5) | **3.0 mm** ×4 | 58 × 23 mm pattern |

### Control-panel layout (from the design notes)

- Joystick centre ~85 mm from the front edge.
- 6× Ø24 buttons in 2 rows × 3 columns, 33 mm spacing both ways, first column ~65 mm from the stick centre.
- PlayStation cross of 4 printed buttons (△ top, ○ right, ✕ bottom, □ left): holes 21 mm from the cross centre (42 mm between opposite buttons).

## Cut tips (learn from our mistakes)

- 🪚 **Kerf test first.** Holes come out **0.1–0.3 mm larger** than drawn. Burn one hole per diameter on a scrap strip before cutting a real panel. Draw nominal sizes (18.0 / 24.0 / 5.0); the kerf gives you the fit.
- 🦷 **Finger-joint slots** are drawn exactly equal to the nominal material thickness — kerf provides the press-fit interference.
- 📐 **Sloped-edge teeth** on the side panels must be drawn **perpendicular to the sloped edge** (i.e. tilted 10° from the base), not vertical.
- ⚠️ **Box generators struggle with tilted-top boxes.** Boxes.py / MakerCase generate the straight box fine but botch the angled sides — expect to edit the side panels by hand in the CAD/Inkscape.
- 🌬️ **Keep ≥ 10 mm** between any hole and the joint teeth — 3 mm ply cracks if you crowd them.
- 🕳️ Don't vent the top (dust, palms) or the front (covered by your hand); vent the back and bottom.

## Ventilation

The Pi Zero 2 W dissipates 1–2 W — natural convection is plenty (low intake, high exhaust):

- **Exhaust** (back, high): two staggered rows of Ø6 mm holes, ~100 mm long, over the Pi.
- **Intake** (bottom, under the Pi): a ~4 × 8 grid of Ø5–6 mm holes.
- **Rubber feet ≥ 8–10 mm** are mandatory — otherwise the bottom holes can't breathe (bonus: anti-slip).

## Monitor stand (optional)

Use a **freestanding HDMI monitor with its own stand** — the simplest, tip-proof option, with none of the screen's weight on the console.

> Avoid mounting a heavy monitor to the case. 3 mm plywood flexes under a few kilos on a lever arm and the whole thing tips. If you *must* integrate a screen mount, extend the legs ≥ 100 mm behind the case (against backward tipping) and double the uprights to 6 mm so they don't flex — but a monitor on its own stand sidesteps all of it.
