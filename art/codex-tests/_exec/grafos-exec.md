# Task

You have exactly one job. Use your built-in `image_gen` tool (ChatGPT login; do not require OPENAI_API_KEY; do not use the CLI fallback `scripts/image_gen.py`) to generate a single front-view pixel-art battle sprite of our original robot Grafos.

The attached image is a STYLE ANCHOR only (front-view, comic-chunky GBA-like pixel robot, 1px-ish ink, cel shading, compact ready pose, transparent or clean background). Do NOT copy that robot's gear helmet, orange colors, cream chest, magnifier, or wrench. This is a different original character. Match the style, proportions, camera, and finish — not the identity.

Do not copy any official Medabot or trademarked character. Do not render official corporate logos or wordmarks. Do not commit. Do not edit unrelated files. Do not start other work. If the built-in `image_gen` tool is unavailable, say so clearly and stop.

After the image is generated, copy the selected PNG (preserve alpha if present; if the tool returns JPG, convert to PNG) into this exact path:

`/workspace/sre-day-2026/art/codex-tests/grafos-front/grafos-front-v1-raw.png`

Then reply with the saved path and a one-paragraph visual description. Stop.

# image_gen prompt (use this verbatim, including the subject block)

Game Boy Advance front-view battle sprite, 1:1 pixel art, tight crop, no floor, no drop shadow, transparent background (or flat white if transparency is unavailable).

Canvas: a front-facing portrait sprite about 80–100 pixels wide and 90–110 pixels tall (typical 90×97). Front sprites are wider than the side views. The robot fills the frame; opaque fill is around 50–55% of the canvas. Hard square pixels. No blur, no texture filter, no dithering, no anti-aliasing into the background, no 3D render, no voxel, no modern HD pixel art, no photographic texture.

Pose and camera: FULL FRONT view, facing the camera, orthographic, camera level with the torso. Near-bilateral symmetry. Both feet planted, slightly apart, toes forward or slightly out. Both arms visible, held slightly out from the body in a compact ready pose (not a T-pose, not a wide action lunge, not a 3/4 side view, not a walking side profile). The visor or eyes face the camera as a front window, not a side slit.

Proportions: comic-chunky and slightly exaggerated, still a tight battle sprite. A stack of swappable robot parts — oversized signature head, short barrel torso, huge rounded shoulder caps, arms, pelvis, very short heavy thighs, thick boots. The head (or the signature body part) dominates the silhouette and is about 40–45% of the sprite height. Shoulders are oversized, as wide as or wider than the head. Legs are short and squat; boots are almost as tall as the thigh. Push squash-and-stretch cartoon weight: bigger head, shorter heavier legs, chunkier boots, thicker outline of mass. Not a tall fashion figure, not a slim anime mecha, not a cute plush chibi, not a thin stick body.

Exaggerated signature trait: each robot has exactly ONE oversized signature body-part that reads instantly from a glance, larger than life, baked into the silhouette (for example a helmet that is a single giant gear). That trait should be the first thing you notice. Do not hide it as a tiny badge or a small handheld prop. Keep a simple front visor or face window so it still reads as a robot. Brand colors stay accurate; any brand mark is a tiny simplified color cue, never an official corporate logo or wordmark.

Outline: a 1-pixel dark silhouette around the entire figure, and the same dark ink for inner part seams (visor rim, shoulder/torso join, boot cuffs, finger gaps, chest plate, and the signature trait). Ink is near-black, not always pure black — colors like (16,16,16), (16,16,40), (32,16,16), or (0,0,0). Heavy ink, roughly 15–25% of the opaque pixels.

Shading: cel-shaded, 3–5 stepped tones per material (shadow, mid, light, plus a tiny near-white highlight). Light comes from the upper-left, slightly in front. Highlights sit on the top and slightly left of the helmet, both shoulder caps, the chest, and the thighs; shadows wrap the bottom and the outer/lower edges. Curved rims may use one extra ramp tone as cheap anti-aliasing, never a blur. Surfaces read as flat plastic or hard-metal armor plates.

Palette: 8–14 unique colors total including ink and highlights (aim about 11–12). Snap color channels to multiples of 8, like a Game Boy Advance palette. No gradients, no glow, no drop shadow, no watermark, no text, no official logos.

Subject: an original scout robot called Grafos, shown in full front view. Not an official character likeness. Signature trait: the entire torso IS one oversized Grafana-style dashboard screen, a big rectangular monitor with a dark face and a simple orange sparkline, Grafana-orange bezel, the first thing you notice. Armor in Grafana orange #F46800 with Prometheus red #E6522C shoulder or boot accents. Compact support/scout body, huge rounded shoulders, short heavy legs, a simple visor on the helmet. One hand may hold a small telescope. Unique original design. Comic-chunky proportions. No official Grafana or Prometheus logos.
