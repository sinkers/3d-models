"""DIN-rail mount for Raspberry Pi 3/4/5 (58 x 49 mm M2.5 hole pattern), TS35 x 7.5 rail.

Two printed parts, both print flat with no supports (PETG recommended: the latch beam flexes ~2 %):
  pi_plate  62 x 102 x 3 mm plate, 4 standoffs (M2.5 heat-set inserts, Ø3.5 x 6),
            vent window, cable-tie bar below the ports. Pi mounts portrait, USB/Ethernet end down.
  din_clip  fixed top hook + spring latch (1.2 mm beam, 20 mm each side) with a screwdriver slot to release.
            2 x M3 heat-set inserts (Ø4.0 x 5) in bosses that sit inside the rail's channel.
Assembly: clip base against the back of the plate, 2 x M3 x 10 screws from the Pi side.
Run:  freecadcmd din_pi_mount.py   ->  out/*.step, out/*.stl, out/din-pi-mount.FCStd (assembly with rail + Pi)
"""
import os
import FreeCAD as App
import Part
import Mesh
from FreeCAD import Vector as V

# PLA variant (MOUNT_MATERIAL=PLA): thinner latch beam and a little less lip overlap, so the beam strain
# drops from ~2.2 % to ~1.6 % (PLA is brittle). Output goes to out/pla/.
MATERIAL = os.environ.get("MOUNT_MATERIAL", "PETG").upper()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", *([] if MATERIAL == "PETG" else [MATERIAL.lower()]))

# --- parameters (mm) ---
PLATE_W, PLATE_T = 62.0, 3.0
PLATE_Y0, PLATE_Y1 = -56.0, 46.0          # board centred at y=0; cable-tie bar below
PI_HOLES = [(sx * 24.5, y) for sx in (-1, 1) for y in (39.0, -19.0)]   # board 56 x 85, ports end at y=-42.5
STANDOFF_D, STANDOFF_H, M25_INSERT_D, M25_INSERT_DEPTH = 6.5, 6.0, 3.5, 6.0
CLIP_SCREWS = [(-18.0, 0.0), (18.0, 0.0)]
M3_CLEAR, M3_INSERT_D, M3_INSERT_DEPTH, BOSS_D, BOSS_TOP = 3.4, 4.0, 5.0, 8.0, 8.0
CLIP_W, BASE_T = 56.0, 3.0
RAIL_HALF, FLANGE_T = 17.5, 1.0           # TS35: flange edges at +-17.5, 1 mm thick
GAP = 0.3                                 # flange clearance (z) -> lip underside at BASE_T + 1.3
EDGE_CLR = 0.25                           # clearance to the flange edge (y)
LIP_IN = 2.25 if MATERIAL == "PETG" else 2.0   # lip overlap behind the flange
HOOK_TOP = 7.0
BEAM_T, JAW_HALF_W = (1.2 if MATERIAL == "PETG" else 1.0), 5.0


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


def pi_plate():
    p = rounded_rect(-PLATE_W / 2, PLATE_W / 2, PLATE_Y0, PLATE_Y1, 4, 0, PLATE_T)
    for x, y in PI_HOLES:
        p = p.fuse(cyl(STANDOFF_D, x, y, PLATE_T - 0.01, PLATE_T + STANDOFF_H))
    top = PLATE_T + STANDOFF_H
    for x, y in PI_HOLES:
        p = p.cut(cyl(M25_INSERT_D, x, y, top - M25_INSERT_DEPTH, top + 1))
    for x, y in CLIP_SCREWS:
        p = p.cut(cyl(M3_CLEAR, x, y, -1, PLATE_T + 1))
    p = p.cut(rounded_rect(-12, 12, -30, 30, 4, -1, PLATE_T + 1))          # vent / weight window
    for x in (-18, -6, 6, 18):                                             # cable-tie slots, 5 x 2.4
        p = p.cut(rounded_rect(x - 1.2, x + 1.2, -53.5, -48.5, 1.1, -1, PLATE_T + 1))
    return p.removeSplitter()


