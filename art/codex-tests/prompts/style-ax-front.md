# AX front-sprite style prompt

Derived by looking at official Medabots AX Front sprites (style reference
only). Do not copy official characters, and do not commit or redistribute
the refs in `art/refs/` (gitignored).

Looked at, among the 32 Front GIFs in `art/refs/medabots-ax/all/`:

- AX-Metabee-Front — 92×104, 14 colors, straight-on, both visor lenses
  facing the camera, oversized shoulders, arms spread in a ready pose,
  both feet planted, pale chest
- AX-Tinpet-M-Front — 58×90, 11 colors, slim beginner frame, cylindrical
  helmet, two forward-facing eye lights, small rounded shoulders, arms
  hanging slightly out, feet planted
- AX-Primity_Baby-Front — 90×102, 12 colors, large round head, short
  legs, arms raised out to the sides
- AX-Keithturtle-Front — 94×92, 11 colors, squat tank, wide stance,
  dome head, front visor, huge shoulders
- AX-Saintnurse-Front — 90×94, 11 colors, centered visor window, both
  arms out, short legs, near-symmetric
- AX-Peppercat-Front — 106×96, 13 colors, wider canvas, both arms out,
  front-facing head

Corpus (all 32 Front sprites): canvas width 58–110 (median 90), height
82–116 (median 97), 7–15 unique opaque colors (median 12), fill median
~0.53, already tight-cropped. Front canvases are clearly *wider* than
the Side ones (Side median width 68). Same 1px near-black ink, stepped
cel ramps, and upper-left light as the Side sheet.

Use the style prompt as a reusable prefix. Append a short subject block.
Do not attach official sprites as image references if the goal is an
original character — unless they are clearly labeled style/camera-only
and the prompt forbids copying the character.

