"""Slice pi_plate + din_clip on one plate and each alone. python3 slice.py [PETG|PLA] (default PETG; the PLA variant
lives in out/pla/, built with MOUNT_MATERIAL=PLA freecadcmd din_pi_mount.py)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import orca

material = (sys.argv[1] if len(sys.argv) > 1 else "PETG").upper()
OUT = os.path.join(HERE, "out", *([] if material == "PETG" else [material.lower()]))
res = []
for name, parts in [("din-pi-mount-both", ["pi_plate", "din_clip"]), ("pi_plate", ["pi_plate"]), ("din_clip", ["din_clip"])]:
    st = orca.slice_stls([os.path.join(OUT, f"{p}.stl") for p in parts], OUT, name, material)
    res.append(dict(job=name, material=material, **st)); print(name, st)
json.dump(res, open(os.path.join(OUT, "slice-results.json"), "w"), indent=1)
