"""OrcaSlicer CLI helpers shared by the projects' slice.py scripts.

The CLI does not follow `inherits` in system presets, so profiles are flattened here first.
Defaults are for an Elegoo Neptune 3 Pro with a 0.4 mm nozzle; change MACHINE/PROCESS/FILAMENT
for another printer (any preset name from OrcaSlicer's system profiles works).
"""
import glob
import json
import os
import re
import shutil
import subprocess
import tempfile

ORCA = os.environ.get("ORCA", "/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer")
PROFILES = os.environ.get("ORCA_PROFILES", "/Applications/OrcaSlicer.app/Contents/Resources/profiles")
MACHINE = "Elegoo Neptune 3 Pro 0.4 nozzle"
PROCESS = "0.20mm Standard @Elegoo N3Pro 0.4 nozzle"
FILAMENT = {"PLA": "Elegoo PLA @EN3 Series", "PETG": "Elegoo PETG @EN3 Series",
            "ASA": "Elegoo ASA @EN3 Series", "TPU": "Elegoo Rapid TPU 95A @EN3 Series"}
# Bed type sets the bed temperature: the CLI defaults to Cool Plate, which is unheated for PETG/ASA in Elegoo's profiles.
BASE_SETTINGS = dict(layer_height="0.2", wall_loops="4", top_shell_layers="5", bottom_shell_layers="4",
                     sparse_infill_density="25%", sparse_infill_pattern="gyroid", enable_support="0",
                     brim_type="no_brim", seam_position="back", curr_bed_type="High Temp Plate")


def index_profiles():
    idx = {}
    for p in glob.glob(os.path.join(PROFILES, "**", "*.json"), recursive=True):
        try:
            d = json.load(open(p))
        except Exception:
            continue
        if isinstance(d, dict) and "name" in d:
            idx.setdefault(d["name"], []).append((p, d))
    return idx


def flatten(idx, name, want_type, vendor="Elegoo"):
    cands = sorted(idx[name], key=lambda c: (f"/{vendor}/" not in c[0]))
    d = dict(cands[0][1])
    parent = d.get("inherits")
    if parent:
        base = flatten(idx, parent, want_type, vendor)
        base.update(d)
        d = base
    d.pop("inherits", None)
    if want_type != "machine":   # the CLI refuses a flattened preset it cannot match to the printer
        d["compatible_printers"] = [MACHINE]
        d["compatible_printers_condition"] = ""
    d["type"] = want_type
    d["from"] = "system"         # with "User" the CLI fails its printer/process compatibility check
    return d


def gcode_stats(path):
    """Orca writes its estimates as comments in the G-code header and footer."""
    txt = open(path, errors="ignore").read()
    t = re.search(r"; (?:model printing time|estimated printing time \(normal mode\)) = (.+)", txt)
    g = re.search(r"; total filament used \[g\] = ([\d.]+)", txt) or re.search(r"; filament used \[g\] = ([\d.]+)", txt)
    mm = re.search(r"; (?:total )?filament used \[mm\] = ([\d.]+)", txt)
    return dict(time=t.group(1).strip() if t else None, grams=float(g.group(1)) if g else None,
                filament_m=round(float(mm.group(1)) / 1000, 2) if mm else None)


def slice_stls(stls, out_dir, name, material="PLA", settings=None):
    """Slice one or more STLs onto one plate. Writes <name>-<material>.3mf and .gcode to out_dir, returns the stats."""
    idx = index_profiles()
    proc = flatten(idx, PROCESS, "process"); proc.update(BASE_SETTINGS); proc.update(settings or {})
    tmp = tempfile.mkdtemp()
    try:
        for fn, d in (("machine.json", flatten(idx, MACHINE, "machine")), ("process.json", proc),
                      ("filament.json", flatten(idx, FILAMENT[material], "filament"))):
            json.dump(d, open(os.path.join(tmp, fn), "w"))
        out3mf = f"{name}-{material}.3mf"
        r = subprocess.run([ORCA, "--slice", "0", "--arrange", "1", "--orient", "0",
                            "--load-settings", f"{tmp}/machine.json;{tmp}/process.json",
                            "--load-filaments", f"{tmp}/filament.json", "--outputdir", tmp,
                            "--export-3mf", out3mf] + list(stls), capture_output=True, text=True, timeout=1800)
        gc = sorted(glob.glob(os.path.join(tmp, "*.gcode")))
        if os.path.exists(os.path.join(tmp, out3mf)):
            shutil.move(os.path.join(tmp, out3mf), os.path.join(out_dir, out3mf))
        if not gc:
            return {"error": "slice failed", "log": (r.stdout + r.stderr)[-1500:]}
        shutil.copy(gc[0], os.path.join(out_dir, f"{name}-{material}.gcode"))
        return gcode_stats(gc[0])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