def din_clip():
    hw = CLIP_W / 2
    lip_z0 = BASE_T + FLANGE_T + GAP
    edge = RAIL_HALF + EDGE_CLR
    tip = RAIL_HALF - LIP_IN
    outer = edge + 3.25                                   # hook wall 3.25 thick
    main = box(-hw, hw, -14.0, outer, 0, BASE_T)
    # fixed top hook (+y)
    main = main.fuse(box(-hw, hw, edge, outer, BASE_T - 0.01, HOOK_TOP))
    main = main.fuse(box(-hw, hw, tip, edge + 0.01, lip_z0, HOOK_TOP))
    # M3 insert bosses inside the rail channel
    for x, y in CLIP_SCREWS:
        main = main.fuse(cyl(BOSS_D, x, y, BASE_T - 0.01, BOSS_TOP))
    # spring latch (-y): two posts, a thin beam, the jaw on the beam's middle, pull tab below
    beam_y1 = -(outer + 0.5)                              # beam top edge just outside the jaw wall
    beam_y0 = beam_y1 - BEAM_T
    for sx in (-1, 1):
        main = main.fuse(box(min(sx * hw, sx * (hw - 3)), max(sx * hw, sx * (hw - 3)), beam_y0, -14.0 + 0.01, 0, BASE_T))
    main = main.fuse(box(-(hw - 3) - 0.01, hw - 3 + 0.01, beam_y0, beam_y1, 0, BASE_T))
    jw = JAW_HALF_W
    tab_y0 = beam_y0 - 5.0
    main = main.fuse(box(-jw, jw, tab_y0, -edge, 0, BASE_T))
    main = main.fuse(box(-jw, jw, -outer, -edge, BASE_T - 0.01, HOOK_TOP))
    main = main.fuse(box(-jw, jw, -edge - 0.01, -tip, lip_z0, HOOK_TOP))
    # entry ramp on the latch lip (~45 deg) so pushing onto the rail cams the jaw outward
    ramp = Part.Face(Part.makePolygon([V(0, -tip + 0.01, lip_z0 + 0.3), V(0, -tip + 0.01, HOOK_TOP + 0.01),
                                       V(0, -(edge + 0.4), HOOK_TOP + 0.01), V(0, -tip + 0.01, lip_z0 + 0.3)]))
    main = main.cut(ramp.extrude(V(2 * jw + 2, 0, 0)).translate(V(-jw - 1, 0, 0)))
    # small lead-in on the fixed hook lip
    lead = Part.Face(Part.makePolygon([V(0, tip - 0.01, lip_z0), V(0, tip - 0.01, lip_z0 + 0.8),
                                       V(0, tip + 0.8, lip_z0), V(0, tip - 0.01, lip_z0)]))
    main = main.cut(lead.extrude(V(CLIP_W + 2, 0, 0)).translate(V(-hw - 1, 0, 0)))
    # screwdriver slot in the pull tab
    main = main.cut(box(-3, 3, tab_y0 + 1.4, tab_y0 + 3.0, -1, BASE_T + 1))
    # screw clearance + insert holes
    for x, y in CLIP_SCREWS:
        main = main.cut(cyl(M3_CLEAR, x, y, -1, BOSS_TOP + 1))
        main = main.cut(cyl(M3_INSERT_D, x, y, BOSS_TOP - M3_INSERT_DEPTH, BOSS_TOP + 1))
    return main.removeSplitter()


def rail(length=120.0):
    """TS35 x 7.5 profile in the clip's frame (flange front at z=BASE_T), for the assembly view only."""
    t = FLANGE_T
    pts = [(-17.5, 0), (-12.5 - t, 0), (-12.5 - t, 7.5 - t), (12.5 + t, 7.5 - t), (12.5 + t, 0), (17.5, 0),
           (17.5, t), (12.5 + 2 * t, t), (12.5 + 2 * t, 7.5), (-12.5 - 2 * t, 7.5), (-12.5 - 2 * t, t), (-17.5, t)]
    pts = [(-13.5, 0), (-17.5, 0), (-17.5, t), (-13.5 + 0, t), (-13.5, t), ]
    # simple top-hat: flanges + sides + base
    s = box(-length / 2, length / 2, -17.5, -12.5, 0, t)
    s = s.fuse(box(-length / 2, length / 2, 12.5, 17.5, 0, t))
    s = s.fuse(box(-length / 2, length / 2, -13.5, -12.5, 0, 7.5))
    s = s.fuse(box(-length / 2, length / 2, 12.5, 13.5, 0, 7.5))
    s = s.fuse(box(-length / 2, length / 2, -13.5, 13.5, 6.5, 7.5))
    return s.translate(V(0, 0, BASE_T)).removeSplitter()


def main():
    os.makedirs(OUT, exist_ok=True)
    plate, clip = pi_plate(), din_clip()
    for name, shp in (("pi_plate", plate), ("din_clip", clip)):
        assert shp.isValid() and len(shp.Solids) == 1, name
        shp.exportStep(os.path.join(OUT, f"{name}.step"))
        m = Mesh.Mesh(shp.tessellate(0.02))
        m.write(os.path.join(OUT, f"{name}.stl"))
        bb = shp.BoundBox
        print(f"{name}: {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm, {shp.Volume / 1000:.1f} cm3")
    # assembly: plate standoffs up (+z); clip flipped behind it (rotate 180 about y), rail behind the clip
    doc = App.newDocument("DinPiMount")
    flip = App.Placement(V(0, 0, 0), App.Rotation(V(0, 1, 0), 180))
    for name, shp, pl, col in (("PiPlate", plate, App.Placement(), (0.2, 0.45, 0.8)),
                               ("DinClip", clip, flip, (0.95, 0.55, 0.1)),
                               ("Rail", rail(), flip, (0.75, 0.75, 0.78))):
        o = doc.addObject("Part::Feature", name)
        o.Shape = shp
        o.Placement = pl
    board = box(-28, 28, -42.5, 42.5, PLATE_T + STANDOFF_H, PLATE_T + STANDOFF_H + 1.6)
    o = doc.addObject("Part::Feature", "PiBoard_reference")
    o.Shape = board
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "din-pi-mount.FCStd"))
    # fit checks
    asm_clip = clip.copy(); asm_clip.Placement = flip
    asm_rail = rail(); asm_rail.Placement = flip
    print("clip/rail overlap cm3:", round(asm_clip.common(asm_rail).Volume / 1000, 4))
    print("plate/clip overlap cm3:", round(plate.common(asm_clip).Volume / 1000, 4))


main()
