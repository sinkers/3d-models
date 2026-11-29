# Jetson Nano (B01) case: wall or DIN-rail mount

Three parts, all print flat with no supports. Sliced for the Neptune 3 Pro 0.4, Elegoo PLA, 0.2 mm, 4 walls, 25 % gyroid.

| Part | Size | Time | Filament |
|---|---|---|---|
| `base` | 124 x 88 x 48.6 mm | 6 h 45 m | 68.5 g |
| `lid` (prints top-down) | 124 x 88 x 24.5 mm | 2 h 31 m | 31.7 g |
| `din_clip` | 84 x 53 x 8.5 mm | 1 h 11 m | 14.4 g |
| all three on one plate (`out/nano-case-all-PLA.gcode`) | | 10 h 27 m | 114 g |

## Board fit
Carrier holes come from NVIDIA's P3449 PCB drawing: 4 x n2.75, 86 x 58 mm, 4 mm in from the left/right edges and
17 mm in from the port edge. Not verified on a real board: the heatsink height (allowed ~26 mm plus a 40 x 10 fan
under the lid, 37 mm headroom above the board) and the exact port positions (the front notch is open across the
whole port row, so the order doesn't matter). The back notch is the microSD access.

## Hardware (all M2.5: one insert size, one screw size)
Inserts: M2.5 heat-set inserts with a 4 mm OD (they fit a Ø3.6 mm hole). All insert holes are Ø3.6 x 6.
- Board: 4 inserts in the standoffs + 4 x M2.5 x 6
- Lid: 4 inserts in the corner columns + 4 x M2.5 x 8 (lid holes Ø2.9)
- DIN clip: 2 inserts in the floor bosses (put in from underneath) + 2 x M2.5 x 8, heads in the clip's Ø5.5 counterbores
  (the floor has 4 bosses so the clip can turn 90°; only insert the pair you use)
- Optional 40 x 10 mm 5 V fan under the lid: 4 x M2.5 x 16 + nuts (32 mm pattern, Ø2.9 holes)
- Wall: 2 pan-head wood/wall screws in the keyholes, 76 mm apart (no inserts)

## Mounting
- **Wall:** two keyholes 76 mm apart in the floor (8.5 mm head hole, 4.2 mm slot). Pan-head screws left ~3.5 mm proud.
  Ports point down, which also makes the case a chimney: in through the port notch, out through the back notch and lid.
- **DIN rail (TS35):** the floor has 4 inserts in a cross. Use the (±30, 0) pair for the rail along the long side
  (ports down) or the (0, ±30) pair to turn the clip 90°. Hook at the top, push the bottom in until both jaws click.
  To remove, lever each pull tab outward with a flat screwdriver in its slot.

## Same clip for the Pi DIN mount
The clip has a second hole pair at ±18 mm, which matches the `din-pi-mount` pi_plate. Fit it in place of the old clip:
2 x M2.5 x 8 from the rail side (heads in the counterbores), through the plate's 3.4 mm holes, nuts on the Pi side
under the board (6 mm of room). Hook towards the top (away from the Pi's USB/Ethernet end). No inserts needed.
`out/din_clip-PLA.gcode` prints just the clip (1 h 13 m, 15 g). It takes 84 mm of rail (the old clip took 56 mm).

## Why the clip is stronger than the Pi one
The Pi clip's latch was a single 1.0 x 3 mm beam held at both ends (~1.6 % bend in PLA). This one has two
independent arms, each 2.5 x 4 mm and 32 mm long, held at one end only. Each bends about 0.8 % to clip on and has
about 4 N of spring. The fixed hook is a 4.5 mm wall with a 3.2 mm lip across the full 84 mm width, on a 4 mm base.

## PLA caveat
PLA starts to soften at about 55 °C. In open air or with the fan it's fine. In a closed cabinet with the Nano at full
load, print it in PETG instead (re-slice with the PETG profile).

## Change it
`freecadcmd nano_case.py` rebuilds everything: parameters at the top, STEP/STL in print orientation, an assembly
`out/nano-case.FCStd`, and interference checks. `python3 slice.py [PLA|PETG]` re-slices (OrcaSlicer CLI, via `../tools/orca.py`).
