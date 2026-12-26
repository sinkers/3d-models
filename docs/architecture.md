---
c4:
  scope: project
  name: 3d-models
  verified: 2026-12-25
  sources:
    3d-models: 4547fb0
  ignore: []
---

# 3d-models: architecture (C4)

The scripts are the source of truth: STEP/STL/3MF are regenerated from them and G-code is never committed. The
slicer defaults (`MACHINE`/`PROCESS`/`FILAMENT` in `tools/orca.py`) target an Elegoo Neptune 3 Pro with a 0.4 mm
nozzle.

Single public repo with no planning repo, so the project model lives here and names no private hosts. Verified
against the commit in the front matter on the `verified` date. Check drift with
`python3 ~/.claude/skills/c4-model/scripts/c4_drift.py <this file>`.

## What it does

**Purpose.** Lets a maker change a few dimensions and get a part that fits first time, ready to print.

| Who | Uses it to |
|---|---|
| Maker (the repo owner) | Tweak a mount or case to suit the hardware, check it fits, and print it |
| Someone who found the repo | Download a ready STL or 3MF, or change the parameters for their own boat or bench |

**Capabilities**
- Build each part from named parameters and export STEP/STL in print orientation (built)
- Check that mating parts and the hardware they hold do not overlap before printing (built)
- Slice to G-code and 3MF with tuned settings, reporting print time and grams (built)
- Render preview images of a part for sharing (built, rope tidy only)
- Keep a catalogue of tested parts: Jetson case, Pi DIN mount, ESP32 cradles, velcro mount, rope tidy (built)

**Not its job:** sending jobs to a printer or watching prints (the maker's own print server does that); hosting
or selling models.

## 1. System context

What the maker gets from the repo, and what it relies on to do it.

```mermaid
flowchart TB
  maker["<b>Maker</b><br/>[Person]<br/>Wants parts that fit the hardware"]:::person
  sharer["<b>Visitor</b><br/>[Person]<br/>Wants a part to print or adapt"]:::person
  repo["<b>3d-models</b><br/>[Software System]<br/>Turns parameters into checked parts<br/>Prepares print-ready files"]:::system
  freecad["<b>FreeCAD</b><br/>[External system]<br/>Solid geometry"]:::ext
  orca["<b>OrcaSlicer</b><br/>[External system]<br/>Toolpaths and printer profiles"]:::ext
  printer["<b>Print server and printer</b><br/>[External system]<br/>Makes the part"]:::ext
  maker -- "Sets dimensions; gets fit results and print files" --> repo
  sharer -- "Downloads models and previews" --> repo
  repo -- "Gets solids built by" --> freecad
  repo -- "Gets toolpaths, time and weight from" --> orca
  maker -- "Sends the print file to" --> printer

  classDef person fill:#08427b,stroke:#052e56,color:#fff
  classDef system fill:#1168bd,stroke:#0b4884,color:#fff
  classDef container fill:#438dd5,stroke:#2e6295,color:#fff
  classDef component fill:#85bbf0,stroke:#5d82a8,color:#000
  classDef db fill:#438dd5,stroke:#2e6295,color:#fff
  classDef ext fill:#999999,stroke:#6b6b6b,color:#fff
  classDef planned fill:none,stroke:#438dd5,stroke-dasharray:5 4,color:#438dd5
```

Key: dark blue person, blue our system, grey external.

## 2. Containers: how files flow to the printer

The "containers" are scripts and file sets, not services. Every part folder follows the same pattern.

```mermaid
flowchart TB
  script["<b>&lt;part&gt;/&lt;part&gt;.py</b><br/>[Python, FreeCAD Part API]<br/>Parameters, geometry, fit checks"]:::container
  out[("<b>&lt;part&gt;/out/</b><br/>[STEP, STL, FCStd]<br/>Exports in print orientation")]:::db
  slice["<b>&lt;part&gt;/slice.py</b><br/>[Python]<br/>Picks parts, material, settings"]:::container
  orcapy["<b>tools/orca.py</b><br/>[Python]<br/>Flattens Orca profiles, runs CLI, reads stats"]:::container
  gcode[("<b>out/*.gcode, *.3mf</b><br/>[G-code, 3MF]<br/>3MF committed, G-code not")]:::db
  orca["<b>OrcaSlicer CLI</b><br/>[External]"]:::ext
  printer["<b>Print server + printer</b><br/>[External]"]:::ext
  script -- "freecadcmd writes [files]" --> out
  slice -- "imports" --> orcapy
  orcapy -- "reads STL [files]" --> out
  orcapy -- "runs [subprocess]" --> orca
  orca -- "writes [files]" --> gcode
  gcode -- "uploaded by the maker [HTTP or SD card]" --> printer

  classDef person fill:#08427b,stroke:#052e56,color:#fff
  classDef system fill:#1168bd,stroke:#0b4884,color:#fff
  classDef container fill:#438dd5,stroke:#2e6295,color:#fff
  classDef component fill:#85bbf0,stroke:#5d82a8,color:#000
  classDef db fill:#438dd5,stroke:#2e6295,color:#fff
  classDef ext fill:#999999,stroke:#6b6b6b,color:#fff
  classDef planned fill:none,stroke:#438dd5,stroke-dasharray:5 4,color:#438dd5
```

Key: blue boxes are scripts, cylinders are generated files, grey is external tooling.

## 3. Deployment

Nothing is deployed. The scripts run wherever FreeCAD and OrcaSlicer are installed: `tools/orca.py` looks for
the macOS app first, then an extracted OrcaSlicer 2.4.2 AppImage under `~/opt/orcaslicer` on Linux (override with
`ORCA` / `ORCA_PROFILES`). Printing is done by hand or through the user's own print server.

## 4. Key flows

### 4.1 Change a part and print it

```mermaid
sequenceDiagram
  autonumber
  actor M as Maker
  participant S as part script
  participant O as tools/orca.py
  participant C as OrcaSlicer CLI
  participant P as Print server
  M->>S: Edit parameters, run freecadcmd
  S-->>M: STEP/STL in out/, fit-check volumes printed
  M->>O: python3 slice.py [PETG|PLA] [parts]
  O->>C: flattened machine/process/filament profiles + STLs [subprocess]
  C-->>O: G-code + 3MF in out/
  O-->>M: print time and grams
  M->>P: upload G-code, start print [HTTP]
  M->>M: test-fit, feed results back into parameters
```

## 5. Decisions and constraints

- Scripts are the source; exports are regenerated. G-code is printer-specific and not committed (README).
- `tools/orca.py` flattens Orca system presets because the CLI does not follow `inherits`.
- Bed type is forced to High Temp Plate so PETG/ASA get a heated bed (the CLI default Cool Plate leaves it cold).
- Fit checks (overlap volumes between mating parts, which should be about 0) run inside each build script.
- Public repo, MIT licence: no private hostnames, addresses or credentials in code or docs.

## 6. Planned, not built

Nothing planned at the architecture level.

## 7. Changes since last verified

- 2026-12-25: added "What it does"; L1 redrawn as the business view; intro trimmed. Rope tidy (PR #1) is a new part folder, no architectural change.
- 2026-12-05: first model (context plus file-flow diagram); no services to draw.
