# Ascent Lite+ Servo Gimbal 1D

[README на русском](README.ru.md)

3D-printed pan mount for an FPV camera. The Walksnail (Caddx) Ascent Lite+ camera and its VTX turn together on one MG90D
micro servo, so the short coax between them does not flex. The parts print in PETG without supports and go together with
M2 screws and zip ties. It was made for an RC car and needs one servo channel: a stick, a dial or a head tracker.

This is not a stabiliser: the servo simply points the camera where the channel tells it to. Tilt is set by hand.

<img src="https://raw.githubusercontent.com/J2GIS/ascent-lite-plus-servo-gimbal-1d/main/docs/fpv-camera-pan-mount.png" width="800" alt="Walksnail Ascent Lite+ camera and VTX on a 3D-printed pan mount with an MG90D servo: turned left, straight ahead, turned right">

| Folder | What it is for |
|---|---|
| [print](print) | parts to print: STEP and, in [print/stl](print/stl), STL. Open an STL on GitHub and it is shown in 3D |
| [docs](docs) | assembly guide with pictures, screw list and checks: [English](docs/assembly_en.pdf), [Russian](docs/assembly_ru.pdf) |
| [assembly](assembly) | to look at in CAD: the whole mount together with mock-ups of the bought parts |
| [build123d-src](build123d-src) | the model in Python and [build123d](https://github.com/build123d/build123d), every part comes from it |

## Will it fit

| What you have | Does it fit |
|---|---|
| **Ascent Lite+** (Walksnail Ascent HD Lite+ Kit): VTX 23.5 × 23.5 × 8 mm, holes 20 × 20 mm | yes, it was made for this one |
| **Ascent Lite** without the plus: board 30.5 × 30.5 mm, holes 25 × 25 mm | no, that is different hardware |
| **MG90D** servo with the black cross horn | yes, printed and assembled |
| **MG90S** servo | yes by its sizes: in photos the horns are almost the same |
| **SG90** or **EMAX ES08MA** servo | the base fits, the platform needs [a port](#other-servos) |
| a chassis of your own | four M3 holes 30 × 40 mm apart, or [another base plate](#other-vehicles) |

Sizes of the camera, VTX, antenna, servos and horns, each with its source, live in a separate knowledge base,
[3d-design-skills](https://github.com/J2GIS/3d-design-skills), together with STEP and STL mock-ups:
[camera, VTX and antenna](https://github.com/J2GIS/3d-design-skills#walksnail-ascent-lite-dimensions-camera-vtx-antenna),
[servos](https://github.com/J2GIS/3d-design-skills#servo-dimensions-mg90d-mg90s-sg90-es08ma) and
[horns](https://github.com/J2GIS/3d-design-skills#servo-horn-dimensions-mg90d-mg90s-sg90-es08ma). Only copies of the numbers are
kept here, in [build123d-src/sizes](build123d-src/sizes).

## What to print

Three parts, already turned the way they lie on the bed:

| File in [print](print) | [STL](print/stl) | What it is |
|---|---|---|
| `pan_platform_mg90d_cross.step` | [3D&nbsp;view](print/stl/pan_platform_mg90d_cross.stl) | platform that carries the VTX, with a pocket for the black MG90D cross horn |
| `camera_yoke.step` | [3D&nbsp;view](print/stl/camera_yoke.stl) | camera yoke, the same for every servo |
| `pan_base_rc_car.step` | [3D&nbsp;view](print/stl/pan_base_rc_car.stl) | base for the servo, held by four M3 screws 30 × 40 mm apart |

PETG, 0.2 mm layers, 3 walls, 15 % infill, supports off. Print the platform apart from the other two parts, or
[its back may come out brittle](#the-back-of-the-platform-is-brittle). On a Bambu Lab A1 with a 0.4 mm nozzle the platform takes
50 minutes and 5 g of plastic, the yoke and the base together 42 minutes and 10 g.

Next to them:

- **`pan_platform_mg90d_double.step`**: platform for the two-arm MG90D horn, print it instead of the cross one. The guide is
  written for the cross horn, only the horn screws differ: M2×6 in the last holes of the arms, M2×4 in the third ones from
  the hub.
- **[`test`](print/test)**: test pieces of the pocket for both horns, 1.5–2 g each, to check the fit before the platform.

## What else you need

The Ascent Lite+ kit, an MG90D with the screws from its bag, and:

- two M2×6 screws and one more M2×4 for the horn, four M3 for the chassis. By the Caddx manual the VTX kit has four M2×4
  and four M2×6;
- 63 mm of 1.75 mm filament for the antenna, PETG or ABS;
- three 2.5 mm zip ties;
- a 2.1 or 2.2 mm drill bit to widen three holes in the horn.

## Common problems and what worked here

### The coax twists when the camera pans

Put the VTX on the turning part, next to the camera. Here both sit on one platform, so the stock 55 mm coax does not move at
all. Only four soft wires, power and UART, go down to the chassis, and a loop of about 5 cm is enough for them.

### The VTX overheats on the bench or in a slow car

Without airflow ours overheated in about 5 minutes. The platform leaves the bottom of the VTX open, and its side walls flare
out to the front and lead the oncoming air behind it. If the car stands or crawls for long, a 25 × 25 mm fan with 20 mm
between the holes goes on the back, on the same two screws as the VTX, only longer: M2×12 for a 6 mm fan, M2×14 for 7 mm.
The fan has been checked only in the model.

<img src="https://raw.githubusercontent.com/J2GIS/ascent-lite-plus-servo-gimbal-1d/main/docs/vtx-cooling-fan.png" width="360" alt="25 mm fan on the back of the pan mount, blowing at the bottom of the Walksnail Ascent Lite+ VTX">

### The stock M2×4 screws do not reach the VTX thread

Leave 2.0 mm of plastic under the head, 2.1 at most. Through 2.0 mm the stock screws hold, through 4.0 mm they did not reach
the thread. The hole is 2.4 mm without a countersink: the head is 3.6 mm wide and flat underneath. Only two of the four holes
in the VTX are for mounting, on one diagonal. On the other one are the screws that hold its case together.

### Where the bind button is

On the side of the VTX with the V G R T pads. Press the key in the recess: the white dot next to it, which the picture in the
Caddx manual points at, is only a mark. On this mount a thin screwdriver reaches the key through the window in the platform.

### The servo horn is loose or does not go in

The pocket is 0.1 mm wider than the horn on each side, and small ribs near the tips are crushed as the horn goes in. Printed
in PETG with a 0.4 mm nozzle, it clicks in and has no play. Printers differ, so print the [test piece](print/test) first.

<img src="https://raw.githubusercontent.com/J2GIS/ascent-lite-plus-servo-gimbal-1d/main/docs/servo-horn-pocket.png" width="420" alt="MG90D cross servo horn above its pocket in the 3D-printed platform, with M2 screws">

### The back of the platform is brittle

On one bed with the other parts and with supports it came out very brittle. It became strong after three changes, which
have not been tested one by one:

- **The platform is printed apart from the yoke and the base.** Next to them the slicer lays the lower part of the back at
  70–120 mm/s. With only the platform on the bed it slows down to 10–15 mm/s by itself.
- **Supports are off.** The slicer puts them under the crossbar of the back, and they have to be broken out of a thin frame.
  The crossbar prints as a bridge without them.
- **The side walls of the back are deeper: 6 mm instead of 4.** The files already have this. By calculation the layers part
  at a fore-and-aft load 1.6 times higher than before.

### The camera turns only ±45°

That is what an MG90D does on the usual 988–2012 µs. By the model the mount is free for the full ±90°, the rest depends on the
servo and on the pulses your receiver or firmware sends.

### What to hold the antenna with

A piece of 1.75 mm filament. It stands in a printed 1.95 mm hole, and the antenna tube is tied to it with two zip ties. For
another antenna cut another length, there is nothing to print again. PLA will not do, it softens next to a hot VTX.

## Two layouts

The platform is the same, the VTX stands on it in two ways:

| Layout | What is different | Assembly |
|---|---|---|
| antenna at the side | top of the antenna 69 mm above the platform, 63 mm rod | `pan_assembly_mg90d_antenna_side.step` |
| antenna in the centre | VTX turned antenna up, top at 86 mm, 80 mm rod | `pan_assembly_mg90d_antenna_center.step` |

<img src="https://raw.githubusercontent.com/J2GIS/ascent-lite-plus-servo-gimbal-1d/main/docs/antenna-in-the-centre.png" width="300" alt="FPV antenna in the centre of the pan mount, tied to a piece of 1.75 mm filament">

## What has been tested

- **Printed and assembled:** the platform for the cross horn and the yoke. The horn clicks into the pocket, the yoke holds on
  its pegs even without screws, the stock M2×4 reach the VTX thread, the antenna rod goes in all the way. The side walls of
  the back were made deeper later, 6 mm instead of 4: this platform is printed, and its back is strong.
- **Printed, the fit not checked yet:** the platform for the two-arm horn, only its pocket is different, and the base in its
  present width of 36.4 mm. The earlier base, 39 mm, fitted, and the servo holder is the same. The present one has a narrower
  plate and a slot that lets the servo wire down.
- **Only by calculation:** the antenna in the centre with the coax looped under the VTX, the fan, the fit of the other servos,
  the 1.7 mm gap above the servo, the ±90° travel and the room for a USB plug when the antenna is at the side: the left wall
  ends at the edge of the port.

If you print it, [open an issue](https://github.com/J2GIS/ascent-lite-plus-servo-gimbal-1d/issues) and tell what fitted and
what did not, most of all with another servo.

## Other servos

| Servo | Base | Platform |
|---|---|---|
| MG90D | fits | ready |
| MG90S | fits | the same one: in photos the horns are almost the same |
| SG90 | fits | no port |
| EMAX ES08MA | fits | no port |

Only the MG90D has been tried for real, the rest is by the sizes in the knowledge base.

A port is a line in `PORTS` in [build123d-src/params.py](build123d-src/params.py). It adds its own platform and assemblies and
does not change the parts of the other ports.

1. **Sizes.** If the servo is not in [build123d-src/sizes](build123d-src/sizes), add it, the note there says how.
2. **A line in `PORTS`.** For the SG90, for example:
   ```python
   "sg90": dict(horns=("sg90_double",), floor=1.4, inner=False),
   ```
3. **Build and check:** `python build123d-src/pan_mount.py sg90`, then `python build123d-src/check_servo.py servo.sg90`.
4. **Test piece of the pocket:** `python build123d-src/horn_test.py sg90`. Print it before the platform.

Comments in the code and the messages of the scripts are in Russian. If something does not fit, the script says what:

| Message | What it means | What to do |
|---|---|---|
| при повороте тесно платформе и серве | the platform hits the servo when it turns | lower `floor`, the bottom under the horn |
| при повороте тесно винту качалки и серве | a horn screw hits the servo | set `inner=False`, there will be no screws near the axis |
| качалка длиннее плиты | the horn is longer than the platform | add `plate` with the number from the message, it widens the platform under the arms |
| качалка не входит при крайних размерах | the horn does not go in at the limits of its sizes | measure your horn with calipers and correct its record |

By calculation the line above is enough for an SG90 with ordinary sizes, 2.0 mm stay above the servo. The ES08MA needs
`floor=1.2`, `inner=False` and `plate=29.5`, 0.9 mm stay. Neither has been printed yet.

## Other vehicles

The base is a plate for the vehicle plus a servo holder, and the holder is the same for all. There is one plate so far, for
the [esp32-rc-car](https://github.com/J2GIS/esp32-rc-car). Another vehicle needs its own plate function in
[build123d-src/pan_mount.py](build123d-src/pan_mount.py) and a line in `PLATES`: this gives `pan_base_<name>.step`, while
the platform and the yoke stay as they are.

## Rebuilding

The sizes and the code come first here, not the STEP files. The scripts build the printed parts and the mock-ups of the bought
ones from the sizes, and the assembly from them. So do not edit a STEP by hand: the next build writes it again.

Needs Python 3.12 or newer, checked on 3.14.

```
pip install -r requirements.txt
python build123d-src/pan_mount.py     # checks, then parts into print and assemblies into assembly
python build123d-src/check_servo.py   # every servo against the finished STEP, half a minute
python build123d-src/horn_test.py     # test pieces of the pocket into print/test
python docs/source/build.py           # the guide in both languages and the pictures for the README, half a minute
```

A file is written again only if the part has changed, so `git status` shows what to print again. The guide is set in Segoe UI
from Windows. On another system point the `GUIDE_FONTS` variable at a folder with `segoeui.ttf` and `segoeuib.ttf`.

| File | What is inside |
|---|---|
| [build123d-src/params.py](build123d-src/params.py) | the ports and every decision about the printed parts: clearances, thicknesses, layout |
| [build123d-src/pan_mount.py](build123d-src/pan_mount.py) | printed parts and assemblies |
| [build123d-src/reference_parts.py](build123d-src/reference_parts.py) | mock-ups of the bought parts: camera, VTX, servo, horn, screws |
| [build123d-src/sizes](build123d-src/sizes) | sizes of the bought parts, each with its source and spread. Copies from 3d-design-skills |
| [docs/source](docs/source) | what draws the guide |

## Licence

[BSD 3-Clause](LICENSE). The project has nothing to do with Caddx, Walksnail or Tower Pro, the names only say what the parts
fit.
