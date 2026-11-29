"""Jetson Nano Developer Kit (B01, P3449 carrier 100 x 80 mm) case: base + lid, with wall-mount keyholes and a bolt-on
DIN-rail clip (TS35 x 7.5). Everything prints flat with no supports. Built for PLA (the only filament on hand).

Carrier holes (NVIDIA P3449 PCB drawing): 4 x n2.75, 86 x 58 mm, 4 mm in from the left/right edges, 17 mm in from
the port edge, 4-5 mm from the back edge. Ports all on one long edge; GPIO header along the right short edge.

Parts
  base      124 x 88 x 48.6 mm. Board on 4 standoffs (7 mm, M2.5 heat-set inserts). Front notch for the whole port
            row, back notch for microSD access/exhaust, side vents. Floor: 2 keyholes (direct wall mount, 76 mm apart)
            and 4 M2.5 heat-set insert bosses (from below) in a cross so the DIN clip bolts on either way round.
  lid       2.5 mm plate, tongues that close the top of the front and back notches (no long bridges in the base),
            40 mm fan grill + 2.9 mm holes (32 mm) in the middle, side vents, slot over the GPIO header for a ribbon.
            4 x M2.5 x 8 into heat-set inserts in the corner columns.
  din_clip  84 x 53 mm. Fixed hook: 4.5 mm wall, 3.2 mm lip, full width. Two independent latch arms 2.5 x 4 mm,
            32 mm long (each bends ~0.8 % when clipping on, vs ~1.6 % for the 1.0 mm beam on the Pi mount).
            2 x M2.5 x 8 screws from the rail side (counterbored) into the base floor inserts.
Run:  freecadcmd nano_case.py  ->  out/*.step, *.stl (print orientation), out/nano-case.FCStd (assembly)
"""
import os
import FreeCAD as App
import Part
import Mesh
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# --- board (case origin = board centre; port edge at -y) ---
BOARD_W, BOARD_D, BOARD_T = 100.0, 80.0, 1.6
BOARD_HOLES = [(bx - BOARD_W / 2, by - BOARD_D / 2) for bx in (4.0, 90.0) for by in (17.0, 75.0)]
# --- case ---
WALL, FLOOR, R_OUT = 2.5, 3.0, 4.0
IN_HX, IN_HY = BOARD_W / 2 + 9.5, BOARD_D / 2 + 1.5     # 9.5 mm column zone each end, 1.5 mm clearance front/back
OUT_HX, OUT_HY = IN_HX + WALL, IN_HY + WALL              # 62 x 44 -> 124 x 88
STANDOFF_D, STANDOFF_H, M25_INSERT_D, M25_INSERT_DEPTH = 7.0, 7.0, 3.6, 6.0   # 3.6 mm suits 4 mm-OD M2.5 heat-set inserts
BOARD_BOT = FLOOR + STANDOFF_H
BOARD_TOP = BOARD_BOT + BOARD_T
HEADROOM = 37.0                                          # heatsink (~26) + 40 x 10 fan under the lid
WALL_TOP = BOARD_TOP + HEADROOM
PORT_TOP = BOARD_TOP + 17.5                              # stacked USB 3.0 is ~16 mm
SD_BOT, SD_TOP = BOARD_TOP + 1.5, BOARD_TOP + 15.0
FRONT_NOTCH_HX, BACK_NOTCH_HX = BOARD_W / 2 + 0.5, 30.0
COL_X, COL_Y = 55.5, 37.5                                # lid screw columns (corner blocks)
# All fasteners are M2.5 (the only screws on hand): same insert everywhere, 2.9 mm clearance holes.
M3_CLEAR, M3_INSERT_D, M3_INSERT_DEPTH = 2.9, M25_INSERT_D, 6.0
LID_T, FIT = 2.5, 0.2
FLOOR_INSERTS = [(30.0, 0.0), (-30.0, 0.0), (0.0, 30.0), (0.0, -30.0)]
FLOOR_BOSS_D, FLOOR_BOSS_H = 8.5, 3.5
KEYHOLES = [(-38.0, 10.0), (38.0, 10.0)]                 # slot runs +y (towards the back = up when hung ports-down)
KEY_HEAD_D, KEY_SLOT_W, KEY_SLOT_L = 8.5, 4.2, 7.0
# --- DIN clip ---
CLIP_HW, BASE_T = 42.0, 4.0
# (+-30, 0): this case's floor inserts. (+-18, 0): the Pi DIN plate (din-pi-mount pi_plate, 3.4 mm holes) with M2.5 nuts.
CLIP_SCREWS = [(-30.0, 0.0), (30.0, 0.0), (-18.0, 0.0), (18.0, 0.0)]
RAIL_HALF, FLANGE_T, GAP, EDGE_CLR, LIP_IN = 17.5, 1.0, 0.3, 0.25, 2.0
HOOK_TOP, HOOK_WALL, JAW_WALL = 8.5, 4.5, 4.0
ARM_T, ARM_GAP, POST_W, FREE_X, JAW_W, TAB_L = 2.5, 0.5, 5.0, 5.0, 12.0, 6.0


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(d, x, y, z0, z1):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def rounded_rect(x0, x1, y0, y1, r, z0, z1):
    s = box(x0 + r, x1 - r, y0, y1, z0, z1).fuse(box(x0, x1, y0 + r, y1 - r, z0, z1))
    for x in (x0 + r, x1 - r):
        for y in (y0 + r, y1 - r):
            s = s.fuse(cyl(2 * r, x, y, z0, z1))
    return s.removeSplitter()


