# Medabots AX side-view sprite references (v3)

**Local style reference only. Do not redistribute. Do not commit the GIFs.**
The files in `art/refs/medabots-ax/` are copyrighted *Medabots AX* (GBA)
battle sprites, pulled from the Medapedia wiki. They are here so we can
study canvas size, shading ramps, outlines, light direction and pose —
not to copy Metabee, Rokusho, or any official Medabot.

Category: https://medarot.meowcorp.us/wiki/Category:Medarot_sprites_from_Medabots_AX

The GIF that set the v3 bar: https://medarot.meowcorp.us/wiki/File:AX-Metabee-Side.gif
Direct file: https://medarot.meowcorp.us/w/images/7/78/AX-Metabee-Side.gif

## What these files actually are

All downloaded Side/Front GIFs are **single-frame stills** (GIF89a, 16-color
global palette, 1 transparent index, one image block, GCE delay tag of
**20 cs / 200 ms**). Pillow and ffmpeg agree: they are not idle loops.
In-game AX battle idles exist, but the wiki only hosts the standing pose.
Our idle is an original 4-frame bob at that same 200 ms timing.

## Measurements (Side GIFs, 32 files + Tinpet)

| Property | Observation |
|---|---|
| Canvas | Tight crop, no padding. Width **46–94** px (typical **60–72**), height **86–112** px (typical **94–108**). Metabee Side is **66×108**. God Emperor Side is the widest at **94×108**. Tinpet-M is the slimmest at **46×92**. |
| View | 3/4 side view, characters face **right**. Rear arm/leg on the left of the sprite, front tool on the right. |
| Frames | 1 (still). Duration tag 200 ms. |
| Palette | **9–14 unique opaque colors** per sprite (GBA-like, channels mostly multiples of 8). |
| Ramps | **4–5 tones per material** (deep shadow, shade, mid, light, a small near-white/yellow highlight blob). |
| Outline | 1 px dark outline on the silhouette. Outline is not always pure black: `(16,16,16)`, `(16,16,40)`, `(32,16,16)`, or `(0,0,0)`. The same dark is reused as inner creases / part seams. Heavy ink usage (hundreds of outline pixels). |
| Light | From the **upper-left / slightly front**. Highlights sit on the top-left of heads, chests and thighs; shadows wrap the bottom-right and the far side of forms. |
| Volume | Pre-rendered 3D look, not flat cel. Chests and heads read as spheres/ovoids (terminator + specular cap). Limbs are cylindrical. |
| Anti-alias | Limited. Intermediate ramp tones appear on curved rims (from the 3D render), not a blur filter. Edges stay pixel-crisp. |
| Proportions | Large head (often ~35–45% of height). Short, slightly crouched legs. Chunky swappable arms. Medal sometimes visible as a gold disc on the forehead. Feet plant on the bottom edge of the canvas. |
| Transparency | Index transparency, no drop shadow under the feet. |

### Example ramps (Metabee Side, style study only — do not copy the beetle)

Yellow-gold armor: `(176,88,0)` → `(240,128,0)` → `(248,168,0)` → `(248,208,0)`
Blue-white chest: `(0,48,88)` → `(88,96,184)` → `(144,168,192)` → `(184,208,208)` → `(232,248,232)`
Ink: `(16,16,16)` and a warmer dark `(32,16,16)`
A few green visor pixels: `(32,120,32)` / `(16,168,48)` / `(24,208,160)`

## Per-agent closest archetypes (style only)

Official silhouettes are **not** copied. These refs guided mass, stance and
part language only. Our callsigns, gear and v1/v2 color identities stay.

| Agent | Callsign | Role archetype | Closest AX refs (style) | What we took |
|---|---|---|---|---|
| bug-developer | Fuso | Beginner / compact biped apprentice | **Primity Baby**, **Tinpet-M** | Large simple head, short clean limbs, starter stance. *Not* a beetle (no Metabee horns/shell). |
| plantonista | Vigia | Tank / heavy sentry | **Knight Armor**, **Keithturtle** | Broad armor, wide planted stance, crest/plume language (our siren), a “shield” mass (our pager). |
| sre-observability | Grafos | Support / scout / ranged | **Shoot Spider**, **Saintnurse** | Sensor/scope mass on the head, support body, a forward scanning tool, readable chest instrument. |
| kagent-helpers | Helm | Compact / helm helper | **Sailor-Multi** | Smaller silhouette, decorative headgear, agile stance. Ours hovers and keeps the helm-wheel + buddy. |
| a2a-visitor | Forasteiro | Ninja / outsider | **NinNinja**, **Le Villain** | Lean traveler, unusual head/hat mass, a forward gadget, a cloak/cape panel. Not a copy of either costume. |
| sao-jeronimo | Jerônimo | Elder / scholar | **God Emperor**, **DonDoguu** | Ornate dignified volume, taller/wider presence, robe-like lower mass, room for a companion. |

