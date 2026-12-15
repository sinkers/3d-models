"""SUPERSEDED (v3, 45 deg back-edge rebate; cord slipped out, knot recesses too small). Compact double rope tidy for a boat (v2), after the Barton rope tidy: two small VB-cord loops hold two ropes,
one stored behind the other.

Each loop is a length of 2-3 mm VB cord through a pair of front-to-back holes, with a stopper knot on each end sitting
in a recess in the back face, trapped against the bulkhead. Back rope: the outer pair either side of the screw.
Front rope: the inner pair below the screw (its two knots share one slot). The legs come out of the front,
go down round the coiled rope, and the bight is lifted back up and hooked over the top of the body.

Instead of two full channels over the top, there is ONE rebate round the top on the BACK edge: the bulkhead forms its
back wall, so the cord is held half by the part and half by the wall. The rebate's front wall is a 45 degree slope,
which pulls the cord into the corner against the bulkhead under load and prints without supports (back face down).
Hook the back rope's loop (outer holes) first so its coil hangs against the bulkhead, then the front rope's loop
(lower holes) over it.

One screw (the existing hole on the boat) on the centreline in the top bulb, counterbored from the front.
Run:  freecadcmd rope_tidy.py  ->  out/rope_tidy_v3_rebate.step / .stl
"""
import math
import os
import Part
import Mesh
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# body outline (x across, z up), extruded out from the bulkhead along y
TOP_Z, TOP_R = 19.8, 16.0          # top bulb: screw and the back rope's holes, either side of it
BOT_Z, BOT_R = 10.5, 10.5          # bottom bulb: the front rope's holes
DEPTH = 14.0
FRONT_R, BACK_R = 4.0, 0.6
# rebate round the top on the back edge (bulkhead is its back wall)
REB_FLOOR_Y, REB_D = 3.6, 5.5      # flat floor width from the bulkhead, depth in from the outline; then 45 deg out
REB_LOW_Z = TOP_Z + 6.0            # rebate runs over the top arc (~135 deg), stopping clear of the upper knot recesses
# cord anchors: pairs of front-to-back holes with knot recesses in the back face
CORD_HOLE = 5.1                    # was 3.6: too tight for the VB cord on the test print (+1.5, Andrew 2026-12-03)
KNOT_D, KNOT_DEPTH = 9.0, 5.0      # figure-8 stopper in 3 mm cord is ~8-9 mm across
UPPER = (9.0, TOP_Z)               # back rope: holes either side of the screw, a round knot recess each
LOWER = (4.0, BOT_Z)               # front rope: holes below the screw, both knots in one slot recess
# screw (match the hole already in the boat: #8 / M4 by default)
SCREW_D, CBORE_D, SCREW_SEAT = 4.6, 9.0, 5.0  # clearance, head counterbore, material left under the head


def outline_wire(grow=0.0, y=0.0):
    """Teardrop: convex hull of the two circles, in the x-z plane at height y."""
    r1, r2 = TOP_R + grow, BOT_R + grow
    a = math.asin((r1 - r2) / (TOP_Z - BOT_Z))
    p = lambda cz, r, ang: V(r * math.cos(ang), y, cz + r * math.sin(ang))
    tr1, tr2 = p(TOP_Z, r1, -a), p(BOT_Z, r2, -a)
    tl1, tl2 = p(TOP_Z, r1, math.pi + a), p(BOT_Z, r2, math.pi + a)
    top_arc = Part.Arc(tr1, p(TOP_Z, r1, math.pi / 2), tl1).toShape()
    bot_arc = Part.Arc(tl2, p(BOT_Z, r2, -math.pi / 2), tr2).toShape()
    return Part.Wire([top_arc, Part.LineSegment(tl1, tl2).toShape(), bot_arc, Part.LineSegment(tr2, tr1).toShape()])


def prism(grow, y0, y1):
    return Part.Face(outline_wire(grow, y0)).extrude(V(0, y1 - y0, 0))


def body():
    b = prism(0, 0, DEPTH)
    b = b.makeFillet(FRONT_R, [e for e in b.Edges if abs(e.BoundBox.YMin - DEPTH) < 1e-6 and abs(e.BoundBox.YMax - DEPTH) < 1e-6])
    return b.makeFillet(BACK_R, [e for e in b.Edges if e.BoundBox.YMax < 1e-6])


def rebate():
    """Material removed for the back-edge rebate: flat floor, then a 45 deg slope back out to the outline."""
    y_top = REB_FLOOR_Y + REB_D
    keep = prism(-REB_D, -1, REB_FLOOR_Y)
    keep = keep.fuse(Part.makeLoft([outline_wire(-REB_D, REB_FLOOR_Y), outline_wire(0.0, y_top)], True))
    cut = prism(2.0, -1, y_top - 0.01).cut(keep)
    return cut.common(Part.makeBox(100, 100, 100, V(-50, -50, REB_LOW_Z)))


def knot_slot(px, pz):
    r = KNOT_D / 2
    s = Part.makeCylinder(r, KNOT_DEPTH + 1, V(-px, -1, pz), V(0, 1, 0))
    s = s.fuse(Part.makeCylinder(r, KNOT_DEPTH + 1, V(px, -1, pz), V(0, 1, 0)))
    return s.fuse(Part.makeBox(2 * px, KNOT_DEPTH + 1, KNOT_D, V(-px, -1, pz - r)))


def rope_tidy():
    s = body().cut(rebate())
    for (px, pz), shared in ((UPPER, False), (LOWER, True)):
        if shared:
            s = s.cut(knot_slot(px, pz))
        for x in (-px, px):
            if not shared:
                s = s.cut(Part.makeCylinder(KNOT_D / 2, KNOT_DEPTH + 1, V(x, -1, pz), V(0, 1, 0)))
            s = s.cut(Part.makeCylinder(CORD_HOLE / 2, DEPTH + 2, V(x, -1, pz), V(0, 1, 0)))
            s = s.cut(Part.makeCone(CORD_HOLE / 2, CORD_HOLE / 2 + 1.0, 1.0, V(x, DEPTH - 1.0, pz), V(0, 1, 0)))
    s = s.cut(Part.makeCylinder(SCREW_D / 2, DEPTH + 2, V(0, -1, TOP_Z), V(0, 1, 0)))
    s = s.cut(Part.makeCylinder(CBORE_D / 2, DEPTH, V(0, SCREW_SEAT, TOP_Z), V(0, 1, 0)))
    return s.removeSplitter()


def main():
    os.makedirs(OUT, exist_ok=True)
    s = rope_tidy()
    assert s.isValid() and len(s.Solids) == 1
    s.exportStep(os.path.join(OUT, "rope_tidy_v3_rebate.step"))
    pr = s.copy(); pr.rotate(V(0, 0, 0), V(1, 0, 0), 90)            # print orientation: back face on the bed
    pr.translate(V(0, 0, -pr.BoundBox.ZMin))
    Mesh.Mesh(pr.tessellate(0.02)).write(os.path.join(OUT, "rope_tidy_v3_rebate.stl"))
    bb = s.BoundBox
    print(f"rope_tidy: {bb.XLength:.1f} wide x {bb.ZLength:.1f} tall x {bb.YLength:.1f} deep, {s.Volume / 1000:.1f} cm3")


if __name__ in ("__main__", "builtins") or True:
    main()