Gabs approved the front-view direction and asked for a more
illustrative, exaggerated, slightly comic read: each robot gets ONE
oversized signature trait that is obvious at a glance (example:
Bugadeiro's helmet is a single giant gear), while brand colors / a
tiny simplified brand cue stay.

## Style prompt (verbatim)

```
Game Boy Advance front-view battle sprite, 1:1 pixel art, tight crop, no floor, no drop shadow, transparent background (or flat white if transparency is unavailable).

Canvas: a front-facing portrait sprite about 80–100 pixels wide and 90–110 pixels tall (typical 90×97). Front sprites are wider than the side views. The robot fills the frame; opaque fill is around 50–55% of the canvas. Hard square pixels. No blur, no texture filter, no dithering, no anti-aliasing into the background, no 3D render, no voxel, no modern HD pixel art, no photographic texture.

Pose and camera: FULL FRONT view, facing the camera, orthographic, camera level with the torso. Near-bilateral symmetry. Both feet planted, slightly apart, toes forward or slightly out. Both arms visible, held slightly out from the body in a compact ready pose (not a T-pose, not a wide action lunge, not a 3/4 side view, not a walking side profile). The visor or eyes face the camera as a front window, not a side slit.

Proportions: comic-chunky and slightly exaggerated, still a tight battle sprite. A stack of swappable robot parts — oversized signature head, short barrel torso, huge rounded shoulder caps, arms, pelvis, very short heavy thighs, thick boots. The head (or the signature body part) dominates the silhouette and is about 40–45% of the sprite height. Shoulders are oversized, as wide as or wider than the head. Legs are short and squat; boots are almost as tall as the thigh. Push squash-and-stretch cartoon weight: bigger head, shorter heavier legs, chunkier boots, thicker outline of mass. Not a tall fashion figure, not a slim anime mecha, not a cute plush chibi, not a thin stick body.

Exaggerated signature trait: each robot has exactly ONE oversized signature body-part that reads instantly from a glance, larger than life, baked into the silhouette (for example a helmet that is a single giant gear). That trait should be the first thing you notice. Do not hide it as a tiny badge or a small handheld prop. Keep a simple front visor or face window so it still reads as a robot. Brand colors stay accurate; any brand mark is a tiny simplified color cue, never an official corporate logo or wordmark.

Outline: a 1-pixel dark silhouette around the entire figure, and the same dark ink for inner part seams (visor rim, shoulder/torso join, boot cuffs, finger gaps, chest plate, and the signature trait). Ink is near-black, not always pure black — colors like (16,16,16), (16,16,40), (32,16,16), or (0,0,0). Heavy ink, roughly 15–25% of the opaque pixels.

Shading: cel-shaded, 3–5 stepped tones per material (shadow, mid, light, plus a tiny near-white highlight). Light comes from the upper-left, slightly in front. Highlights sit on the top and slightly left of the helmet, both shoulder caps, the chest, and the thighs; shadows wrap the bottom and the outer/lower edges. Curved rims may use one extra ramp tone as cheap anti-aliasing, never a blur. Surfaces read as flat plastic or hard-metal armor plates.

Palette: 8–14 unique colors total including ink and highlights (aim about 11–12). Snap color channels to multiples of 8, like a Game Boy Advance palette. No gradients, no glow, no drop shadow, no watermark, no text, no official logos.
```

## Subject: Bugadeiro (front, v2)

Callsign **Bugadeiro** (was Fuso). Role: bug-developer. Brand: Claude /
Anthropic orange `#D97757` + cream. Signature trait: the helmet is one
giant gear.

```
Subject: an original compact beginner mechanic robot called Bugadeiro, shown in full front view. Not a beetle, no horns, no pincers, no insect abdomen, no official character likeness. Signature trait: the helmet IS one giant orange gear, a big toothed cog that is the entire head, with a cyan visor window in the hub facing the camera. Rounded oversized shoulders, short heavy legs, cream or ivory chest plate and lower-leg plates. Armor in Claude orange #D97757. One hand holds a magnifier; the other holds a short gold wrench. Unique original design. Comic-chunky proportions.
```

## Subject: Vigia (front)

Role: plantonista (on-call). Brand: Kubernetes `#326CE5` + OpenAI/Codex
black and white. Signature trait: the helmet is one giant warning siren.

```
Subject: an original tanky night-shift sentry robot called Vigia, shown in full front view. Not an official character likeness. Signature trait: the helmet IS one giant warning siren / rotating beacon, oversized, the first thing you notice, with a cyan or pale visor slit in the front of the siren housing. Squat tank body. Armor in Kubernetes blue #326CE5 with OpenAI/Codex black-and-white chest and boot plates. One hand holds a coffee mug; the other holds a small pager. Unique original design. Comic-chunky proportions. No official Kubernetes or OpenAI logos.
```

## Subject: Grafos (front)

Role: SRE Observability. Brand: Grafana `#F46800` + Prometheus `#E6522C`.
Signature trait: the torso is one oversized dashboard screen.

```
Subject: an original scout robot called Grafos, shown in full front view. Not an official character likeness. Signature trait: the entire torso IS one oversized Grafana-style dashboard screen, a big rectangular monitor with a dark face and a simple orange sparkline, Grafana-orange bezel, the first thing you notice. Armor in Grafana orange #F46800 with Prometheus red #E6522C shoulder or boot accents. Compact support/scout body, huge rounded shoulders, short heavy legs, a simple visor on the helmet. One hand may hold a small telescope. Unique original design. Comic-chunky proportions. No official Grafana or Prometheus logos.
```

## Subject: Helm (front)

Role: kagent helpers. Brand: kagent / Helm navy `#0F1689` + gold.
Signature trait: the helmet is one giant ship's helm wheel.

```
Subject: an original compact helper robot called Helm, shown in full front view. Not an official character likeness. Signature trait: the helmet IS one giant ship's helm / steering wheel, a big navy-and-gold wheel that is the entire head, with a cyan visor in the hub, the first thing you notice. Armor in kagent/Helm navy #0F1689 with gold accents. Short heavy legs, oversized rounded shoulders, compact hover-helper mass but feet still readable. Unique original design. Comic-chunky proportions. No official Helm or Kubernetes logos, no copyrighted ship-wheel trademark, just a simple eight-spoke wheel.
```

## Subject: Forasteiro (front)

Role: A2A / ACP visitor. Brand: A2A / Cursor black and white.
Signature trait: the helmet is one large circular portal hoop.

```
Subject: an original lean outsider robot called Forasteiro, shown in full front view. Not an official character likeness. Signature trait: the helmet IS one large circular portal / gateway hoop with a visor or face in the center of the ring, the first thing you notice, like a visitor stepping in from another protocol. Armor in Cursor black, charcoal, and white, dark-first, not a white wash. Compact but slightly leaner comic-chunky body, oversized shoulders, short heavy legs. Unique original design. No official Cursor or A2A logos.
```

## Subject: Jerônimo (front)

Role: São Jerônimo, RAG / MCP elder. Palette: saintly ivory and gold,
plus a tiny simplified MCP mark. Signature trait: the helmet is one
great open book.

```
Subject: an original elder scholar robot called Jerônimo, shown in full front view. Not an official character likeness, not a religious icon copy. Signature trait: the helmet IS one great open book, two ivory pages with gold edges forming the whole head, a visor in the gutter, the first thing you notice. Ivory and gold armor, short heavy elder legs, oversized rounded shoulders. One hand holds a scroll or a closed book. A tiny simplified MCP mark on the chest plate, not an official logo. Unique original design. Comic-chunky proportions.
```