## Files downloaded (44)

Side GIFs for every character in the category plus Front views of the
archetype set and both Tinpets. Direct URLs follow MediaWiki hash paths
under https://medarot.meowcorp.us/w/images/ …

Resolved via the wiki API (`action=query&prop=imageinfo`) on 2026-11-25.

### Side

- https://medarot.meowcorp.us/wiki/File:AX-Acehorn-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Arcbeetle-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Belzelga-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Bluesdog-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Crimson_King-Side.gif (wiki title may use a space: `AX-Crimson King-Side.gif`)
- https://medarot.meowcorp.us/wiki/File:AX-DonDoguu-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Empress_Patra-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Flame_Tisara-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Frappe-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-God_Emperor-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-HellPhoenix-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Ka_O_Lantern-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Kanehachi_Mk2-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Keithturtle-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Knight_Armor-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Le_Villain-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Marine_Killer-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Metabee-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-NinNinja-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Peppercat-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Primity_Baby-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Pure_Mermaid-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Pururun_Jelly-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Rokusho-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Sailor-Multi-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Saintnurse-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Shoot_Spider-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Smilodonad-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Tinpet-F-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Tinpet-M-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Warbonnet-Side.gif
- https://medarot.meowcorp.us/wiki/File:AX-Yuchitang-Side.gif

### Front (archetype set + Tinpets)

- https://medarot.meowcorp.us/wiki/File:AX-God_Emperor-Front.gif
- https://medarot.meowcorp.us/wiki/File:AX-Keithturtle-Front.gif
- https://medarot.meowcorp.us/wiki/File:AX-Knight_Armor-Front.gif
- https://medarot.meowcorp.us/wiki/File:AX-Metabee-Front.gif
- https://medarot.meowcorp.us/wiki/File:AX-NinNinja-Front.gif
- https://medarot.meowcorp.us/wiki/File:AX-Peppercat-Front.gif
- https://medarot.meowcorp.us/wiki/File:AX-Primity_Baby-Front.gif
- https://medarot.meowcorp.us/wiki/File:AX-Sailor-Multi-Front.gif
- https://medarot.meowcorp.us/wiki/File:AX-Saintnurse-Front.gif
- https://medarot.meowcorp.us/wiki/File:AX-Tinpet-F-Front.gif
- https://medarot.meowcorp.us/wiki/File:AX-Tinpet-M-Front.gif

## Our v3 output

Original designs only, locked to v1/v2 callsigns and color identities, drawn
as AX-style 3/4 side battle sprites with 4–5 tone ramps, dark outlines and
a 4×200 ms idle. Outputs live in `art/pixel-ax/` and `art/grid-v3.png` /
`art/grid-v3.gif`.


## Brand colors and emblems

Each bot carries a tiny few-pixel mark (medal and/or chest/shoulder badge)
and a body ramp locked to its tool brand. Marks are simplified pixel stamps,
not official vector logos.

| Bot | Brand | Locked ramp (snapped to ×8) | Source hex |
|---|---|---|---|
| Fuso | Claude / Anthropic | `cl` + cream `cr` | #D97757 |
| Vigia | Kubernetes + OpenAI/Codex | `k8` + `oa` (B/W) | #326CE5 |
| Grafos | Grafana + Prometheus | `gf` + `pr` | #F46800 / #E6522C |
| Helm | kagent / Helm | `hm` navy | #0F1689 |
| Forasteiro | A2A / Cursor | `cw` black-white | — |
| Jerônimo | MCP / RAG | saintly `ivo`/`gld` + `mcp` badge | — |

Edits go in `bots/<callsign>.yaml`. See `EDITING.md`.