def slot(x0, y0, x1, y1, w, z0, z1):
    """Stadium slot from (x0,y0) to (x1,y1), width w."""
    import math
    L = math.hypot(x1 - x0, y1 - y0)
    s = Part.makeBox(L, w, z1 - z0, V(0, -w / 2, z0)).fuse(cyl(w, 0, 0, z0, z1)).fuse(cyl(w, L, 0, z0, z1))
    s.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(y1 - y0, x1 - x0)))
    return s.translate(V(x0, y0, 0))


def base():
    b = rounded_rect(-OUT_HX, OUT_HX, -OUT_HY, OUT_HY, R_OUT, 0, WALL_TOP)
    b = b.cut(rounded_rect(-IN_HX, IN_HX, -IN_HY, IN_HY, 1.5, FLOOR, WALL_TOP + 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = b.fuse(box(min(sx * 51.0, sx * (IN_HX + 0.5)), max(sx * 51.0, sx * (IN_HX + 0.5)),
                           min(sy * 33.5, sy * (IN_HY + 0.5)), max(sy * 33.5, sy * (IN_HY + 0.5)), FLOOR - 0.01, WALL_TOP))
    for x, y in BOARD_HOLES:
        b = b.fuse(cyl(STANDOFF_D, x, y, FLOOR - 0.01, BOARD_BOT))
    for x, y in FLOOR_INSERTS:
        b = b.fuse(cyl(FLOOR_BOSS_D, x, y, FLOOR - 0.01, FLOOR + FLOOR_BOSS_H))
    # holes
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = b.cut(cyl(M3_INSERT_D, sx * COL_X, sy * COL_Y, WALL_TOP - M3_INSERT_DEPTH - 2, WALL_TOP + 1))
    for x, y in BOARD_HOLES:
        b = b.cut(cyl(M25_INSERT_D, x, y, BOARD_BOT - M25_INSERT_DEPTH, BOARD_BOT + 1))
    for x, y in FLOOR_INSERTS:
        b = b.cut(cyl(M3_INSERT_D, x, y, -1, M3_INSERT_DEPTH))
    for x, y in KEYHOLES:
        b = b.cut(cyl(KEY_HEAD_D, x, y, -1, FLOOR + 1))
        b = b.cut(slot(x, y, x, y + KEY_SLOT_L, KEY_SLOT_W, -1, FLOOR + 1))
    # front: whole port row; back: microSD / exhaust (both closed at the top by lid tongues)
    b = b.cut(box(-FRONT_NOTCH_HX, FRONT_NOTCH_HX, -OUT_HY - 1, -IN_HY + 0.01, BOARD_TOP - 1.0, WALL_TOP + 1))
    b = b.cut(box(-BACK_NOTCH_HX, BACK_NOTCH_HX, IN_HY - 0.01, OUT_HY + 1, SD_BOT, WALL_TOP + 1))
    # side vents (also pass camera ribbons)
    for sx in (-1, 1):
        for y in range(-30, 31, 6):
            b = b.cut(slot(sx * (IN_HX - 1), y, sx * (OUT_HX + 1), y, 3.0, 0, 0).common(box(-200, 200, -200, 200, 0, 0))
                      if False else box(min(sx * (IN_HX - 1), sx * (OUT_HX + 1)), max(sx * (IN_HX - 1), sx * (OUT_HX + 1)),
                                        y - 1.5, y + 1.5, BOARD_TOP + 3, WALL_TOP - 6))
    return b.removeSplitter()


def lid():
    """Assembly coordinates (sits on WALL_TOP)."""
    import math
    z0, z1 = WALL_TOP, WALL_TOP + LID_T
    l = rounded_rect(-OUT_HX, OUT_HX, -OUT_HY, OUT_HY, R_OUT, z0, z1)
    l = l.fuse(box(-FRONT_NOTCH_HX + FIT, FRONT_NOTCH_HX - FIT, -OUT_HY, -IN_HY - FIT, PORT_TOP, z0 + 0.01))
    l = l.fuse(box(-BACK_NOTCH_HX + FIT, BACK_NOTCH_HX - FIT, IN_HY + FIT, OUT_HY, SD_TOP, z0 + 0.01))
    for sx in (-1, 1):
        for sy in (-1, 1):
            l = l.cut(cyl(M3_CLEAR, sx * COL_X, sy * COL_Y, z0 - 1, z1 + 1))
            l = l.cut(cyl(M3_CLEAR, sx * 16.0, sy * 16.0, z0 - 1, z1 + 1))      # 40 mm fan
    for x in range(-15, 16, 5):                                               # fan grill, r = 19
        h = math.sqrt(19.0 ** 2 - x ** 2) - 1.5
        l = l.cut(slot(x, -h, x, h, 3.0, z0 - 1, z1 + 1))
    for x in range(-45, -24, 5):                                              # vents over the left half
        l = l.cut(slot(x, -28, x, 28, 3.0, z0 - 1, z1 + 1))
    l = l.cut(slot(26, -28, 26, 28, 3.0, z0 - 1, z1 + 1))
    l = l.cut(rounded_rect(33.0, 47.0, -14.0, 38.0, 2.0, z0 - 1, z1 + 1))     # GPIO ribbon slot (bx 83-97, by 26-78)
    return l.removeSplitter()


def din_clip():
    hw = CLIP_HW
    lip_z0 = BASE_T + FLANGE_T + GAP
    edge = RAIL_HALF + EDGE_CLR
    tip = RAIL_HALF - LIP_IN
    hook_out = edge + HOOK_WALL
    jaw_out = edge + JAW_WALL
    arm_y1 = -(jaw_out + ARM_GAP)
    arm_y0 = arm_y1 - ARM_T
    tab_y0 = arm_y0 - TAB_L
    main = box(-hw, hw, -14.0, hook_out, 0, BASE_T)
    main = main.fuse(box(-hw, hw, edge, hook_out, BASE_T - 0.01, HOOK_TOP))          # fixed hook wall
    main = main.fuse(box(-hw, hw, tip, edge + 0.01, lip_z0, HOOK_TOP))               # fixed hook lip
    lead = Part.Face(Part.makePolygon([V(0, tip - 0.01, lip_z0), V(0, tip - 0.01, lip_z0 + 0.8),
                                       V(0, tip + 0.8, lip_z0), V(0, tip - 0.01, lip_z0)]))
    main = main.cut(lead.extrude(V(2 * hw + 2, 0, 0)).translate(V(-hw - 1, 0, 0)))
    for sx in (-1, 1):
        px0, px1 = sorted((sx * hw, sx * (hw - POST_W)))
        main = main.fuse(box(px0, px1, arm_y0, -14.0 + 0.01, 0, BASE_T))             # post
        ax0, ax1 = sorted((sx * (hw - POST_W + 0.01), sx * FREE_X))
        main = main.fuse(box(ax0, ax1, arm_y0, arm_y1, 0, BASE_T))                   # latch arm
        jx0, jx1 = sorted((sx * FREE_X, sx * (FREE_X + JAW_W)))
        main = main.fuse(box(jx0, jx1, tab_y0, -edge, 0, BASE_T))                    # jaw plate + pull tab
        main = main.fuse(box(jx0, jx1, -jaw_out, -edge, BASE_T - 0.01, HOOK_TOP))    # jaw wall
        main = main.fuse(box(jx0, jx1, -edge - 0.01, -tip, lip_z0, HOOK_TOP))        # jaw lip
        ramp = Part.Face(Part.makePolygon([V(0, -tip + 0.01, lip_z0 + 0.3), V(0, -tip + 0.01, HOOK_TOP + 0.01),
                                           V(0, -(edge + 0.6), HOOK_TOP + 0.01), V(0, -tip + 0.01, lip_z0 + 0.3)]))
        main = main.cut(ramp.extrude(V(JAW_W + 2, 0, 0)).translate(V(jx0 - 1, 0, 0)))
        cx = sx * (FREE_X + JAW_W / 2)
        main = main.cut(box(cx - 3, cx + 3, tab_y0 + 1.5, tab_y0 + 3.3, -1, BASE_T + 1))   # screwdriver slot
    for x, y in CLIP_SCREWS:
        main = main.cut(cyl(M3_CLEAR, x, y, -1, BASE_T + 1))
        main = main.cut(cyl(5.5, x, y, BASE_T - 1.8, BASE_T + 1))                    # M2.5 cheese-head counterbore
    return main.removeSplitter()


def rail(length=160.0):
    t = FLANGE_T
    s = box(-length / 2, length / 2, -17.5, -12.5, 0, t)
    s = s.fuse(box(-length / 2, length / 2, 12.5, 17.5, 0, t))
    s = s.fuse(box(-length / 2, length / 2, -13.5, -12.5, 0, 7.5))
    s = s.fuse(box(-length / 2, length / 2, 12.5, 13.5, 0, 7.5))
    s = s.fuse(box(-length / 2, length / 2, -13.5, 13.5, 6.5, 7.5))
    return s.translate(V(0, 0, BASE_T)).removeSplitter()


def export(name, shp):
    assert shp.isValid() and len(shp.Solids) == 1, name
    bb = shp.BoundBox
    shp = shp.copy().translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    shp.exportStep(os.path.join(OUT, f"{name}.step"))
    Mesh.Mesh(shp.tessellate(0.02)).write(os.path.join(OUT, f"{name}.stl"))
    bb = shp.BoundBox
    print(f"{name}: {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm, {shp.Volume / 1000:.1f} cm3")


def main():
    os.makedirs(OUT, exist_ok=True)
    b, l, c = base(), lid(), din_clip()
    export("base", b)
    lp = l.copy(); lp.rotate(V(0, 0, 0), V(1, 0, 0), 180)                      # print top face down
    export("lid", lp)
    export("din_clip", c)
    # assembly: clip flipped under the floor (hook towards the back = up when hung ports-down), rail behind it
    flip = App.Placement(V(0, 0, 0), App.Rotation(V(0, 1, 0), 180))
    clip_a = c.copy(); clip_a.Placement = flip
    rail_a = rail(); rail_a.Placement = flip
    board = box(-BOARD_W / 2, BOARD_W / 2, -BOARD_D / 2, BOARD_D / 2, BOARD_BOT, BOARD_TOP)
    for x, y in BOARD_HOLES:
        board = board.cut(cyl(2.75, x, y, BOARD_BOT - 1, BOARD_TOP + 1))
    ports = box(-49, 49, -BOARD_D / 2 - 2, -BOARD_D / 2 + 20, BOARD_TOP, BOARD_TOP + 16)      # port row envelope
    heatsink = box(-30, 25, -12, 34, BOARD_TOP + 5, BOARD_TOP + 26)                         # module + heatsink (approx.)
    fan = box(-20, 20, -20, 20, WALL_TOP - 10.5, WALL_TOP - 0.5)
    doc = App.newDocument("NanoCase")
    for name, shp, col in (("Base", b, (0.2, 0.45, 0.8)), ("Lid", l, (0.35, 0.6, 0.9)),
                           ("DinClip", clip_a, (0.95, 0.55, 0.1)), ("Rail", rail_a, (0.75, 0.75, 0.78)),
                           ("Board_ref", board, (0.1, 0.5, 0.2)), ("Ports_ref", ports, (0.6, 0.6, 0.6)),
                           ("Heatsink_ref_approx", heatsink, (0.5, 0.5, 0.55)), ("Fan40_ref", fan, (0.15, 0.15, 0.15))):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shp
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "nano-case.FCStd"))
    # fit checks (cm3; all should be ~0)
    def ov(a, bb_):
        return round(a.common(bb_).Volume / 1000, 4)
    print("base/lid", ov(b, l), " base/board", ov(b, board), " base/ports", ov(b, ports), " lid/ports", ov(l, ports),
          " base/clip", ov(b, clip_a), " clip/rail", ov(clip_a, rail_a), " lid/fan", ov(l, fan), " heatsink/fan", ov(heatsink, fan))
    clip_r = c.copy(); clip_r.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), 90)).multiply(flip)
    print("base/clip rotated 90", ov(b, clip_r), " clip-rot extent", [round(v, 1) for v in (clip_r.BoundBox.XMin, clip_r.BoundBox.XMax, clip_r.BoundBox.YMin, clip_r.BoundBox.YMax)])


main()
