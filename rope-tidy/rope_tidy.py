"""Compact double rope tidy for a boat (v4), after the Barton rope tidy: two small VB-cord loops hold two ropes,
one stored behind the other.

Each loop is a length of VB cord through a pair of front-to-back holes, with a stopper knot on each end sitting in
ONE large pocket in the back face, trapped against the bulkhead. Back rope: the upper, wider pair. Front rope: the
lower, narrower pair. The legs come out of the front, go down round the coiled rope, and the bight is lifted back up
and hooked over the top of the body into the channel.

The channel runs round the top and down both sides on the BACK edge: the bulkhead is its back wall. Its front wall is
square (v3's 45 deg slope let the cord ride out), and a lip on the outer edge hooks back towards the bulkhead, leaving
a GAP narrower than the cord: the cord is pulled in past the lip (lead-in chamfer) and can't slip back out.

v4.1 (Andrew 2026-12-04): lip mainly at the top, tapering out down the sides with the channel floor, so the cord
doesn't chafe on the channel ends.
v4 changes (Andrew's test of v3, 2026-12-04): square channel wall + hooking lip, channel runs further down the sides,
much bigger knot space (one 7 mm deep pocket for all four knots, was 9 mm x 5 mm recesses), part made longer to fit.

Prints FRONT face down (the lip and pocket then need no supports); front edge is chamfered for the bed.
One screw (the existing hole on the boat) on the centreline in the top bulb, counterbored from the front.
Run:  freecadcmd rope_tidy.py  ->  out/rope_tidy.step / .stl
"""
import math
import os
import Part
import Mesh
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# body outline (x across, z up), extruded out from the bulkhead along y
TOP_Z, TOP_R = 33.0, 17.0          # top bulb: screw, channel round it
BOT_Z, BOT_R = 13.0, 13.0
DEPTH = 16.0
FRONT_CH, BACK_R = 2.0, 0.6        # chamfer on the front (bed) edge, small round on the back edge
# channel on the back edge (bulkhead is its back wall)
CH_Y = 5.0                         # channel width out from the bulkhead
CH_IN = 4.5                        # channel depth inside the lip (radial)
LIP_T = 2.0                        # lip thickness (radial)
GAP = 3.0                          # lip to bulkhead: narrower than the cord so it snaps in (+0.5 on v4.1 test, Andrew 2026-12-04)
LEAD = 1.0                         # lead-in chamfer on the lip tip
LIP_FULL_Z = TOP_Z + 11.0          # lip hooks fully over the top only, above ~40 deg from horizontal ...
LIP_END_Z = TOP_Z                  # ... and tapers away to nothing by here (gap opens from GAP to CH_Y)
RAMP_LEN = 12.0                    # below TOP_Z the channel floor ramps back out to the outline over this height
# cord anchors: pairs of front-to-back holes, all knots in one back pocket
CORD_HOLE = 5.1                    # +1.5 on v2 (Andrew 2026-12-03)
UPPER = (6.5, 20.0)                # back rope holes (x = +-6.5)
LOWER = (4.0, 10.0)                # front rope holes
KNOT_R, KNOT_DEPTH = 6.0, 7.0      # pocket = 6 mm round every hole, 7 mm deep (figure-8 in VB cord ~10-12 mm)
# screw (match the hole already in the boat: #8 / M4 by default)
SCREW_D, CBORE_D, SCREW_SEAT = 4.6, 9.0, 5.0  # clearance, head counterbore, material left under the head
D_CORE = CH_IN + LIP_T             # channel floor depth in from the outline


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
    b = b.makeChamfer(FRONT_CH, [e for e in b.Edges if abs(e.BoundBox.YMin - DEPTH) < 1e-6 and abs(e.BoundBox.YMax - DEPTH) < 1e-6])
    return b.makeFillet(BACK_R, [e for e in b.Edges if e.BoundBox.YMax < 1e-6])


