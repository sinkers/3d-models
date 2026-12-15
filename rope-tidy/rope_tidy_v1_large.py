"""SUPERSEDED (v1, too big: 49 x 83 x 34 mm). Double rope tidy for a boat, after the Barton rope tidy but rounder and for two ropes, one stored behind the other.

The mount holds two small VB-cord loops (2-3 mm cord); the loops hold the ropes. Each loop is a length of cord through
a pair of front-to-back holes, a stopper knot on each end sitting in a recess in the back face (so the knots are
trapped against the bulkhead). The two legs come out of the front, go down round the coiled rope, and the bight is
lifted back up and hooked over the top of the body into that loop's groove:
  upper pair  back rope: hooks into the BACK groove, so this coil hangs against the bulkhead
  lower pair  front rope: hooks into the FRONT groove (domed lip in front), so this coil hangs in front of the other

Body: rounded teardrop (pebble), domed front. One screw (the existing hole on the boat), on the centreline in the
top bulb, in a counterbore so a normal-length screw reaches the bulkhead. Prints back face down, no supports.
Run:  freecadcmd rope_tidy.py  ->  out/rope_tidy_v1_large.step / .stl
"""
import math
import os
import Part
import Mesh
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# body outline (x across, z up), extruded out from the bulkhead along y
TOP_Z, TOP_R = 54.0, 23.0          # top bulb
BOT_Z, BOT_R = 10.0, 14.0          # bottom bulb (wide enough for the lower hole pair and its knot recesses)
DEPTH = 34.0
FRONT_R, BACK_R = 8.0, 1.0         # dome on the front edge, small break on the back edge
# cord grooves over the top half (for 2-3 mm VB cord)
GROOVE_W, GROOVE_D = 4.2, 5.5
BACK_GROOVE_Y, FRONT_GROOVE_Y = 9.0, 21.0     # groove centre lines (y)
GROOVE_LOW_Z = 38.0                # grooves run from the top down the sides to this height
# cord anchors: two pairs of front-to-back holes, each hole with a knot recess in the back face
CORD_HOLE = 3.8                    # 3 mm cord slides through
KNOT_D, KNOT_DEPTH = 10.5, 8.0     # stopper (figure-8) knot in 3 mm cord is ~9 mm across
PAIRS = [(6.5, 30.0), (5.8, 13.0)] # (x offset each side, z): upper = back rope, lower = front rope
# screw (match the hole already in the boat: #8 / M4 by default)
SCREW_D, CBORE_D, SCREW_SEAT = 4.6, 10.0, 7.0  # clearance, head counterbore, material left under the head


def outline_face(grow=0.0):
    """Teardrop: convex hull of the two circles, in the x-z plane at y=0."""
    r1, r2 = TOP_R + grow, BOT_R + grow
    d = TOP_Z - BOT_Z
    a = math.asin((r1 - r2) / d)
    c1, c2 = V(0, 0, TOP_Z), V(0, 0, BOT_Z)
    p = lambda c, r, ang: V(c.x + r * math.cos(ang), 0, c.z + r * math.sin(ang))
    tr1, tr2 = p(c1, r1, -a), p(c2, r2, -a)
    tl1, tl2 = p(c1, r1, math.pi + a), p(c2, r2, math.pi + a)
    top_arc = Part.Arc(tr1, p(c1, r1, math.pi / 2), tl1).toShape()
    bot_arc = Part.Arc(tl2, p(c2, r2, -math.pi / 2), tr2).toShape()
    w = Part.Wire([top_arc, Part.LineSegment(tl1, tl2).toShape(), bot_arc, Part.LineSegment(tr2, tr1).toShape()])
    return Part.Face(w)


def body():
    b = outline_face().extrude(V(0, DEPTH, 0))
    front = [e for e in b.Edges if abs(e.BoundBox.YMin - DEPTH) < 1e-6 and abs(e.BoundBox.YMax - DEPTH) < 1e-6]
    b = b.makeFillet(FRONT_R, front)
    b = b.makeFillet(BACK_R, [e for e in b.Edges if e.BoundBox.YMax < 1e-6])
    return b


def groove(yc):
    """A band cut GROOVE_D deep into the outline, GROOVE_W wide, over the top half only."""
    outer = outline_face(1.0).extrude(V(0, GROOVE_W, 0))
    inner = outline_face(-GROOVE_D).extrude(V(0, GROOVE_W, 0))
    band = outer.cut(inner)
    band.translate(V(0, yc - GROOVE_W / 2, 0))
    return band.common(Part.makeBox(200, 200, 200, V(-100, -50, GROOVE_LOW_Z)))


def rope_tidy():
    s = body()
    s = s.cut(groove(BACK_GROOVE_Y)).cut(groove(FRONT_GROOVE_Y))
    # cord anchors: through holes, knot recess on the back face, small chamfer on the front exit so the cord doesn't chafe
    for px, pz in PAIRS:
        for sx in (-1, 1):
            x = sx * px
            s = s.cut(Part.makeCylinder(CORD_HOLE / 2, DEPTH + 2, V(x, -1, pz), V(0, 1, 0)))
            s = s.cut(Part.makeCylinder(KNOT_D / 2, KNOT_DEPTH + 1, V(x, -1, pz), V(0, 1, 0)))
            s = s.cut(Part.makeCone(CORD_HOLE / 2, CORD_HOLE / 2 + 1.2, 1.2, V(x, DEPTH - 1.2, pz), V(0, 1, 0)))
    # one screw: clearance through, counterbore from the front leaving SCREW_SEAT under the head
    s = s.cut(Part.makeCylinder(SCREW_D / 2, DEPTH + 2, V(0, -1, TOP_Z), V(0, 1, 0)))
    s = s.cut(Part.makeCylinder(CBORE_D / 2, DEPTH, V(0, SCREW_SEAT, TOP_Z), V(0, 1, 0)))
    return s.removeSplitter()


def main():
    os.makedirs(OUT, exist_ok=True)
    s = rope_tidy()
    assert s.isValid() and len(s.Solids) == 1
    s.exportStep(os.path.join(OUT, "rope_tidy_v1_large.step"))
    pr = s.copy(); pr.rotate(V(0, 0, 0), V(1, 0, 0), 90)            # print orientation: back face on the bed (y -> z)
    pr.translate(V(0, 0, -pr.BoundBox.ZMin))
    Mesh.Mesh(pr.tessellate(0.02)).write(os.path.join(OUT, "rope_tidy_v1_large.stl"))
    bb = s.BoundBox
    print(f"rope_tidy: {bb.XLength:.1f} wide x {bb.ZLength:.1f} tall x {bb.YLength:.1f} deep, {s.Volume / 1000:.1f} cm3")


main()
