"""Shaded preview PNGs of out/rope_tidy.step (headless, matplotlib). freecadcmd views/render.py"""
import os, numpy as np, Part
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from FreeCAD import Vector as V
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = Part.read(os.path.join(HERE, "out", "rope_tidy.step"))
pts, tris = s.tessellate(0.05)
P = np.array([[p.x, p.y, p.z] for p in pts]); T = np.array(tris)
def view(ax, shape_pts, shape_tris, elev, azim, title, col=(0.3, 0.55, 0.85)):
    tri = shape_pts[shape_tris]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    e, a = np.radians(elev), np.radians(azim)
    cam = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    light = cam + np.array([0.3, 0.2, 0.5]); light /= np.linalg.norm(light)
    sh = 0.35 + 0.65 * np.clip(np.abs(n @ light), 0, 1)
    pc = Poly3DCollection(tri, facecolors=np.outer(sh, col), edgecolor="none")
    ax.add_collection3d(pc)
    lo, hi = shape_pts.min(0), shape_pts.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev, azim); ax.set_axis_off(); ax.set_title(title, fontsize=10)
fig = plt.figure(figsize=(14, 10))
views = [(10, -90, "back, against bulkhead (knot pocket, channel)"), (10, 90, "front (cord legs out, counterbored screw)"),
         (35, -60, "back / top: channel + lip"), (20, 60, "front 3/4")]
for i, (el, az, t) in enumerate(views):
    view(fig.add_subplot(2, 3, i + 1 if i < 2 else i + 2, projection="3d"), P, T, el, az, t)
# section on the centreline through the top channel
ax = fig.add_subplot(2, 3, 3)
sec = s.slice(V(1, 0, 0), 0.0)
for w in sec:
    for e in w.Edges:
        q = np.array([[p.y, p.z] for p in e.discretize(30)]); ax.plot(q[:, 0], q[:, 1], "k-", lw=1.2)
ax.axvline(0, color="saddlebrown", lw=4, label="bulkhead"); ax.set_aspect("equal"); ax.set_xlabel("y out from bulkhead (mm)")
ax.set_title("centre section (x=0)", fontsize=10); ax.legend(loc="lower right", fontsize=8); ax.grid(alpha=.3)
ax2 = fig.add_subplot(2, 3, 6)
for w in sec:
    for e in w.Edges:
        q = np.array([[p.y, p.z] for p in e.discretize(60)]); ax2.plot(q[:, 0], q[:, 1], "k-", lw=1.5)
ax2.add_patch(plt.Circle((1.9, 47.0), 1.75, color="orange", alpha=.6, label="3.5 mm cord"))
ax2.axvline(0, color="saddlebrown", lw=4); ax2.set_xlim(-1, 10); ax2.set_ylim(41, 52); ax2.set_aspect("equal")
ax2.set_title("channel close-up: lip hooks over, 3.0 mm gap", fontsize=10); ax2.legend(fontsize=8); ax2.grid(alpha=.3)
bb = s.BoundBox
fig.suptitle(f"Rope tidy v4.2: {bb.XLength:.0f} wide x {bb.ZLength:.0f} tall x {bb.YLength:.0f} deep mm", fontsize=13)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "views", "rope_tidy_v4.png"), dpi=110)
print("ok")