def channel():
    """Material removed for the channel: everything outside the core for y < CH_Y, except the lip.
    The lip is full over the top and tapers away down the sides; below TOP_Z the floor ramps out to the outline,
    so the cord leaves the channel over a gentle slope instead of a sharp step (no chafe)."""
    cut = prism(3.0, -1, CH_Y).cut(prism(-D_CORE, -1, CH_Y))
    lip = prism(3.0, GAP, CH_Y + 0.01).cut(prism(-LIP_T, GAP, CH_Y + 0.01))
    lip = lip.cut(Part.makeLoft([outline_wire(-LIP_T + LEAD, GAP - 0.01), outline_wire(-LIP_T, GAP + LEAD)], True))
    # lip taper: remove the lip below a plane in y-z that runs from (GAP, LIP_FULL_Z) to (CH_Y, LIP_END_Z)
    s = (CH_Y - GAP) / (LIP_FULL_Z - LIP_END_Z)
    yz = [(-1, LIP_FULL_Z), (GAP, LIP_FULL_Z), (CH_Y + 1, LIP_FULL_Z - (CH_Y + 1 - GAP) / s), (CH_Y + 1, -50), (-1, -50)]
    taper = Part.Face(Part.makePolygon([V(-50, y, z) for y, z in yz + yz[:1]])).extrude(V(100, 0, 0))
    cut = cut.cut(lip.cut(taper))
    # floor ramp: keep the cut above TOP_Z, and below it only outside a line from the core edge out to the outline
    x0, k = TOP_R - D_CORE - 0.3, (D_CORE + 0.3) / RAMP_LEN
    keep = Part.makeBox(100, 100, 100, V(-50, -50, TOP_Z))
    for sgn in (1, -1):
        xz = [(sgn * x0, TOP_Z + 0.01), (sgn * 60, TOP_Z + 0.01), (sgn * 60, TOP_Z - 40), (sgn * (x0 + 40 * k), TOP_Z - 40)]
        keep = keep.fuse(Part.Face(Part.makePolygon([V(x, -50, z) for x, z in xz + xz[:1]])).extrude(V(0, 100, 0)))
    return cut.common(keep)


def knot_pocket():
    (ux, uz), (lx, lz) = UPPER, LOWER
    pts = [V(-ux, 0, uz), V(ux, 0, uz), V(lx, 0, lz), V(-lx, 0, lz)]
    face = Part.Face(Part.makePolygon(pts + [pts[0]])).makeOffset2D(KNOT_R)
    face.translate(V(0, -1, 0))
    return face.extrude(V(0, KNOT_DEPTH + 1, 0))


def rope_tidy():
    s = body().cut(channel()).cut(knot_pocket())
    for px, pz in (UPPER, LOWER):
        for x in (-px, px):
            s = s.cut(Part.makeCylinder(CORD_HOLE / 2, DEPTH + 2, V(x, -1, pz), V(0, 1, 0)))
            s = s.cut(Part.makeCone(CORD_HOLE / 2, CORD_HOLE / 2 + 1.0, 1.0, V(x, DEPTH - 1.0, pz), V(0, 1, 0)))
    s = s.cut(Part.makeCylinder(SCREW_D / 2, DEPTH + 2, V(0, -1, TOP_Z), V(0, 1, 0)))
    s = s.cut(Part.makeCylinder(CBORE_D / 2, DEPTH, V(0, SCREW_SEAT, TOP_Z), V(0, 1, 0)))
    return s.removeSplitter()


def main():
    os.makedirs(OUT, exist_ok=True)
    s = rope_tidy()
    assert s.isValid() and len(s.Solids) == 1
    s.exportStep(os.path.join(OUT, "rope_tidy.step"))
    pr = s.copy(); pr.rotate(V(0, 0, 0), V(1, 0, 0), -90)           # print orientation: front face on the bed
    pr.translate(V(0, 0, -pr.BoundBox.ZMin))
    Mesh.Mesh(pr.tessellate(0.02)).write(os.path.join(OUT, "rope_tidy.stl"))
    bb = s.BoundBox
    print(f"rope_tidy: {bb.XLength:.1f} wide x {bb.ZLength:.1f} tall x {bb.YLength:.1f} deep, {s.Volume / 1000:.1f} cm3")


if __name__ in ("__main__", "builtins") or True:
    main()
