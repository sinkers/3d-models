# 3D models

Parametric, printable models for the workshop and bench: mounts, cases and cable management. Each folder has a
FreeCAD Python script (`freecadcmd <script>.py` rebuilds STEP/STL), the exported files in `out/`, and a README with
the hardware and print notes.

| Folder | What | Mounting |
|---|---|---|
| [`jetson-nano-case`](jetson-nano-case) | Case for the Jetson Nano Developer Kit (B01): base, lid with 40 mm fan option, universal DIN clip | Wall keyholes or DIN rail; all M2.5 |
| [`din-pi-mount`](din-pi-mount) | DIN-rail plate for Raspberry Pi 3/4/5 | DIN rail (TS35) |
| [`esp32-mounts`](esp32-mounts) | Snap-in panel cradles for ESP32-S3 devkits and small modules | Screws to a panel |
| [`cable-mounts`](cable-mounts) | Screw-down mount for a 12 mm velcro strap | Self-tapping screw |
| [`rope-tidy`](rope-tidy) | Compact double rope tidy for a boat: two shock-cord loops, knots trapped behind, cord snaps into a lipped channel | One screw (#8 / M4) |

## Printing
Sliced with the OrcaSlicer CLI for an Elegoo Neptune 3 Pro (0.4 mm nozzle). The `.3mf` files keep the slicer
settings; G-code isn't committed, so run each project's `slice.py` (or open the `.3mf` in Orca) to get it for your
printer. `tools/orca.py` holds the shared slicing helper: change `MACHINE`, `PROCESS` and `FILAMENT` there for
another printer.

## Requirements
- FreeCAD 1.x (`freecadcmd` for the scripts)
- OrcaSlicer, for `slice.py` only

## Licence
MIT, see [LICENSE](LICENSE).
