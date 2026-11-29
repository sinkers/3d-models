"""Slice every STL in out/ (PLA by default: python3 slice.py PETG for PETG)."""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import orca

material = (sys.argv[1] if len(sys.argv) > 1 else "PLA").upper()
res = []
for stl in sorted(glob.glob(os.path.join(OUT, "*.stl"))):
    name = os.path.basename(stl)[:-4]
    st = orca.slice_stls([stl], OUT, name, material)
    res.append(dict(job=name, material=material, **st)); print(name, st)
json.dump(res, open(os.path.join(OUT, "slice-results.json"), "w"), indent=1)
