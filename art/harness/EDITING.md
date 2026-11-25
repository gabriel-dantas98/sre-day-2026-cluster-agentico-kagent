# Editing v3 AX-style bots

Each bot is **one YAML file**. The renderer is pure: same spec always
produces the same PNG/GIF (no randomness). Colors must be names from
`palette-ax.json` (or aliases in the bot file that point at those names).

v2 front/exploded sprites are unchanged: `python3 render.py`.

## Commands

```bash
cd /workspace/sre-day-2026/art/harness

python3 render_ax.py Fuso          # one bot (callsign, stem, or id)
python3 render_ax.py vigia
python3 render_ax.py bug-developer

python3 render_ax.py --all         # all six + grid-v3 + compare
python3 render_ax.py --all --hash  # also verify RGBA hashes are stable
```

Outputs land in `art/pixel-ax/` and `art/grid-v3.png` / `art/grid-v3.gif`.

## Tweak a color (one line)

In the bot’s YAML, `palette` maps aliases used by the shapes. To recolor
Fuso’s armor from Claude orange to the locked yellow ramp:

```yaml
# art/harness/bots/fuso.yaml
palette:
  body: cl      # change this to yel
```

Then `python3 render_ax.py Fuso`.

To change the actual orange, edit the `cl0`–`cl4` entries in
`palette-ax.json` (GBA-like multiples of 8) — that updates every bot
that uses the `cl` ramp.

## Tweak a part (one line)

Parts are listed back-to-front. Each shape is one line. Examples:

```yaml
# move Fuso’s Claude chest badge
- {type: badge, c: [58, 58], kind: claude}

# thicken a thigh (change r)
- {type: capsule, a: [40, 82], b: [30, 100], r: 7.2, ramp: body, a_pose_y: bob}

# swap Jerônimo’s shoulder mark
- {type: badge, c: [38, 48], kind: mcp}

# swap the forehead medal icon (claude, k8s, grafana, helm, cursor, book, …)
- {type: medal, c: [44, 16], icon: claude, ramp: accent, pose_y: head}
```

Idle motion lives under `idle.channels` (four frames, 200 ms). `pose_y: bob`
on a part bobs the whole layer; `a_pose_y: bob` on a planted leg only
moves the hip end, so the foot stays on the ground. Helm’s hover gap is
`motion.lift`.

## File map

| Path | What |
|---|---|
| `bots/<callsign>.yaml` | One bot: palette aliases, parts, idle, emblem |
| `bots/index.yaml` | Grid order |
| `palette-ax.json` | Locked shared colors / 4–5 tone ramps |
| `render_ax.py` | Pure spec → PNG/GIF/WebM + grid |
| `SOURCES-ax.md` | AX style measurements + brand notes |
| `../pixel-ax/` | Rendered sprites, idles, compare sheet |
| `../grid-v3.png` / `.gif` | Talk grid |
| `../refs/medabots-ax/` | Gitignored official AX stills (style only) |
