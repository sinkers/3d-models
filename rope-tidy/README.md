# Rope tidy (boat)

A compact double rope tidy for a boat bulkhead: two small loops of shock (VB) cord hold two coiled ropes, one stored
behind the other. One screw holds it to the bulkhead. It's 34 wide × 50 tall × 16 deep mm and prints in about an
hour.

![Rope tidy v4.2 views](views/rope_tidy_v4.png)

## How it works

- Each loop is a length of VB cord (about 3.5 mm) through a pair of front-to-back holes. A stopper knot on each end
  sits in one large pocket in the back face, trapped against the bulkhead, so nothing can pull through.
- **Back rope:** the upper, wider pair of holes. **Front rope:** the lower, narrower pair.
- To stow a rope, take the cord legs down round the coil, lift the bight back up, and hook it over the top of the
  body into the channel.
- The channel runs round the top and down both sides on the back edge, with the bulkhead as its back wall.
  - A lip on its outer edge leaves a 3 mm gap, narrower than the cord, so the cord snaps in past the lip and can't
    slip back out.
  - The lip tapers away down the sides, so the cord doesn't chafe where it leaves the channel.
- Fixing: one screw on the centreline in the top bulb, counterbored from the front (sized for #8 / M4; set
  `SCREW_D` for yours).

## Files

| File | What |
|---|---|
| `rope_tidy.py` | FreeCAD script (v4.2). All dimensions are parameters at the top. `freecadcmd rope_tidy.py` rebuilds `out/rope_tidy.step` and `.stl` |
| `out/rope_tidy.step`, `out/rope_tidy.stl` | The model. The STL is in print orientation |
| `out/rope_tidy-PETG.3mf`, `-PLA.3mf` | Sliced for an Elegoo Neptune 3 Pro (open in OrcaSlicer) |
| `out/rope_tidy_x6-PETG.3mf` | A plate of six |
| `rope_tidy_v1_large.py`, `rope_tidy_v3_rebate.py` | Earlier designs, kept for reference |
| `views/render.py` | Makes the preview image above |

## Printing

- Print it **front face down**: the lip and the knot pocket then need no supports. The front edge is chamfered so it
  sits cleanly on the bed.
- **PETG** for outdoor use (UV and heat): 4 walls, 30% infill, about **1 h 10 min and 12 g** each, or 6 h 33 min for
  a plate of six.
- Re-slice for your printer with `python3 slice.py PETG` (uses `../tools/orca.py`), or open a `.3mf` in OrcaSlicer.

## History

- **v4.2:** lip gap 3.0 mm (was 2.5), so the cord goes in more easily.
- **v4.1:** lip mainly at the top, tapering out down the sides, so the cord doesn't chafe at the channel ends.
- **v4:** square channel wall plus a hooking lip (v3's 45° slope let the cord ride out); the channel runs further
  down the sides; much bigger knot space (one 7 mm deep pocket for all four knots); longer body.
- **v2/v3:** cord holes 5.1 mm (were 3.6 mm, too tight for the cord).
