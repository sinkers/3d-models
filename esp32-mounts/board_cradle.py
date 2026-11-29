"""Snap-in panel cradles for small boards without mounting holes (ESP32 devkits, CAN transceiver modules, buck
converters). One flat part per board: the board snaps down between two flexing side walls with small lips, sits on
two ribs (clear of the header pins underneath), and the plate screws to a panel through two countersunk ears.
Prints flat, no supports, PLA is fine (the walls bend well under 1 %).

Boards are defined in BOARDS below. A board is only built once its dimensions are known (`None` = still to measure).
Run:  freecadcmd board_cradle.py  ->  out/<board>.step, out/<board>.stl
"""
import os
import Part
import Mesh
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

# length (along the USB/connector axis), width, PCB thickness, clearance needed under the PCB (pins/parts),
# rib positions (y offsets from the centre line, under the board, clear of pins and parts), and which end is open.
BOARDS = {
    # Espressif ESP32-S3-DevKitC-1 (v1.0/v1.1, N8/N16): 62.74 x 25.4 mm (Espressif PCB drawing). Two 22-pin rows at
    # 2.54 mm pitch along the long edges; standard male headers soldered pins-down need 8.5 mm (2.5 plastic + 6 pin).
    # Underside is free between the header rows. USB-C ports at one short end: that end is left open.
    "esp32-s3-devkitc-1": dict(L=62.74, W=25.4, T=1.6, under=9.0, ribs=(-6.0, 6.0), open_end="usb"),
    # Still to measure (length x width x PCB thickness, height of anything underneath, where its connectors are):
    "fuel-sender-esp32": None,       # the ESP32 board used for the fuel gauge (board name / size?)
    "sn65hvd230-can": None,          # SN65HVD230 CAN transceiver module
    "buck-12v-5v": None,             # the 12 V -> 5 V buck converter on hand (model / size?)
}

FIT = 0.25            # board-to-wall clearance each side
WALL_T, LIP, BASE_T = 1.6, 0.5, 3.0
RIB_W = 1.6
EAR_L, SCREW_D, CSK_D = 10.0, 4.2, 8.0     # #6 / M4 countersunk wood or self-tapping screw
LIP_SEGS = 3          # lip segments per side (gaps between them make the walls easier to flex)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(d, x, y, z0, z1):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def cradle(L, W, T, under, ribs, open_end):
    hx, hy = L / 2, W / 2 + FIT
    board_bot = BASE_T + under
    board_top = board_bot + T
    wall_top = board_top + 1.2
    plate_hx = hx + 1.0 + EAR_L
    p = box(-plate_hx, plate_hx, -hy - WALL_T, hy + WALL_T, 0, BASE_T)
    for sy in (-1, 1):                                          # flexing side walls
        y0, y1 = sorted((sy * hy, sy * (hy + WALL_T)))
        p = p.fuse(box(-hx - 1.0, hx + 1.0, y0, y1, BASE_T - 0.01, wall_top))
        seg = (L - 6.0) / LIP_SEGS                              # lips over the board's top edge, in segments
        for i in range(LIP_SEGS):
            x0 = -hx + 3.0 + i * seg + 1.0
            ly0, ly1 = sorted((sy * hy, sy * (hy - LIP)))
            lip = box(x0, x0 + seg - 2.0, ly0, ly1, board_top + 0.1, wall_top)
            # 45 deg lead-in on top of each lip so the board cams the walls apart as it is pushed in
            ch = Part.Face(Part.makePolygon([V(0, sy * (hy - LIP), wall_top + 0.01), V(0, sy * (hy - LIP), wall_top - LIP),
                                             V(0, sy * (hy + 0.01), wall_top + 0.01), V(0, sy * (hy - LIP), wall_top + 0.01)]))
            lip = lip.cut(ch.extrude(V(seg, 0, 0)).translate(V(x0 - 1, 0, 0)))
            p = p.fuse(lip)
    for ry in ribs:                                             # support ribs under the board
        p = p.fuse(box(-hx + 2.0, hx - 2.0, ry - RIB_W / 2, ry + RIB_W / 2, BASE_T - 0.01, board_bot))
    # end stops: the closed end gets a full-width stop up to the board's top face; the open (connector) end only
    # gets corner stops at the side walls, so cables and the USB plug are clear
    xs = hx + FIT
    closed = -1 if open_end == "usb" else 1
    x0, x1 = sorted((closed * xs, closed * (xs + 1.0)))
    p = p.fuse(box(x0, x1, -hy, hy, BASE_T - 0.01, board_top))
    x0, x1 = sorted((-closed * xs, -closed * (xs + 1.0)))
    for sy in (-1, 1):
        y0, y1 = sorted((sy * hy, sy * (hy - 2.0)))
        p = p.fuse(box(x0, x1, y0, y1, BASE_T - 0.01, board_top))
    # countersunk screw ears
    for sx in (-1, 1):
        x = sx * (plate_hx - EAR_L / 2)
        p = p.cut(cyl(SCREW_D, x, 0, -1, BASE_T + 1))
        p = p.cut(Part.makeCone(SCREW_D / 2, CSK_D / 2, (CSK_D - SCREW_D) / 2, V(x, 0, BASE_T - (CSK_D - SCREW_D) / 2)))
    # cable-tie strain relief: two slots either side of the open-end screw (tie goes down one, up the other)
    xe = -closed * (plate_hx - EAR_L / 2)
    ty = hy + WALL_T - 3.2
    for sy in (-1, 1):
        y0, y1 = sorted((sy * (ty - 1.2), sy * (ty + 1.2)))
        p = p.cut(box(xe - 2.5, xe + 2.5, y0, y1, -1, BASE_T + 1))
    return p.removeSplitter()


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, b in BOARDS.items():
        if b is None:
            print(f"{name}: skipped (dimensions still to measure)")
            continue
        s = cradle(**b)
        assert s.isValid() and len(s.Solids) == 1, name
        s.exportStep(os.path.join(OUT, f"{name}.step"))
        Mesh.Mesh(s.tessellate(0.02)).write(os.path.join(OUT, f"{name}.stl"))
        bb = s.BoundBox
        print(f"{name}: {bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm, {s.Volume / 1000:.1f} cm3")


main()
