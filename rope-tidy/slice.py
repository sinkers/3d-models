"""Slice the rope tidy (front face on the bed). python3 slice.py [PLA|PETG] (default PLA)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import orca

material = (sys.argv[1] if len(sys.argv) > 1 else "PLA").upper()
st = orca.slice_stls([os.path.join(OUT, "rope_tidy.stl")], OUT, "rope_tidy", material,
                     dict(wall_loops="4", sparse_infill_density="30%"))
print(st); json.dump([dict(job="rope_tidy", material=material, **st)], open(os.path.join(OUT, "slice-results.json"), "w"), indent=1)
