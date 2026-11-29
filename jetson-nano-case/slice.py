"""Slice base + lid + din_clip on one plate, plus each part alone (PLA by default: python3 slice.py PETG for PETG)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import orca

material = (sys.argv[1] if len(sys.argv) > 1 else "PLA").upper()
jobs = [("nano-case-all", ["base", "lid", "din_clip"])] + [(p, [p]) for p in ("base", "lid", "din_clip")]
res = []
for name, parts in jobs:
    st = orca.slice_stls([os.path.join(OUT, f"{p}.stl") for p in parts], OUT, name, material)
    res.append(dict(job=name, material=material, **st)); print(name, st)
json.dump(res, open(os.path.join(OUT, "slice-results.json"), "w"), indent=1)
