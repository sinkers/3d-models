# DIN-rail mount for Raspberry Pi 3/4/5

> **Newer clip:** the universal DIN clip in [`../jetson-nano-case`](../jetson-nano-case) (`din_clip`) also fits this
> plate (its ±18 mm holes) with M2.5 screws and nuts, no inserts, and its latch is much stronger than the clip below.

Two parts, both print flat, no supports. PETG (the latch beam flexes ~2 %; PLA may crack).
Sliced for the Neptune 3 Pro 0.4 nozzle, Elegoo PETG, 0.2 mm, 4 walls, 30 % gyroid:

| Part | Size | Time | Filament | Files |
|---|---|---|---|---|
| `pi_plate` | 62 x 102 x 9 mm | 1 h 12 m | 14.4 g | `out/pi_plate.stl`, `.step`, `-PETG.3mf`, `-PETG.gcode` |
| `din_clip` | 56 x 49 x 8 mm | 40 m | 8.0 g | `out/din_clip.stl`, `.step`, `-PETG.3mf`, `-PETG.gcode` |

## Hardware per Pi
- 4 x M2.5 heat-set inserts (into the standoffs, Ø3.5 x 6 holes) + 4 x M2.5 x 6 screws for the Pi
- 2 x M3 heat-set inserts (into the clip bosses, from the rail side, Ø4.0 x 5) + 2 x M3 x 10 screws from the Pi side

## How it goes together
Pi portrait, USB/Ethernet end down; cable-tie bar with 4 slots under the ports. The clip screws to the back of the plate:
fixed hook at the top, spring latch at the bottom. Hook the top over the rail, push the bottom in until it clicks.
To remove: flat screwdriver in the slot in the bottom tab, lever down, tilt off.
Each mount takes 62 mm of rail (3.5 DIN modules).

## Change it
`freecadcmd din_pi_mount.py` rebuilds everything (parameters at the top: hole pattern, insert sizes, rail clearance,
latch beam). `python3 slice.py [PETG|PLA]` re-slices (OrcaSlicer CLI, via `../tools/orca.py`).
Hole sizes come from printed hole-gauge tests. Rail: TS35 x 7.5 (1 mm flange).

## PLA variant (printed 2026-11-28)
`MOUNT_MATERIAL=PLA freecadcmd din_pi_mount.py` -> `out/pla/`: latch beam 1.0 mm (was 1.2) and lip overlap 2.0 mm (was 2.25),
so the beam bends ~1.6 % instead of ~2.2 %. Sliced both parts on one plate with Elegoo PLA (210 / 60 C): 1 h 50 m, 22 g.
PLA softens around 55-60 C: fine in an open rack, marginal in a closed cabinet with warm Pis. Reprint in PETG for that.
