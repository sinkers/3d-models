"""Screw-down velcro strap mount (cable tie mount style, but for a hook-and-loop strap).

A pad with a tunnel across it for the strap. The screw goes in first, through the access hole in the bridge, into
a counterbore in the floor so its head sits flush; then the strap is threaded through the tunnel over the head.
Prints flat as shown (the bridge spans only the strap width), no supports.

Defaults: strap 12 x 3 mm, small pan/button-head self-tapping screw (#4-#6, up to 3.5 mm shank, 7 mm head).
Run:  freecadcmd velcro_mount.py  ->  out/velcro_mount.step / .stl  (set STRAP_W etc. below for other straps)
"""
import os
import Part
import Mesh
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

STRAP_W, STRAP_T = 12.0, 3.0         # strap width x thickness
SLOT_CLR_W, SLOT_CLR_T = 1.0, 0.8    # tunnel = strap + clearance (13.0 x 3.8)
LEN = 16.0                           # along the strap
SIDE = 3.0                           # side posts
FLOOR, ROOF = 4.5, 2.5
SCREW_D, HEAD_D, HEAD_H = 3.6, 7.5, 2.6   # clearance hole, head recess diameter and depth
EDGE_R = 1.0                         # rounding on the outer vertical edges


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(d, x, y, z0, z1):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def mount():
    slot_w, slot_t = STRAP_W + SLOT_CLR_W, STRAP_T + SLOT_CLR_T
    hy = slot_w / 2 + SIDE
    hx = LEN / 2
    top = FLOOR + slot_t + ROOF
    m = box(-hx, hx, -hy, hy, 0, top)
    m = m.makeFillet(EDGE_R, [e for e in m.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 1])
    m = m.cut(box(-hx - 1, hx + 1, -slot_w / 2, slot_w / 2, FLOOR, FLOOR + slot_t))         # strap tunnel
    m = m.cut(cyl(SCREW_D, 0, 0, -1, FLOOR + 1))                                               # screw hole
    m = m.cut(cyl(HEAD_D, 0, 0, FLOOR - HEAD_H, FLOOR + 0.01))                                 # head recess
    m = m.cut(cyl(HEAD_D + 0.3, 0, 0, FLOOR + slot_t - 0.01, top + 1))                         # driver/head access
    # 45 deg chamfers on the tunnel mouths (top and bottom edges) so the strap feeds in and doesn't fray
    for sx in (-1, 1):
        for z, d in ((FLOOR, 1), (FLOOR + slot_t, -1)):
            pts = [V(sx * hx, 0, z), V(sx * (hx - 0.8), 0, z), V(sx * hx, 0, z - d * 0.8), V(sx * hx, 0, z)]
            ch = Part.Face(Part.makePolygon(pts)).extrude(V(0, slot_w, 0)).translate(V(0, -slot_w / 2, 0))
            m = m.cut(ch)
    return m.removeSplitter()


def main():
    os.makedirs(OUT, exist_ok=True)
    s = mount()
    assert s.isValid() and len(s.Solids) == 1
    s.exportStep(os.path.join(OUT, "velcro_mount.step"))
    Mesh.Mesh(s.tessellate(0.02)).write(os.path.join(OUT, "velcro_mount.stl"))
    bb = s.BoundBox
    print(f"velcro_mount: {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm, {s.Volume / 1000:.2f} cm3")


main()
