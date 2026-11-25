# AX side-sprite style prompt

Derived by looking at official Medabots AX Side sprites (style reference
only). Do not copy official characters, and do not commit or redistribute
the refs in `art/refs/` (gitignored).

Looked at, among the 32 Side GIFs in `art/refs/medabots-ax/all/`:

- AX-Metabee-Side — 66×108, 14 colors, compact fighter, oversized round
  shoulders, visor on the facing side, pale chest, front tool on the right,
  rear tool on the left, walking stance
- AX-Tinpet-M-Side — 46×92, 11 colors, slim beginner frame, cylindrical
  helmet and visor, small boxy shoulders, one arm reaching forward
- AX-Primity_Baby-Side — 62×104, 12 colors, large rounded head, gold cap,
  short legs, very compact mass
- AX-Keithturtle-Side — 68×92, 11 colors, squat tank, dome head + visor,
  huge round shoulders, wide heavy lower body
- AX-NinNinja-Side — 66×92, 11 colors, leaner stack, still 1px ink and
  stepped ramps, front arm thrust right
- AX-Peppercat-Side — 70×100, 13 colors, rounded shoulder caps, visor,
  3/4 walk cycle
- AX-Knight_Armor-Side — 70×102, 9 colors, heavier ink, chunky plates
- AX-Saintnurse-Side — 50×94, 11 colors, narrow canvas, large head, short
  crouched legs, visor window

Corpus (all 32 Side sprites): canvas width 46–94 (median 68), height 86–112
(median 100), already tight-cropped (bbox = canvas), 7–15 unique opaque
colors (median 11), fill median ~0.55. Light is most often from the
upper-left. Wiki GIFs are single-frame stills with real alpha.

Use the style prompt as a reusable prefix. Append a short subject block.
Do not attach official sprites as image references if the goal is an
original character — the point is to carry the *visual idea* in text.

## Style prompt (verbatim)

```
Game Boy Advance battle sprite, 1:1 pixel art, tight crop, no floor, no drop shadow, transparent background (or flat white if transparency is unavailable).

Canvas: a portrait sprite about 64–80 pixels wide and 92–108 pixels tall (typical 68×100). The robot fills the frame; opaque fill is around 55% of the canvas. Hard square pixels. No blur, no texture filter, no dithering, no anti-aliasing into the background, no 3D render, no voxel, no modern HD pixel art, no photographic texture.

Pose and camera: 3/4 side view facing right, orthographic, camera level with the torso. Slightly crouched walking stance: the front (right) boot is forward, the rear (left) leg is back. The rear arm and any back-mounted tool sit on the left of the frame; the front arm or hand-tool occupies the right.

Proportions: a stack of chunky swappable robot parts — head, short barrel torso, oversized shoulder caps, arms, pelvis, short thighs, thick boots. The head is large, about one-third of the sprite height, a rounded or softly boxy helmet with a hard silhouette. A visor slit or single eye window sits on the facing (right) side of the head. Shoulder caps are oversized, as wide as or wider than the head, round or softly boxy, sitting on top of the arms. The torso is short and barrel-like, often with a contrasting chest plate. Legs are short compared with the head; boots are almost as tall as the thigh, with a blocky sole. The whole figure is compact and heavy, not a tall fashion figure, not a front-facing chibi T-pose, not a thin stick body.

Outline: a 1-pixel dark silhouette around the entire figure, and the same dark ink for inner part seams (visor rim, shoulder/torso join, boot cuffs, finger gaps). Ink is near-black, not always pure black — colors like (16,16,16), (16,16,40), (32,16,16), or (0,0,0). Heavy ink, roughly 15–25% of the opaque pixels.

Shading: cel-shaded, 3–5 stepped tones per material (shadow, mid, light, plus a tiny near-white highlight). Light comes from the upper-left, slightly in front. Highlights sit on the top-left of the helmet, shoulder caps, chest, and thighs; shadows wrap the bottom and the right/rear side. Curved rims may use one extra ramp tone as cheap anti-aliasing, never a blur. Surfaces read as flat plastic or hard-metal armor plates.

Palette: 8–14 unique colors total including ink and highlights (aim about 11). Snap color channels to multiples of 8, like a Game Boy Advance palette. No gradients, no glow, no drop shadow, no watermark, no text, no logo.
```

## Subject: Bugadeiro

Append this after the style prompt. Original character for the SRE Day talk.
Do not generate a beetle, and do not copy any official Medabot.

```
Subject: an original compact beginner mechanic robot called Bugadeiro. Not a beetle, no horns, no pincers, no insect abdomen, no official character likeness. Rounded shoulders, short crouched legs, a helmet with a cyan visor slit and a small gold wrench-shaped forehead medal. Armor in Claude orange #D97757 with cream or ivory chest and lower-leg plates. The rear (left) hand holds a magnifier; the front (right) hand holds a short wrench. Unique original design.
```

## Subject: Metabee calibration (check only, do not ship)

A quick test that the style prompt can hit the AX look. Not a talk asset.
Do not commit or redistribute if it reads as an official character.

```
Subject: a compact beetle-like battle robot used only as a style calibration. Gold-orange helmet with a small green visor, pale chest plate, oversized round yellow-orange shoulders, a gun-like front arm on the right and a rear tool on the left, short chunky yellow-orange legs with pale knee and boot plates. 3/4 side view facing right.
```
