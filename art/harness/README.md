# Medabots-style sprite harness (deterministic)

Reproducible pixel pipeline for the six SRE Day agents. Same inputs always
produce the same PNG/GIF/WebM bytes of *pixel content* (RGBA hashes are
stable; PNG timestamps are not compared).

Style is locked to measurements in `SOURCES.md`, taken from official
Medabots/Medarot sprite sheets (local refs only, not redistributed):

- GBA Models sheet: exploded part layout, 88×110 cells, large head, tiny
  tinpet core, 2–4 px gaps, 3–4 tone ramps, thin dark outline.
- GBC part sheets: Head / Left Arm / Right Arm / Legs slots plus a Medal.

Our characters and v1 color identities stay original. Nothing from the
reference sheets is copied.

## Layout

```
harness/
  palette.json          locked colors (only these names may be used)
  agents/*.yaml         one agent: which parts, idle, swap, medaforce
  parts/**/*.json       part layers (sparse pixel grids + anchors)
  parts/**/*.png        preview of each part
  catalog.py            draws parts and writes the JSON/PNG (deterministic)
  render.py             reads palette + parts + YAML, writes sprites
  SOURCES.md            where the style measurements came from
```

## Usage

```bash
cd /workspace/sre-day-2026/art/harness
python3 catalog.py          # (re)write parts/** from the catalog
python3 render.py           # sprites, idle, swap, medaforce, contact, grid-v2
python3 render.py --hash    # print SHA-256 of composed RGBA (repro check)
```

Outputs land in `/workspace/sre-day-2026/art/pixel-medabots/` and
`/workspace/sre-day-2026/art/grid-v2.png` + `grid-v2.gif`.

## Agent YAML

Each file names a tinpet, medal, head, r_arm, l_arm, legs, optional
companion, and the animation hooks (`idle`, `swap.slot`/`swap.to`,
`medaforce`). Edit a YAML, rerun `render.py`. Swap a part by pointing
`r_arm` at another part id in `parts/arms_r/`.
