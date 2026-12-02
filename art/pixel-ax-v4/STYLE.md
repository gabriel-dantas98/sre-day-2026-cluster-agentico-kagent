# AX side-sprite style spec (v4)

Medidas de estilo tiradas de sprites laterais de Medabots AX.
Esses arquivos de referência não estão neste repositório. Não copie personagem oficial.

Gabs’s compact orange/red example GIF was attached in the parent chat
(`…ad873cdb.gif`, described as ~90px, big round shoulders, gold head
crest, visor). This subagent could not open that private attachment;
the description is folded in below. Re-drop it into the workspace if
you want it measured byte-for-byte.

## Canvas

- Tight crop, no padding, no drop shadow. Sprite fills the frame.
- Width **46–94** px (median **68**). Height **86–112** px (median **100**).
- Target for our sprites: **64–96 × ~100** (about 70×100 is typical).
- Fill (opaque / canvas) median **~0.55**.

## View and proportions

- 3/4 side view, facing **right**.
- Rear arm/leg on the left of the frame, front tool on the right.
- Large head (~35–45% of height). Short, slightly crouched legs.
- Chunky, overlapping parts (shoulders can be big and round).
- Gold forehead disc / crest and a visor are common language.
- Gabs example mass: compact, orange/red armor, round shoulders, gold
  crest, visor, around 90 px tall.

## Color

- **7–15** unique opaque colors (median **11**). Aim **12–16** including ink.
- Channels are almost always **multiples of 8** (GBA palette).
- 4–5 tones per material (shadow → mid → light → a small near-white highlight).
- Ink/outline is not always pure black: `(16,16,16)`, `(16,16,40)`,
  `(32,16,16)`, or `(0,0,0)`. The same dark is reused as inner creases.
- Highlight examples: `(232,248,232)`, `(224,240,248)`, `(240,248,248)`.

## Outline and light

- 1 px dark silhouette outline; heavy ink usage (often 15–30% of opaque pixels).
- Light from the **upper-left / slightly front**. Highlights on top-left
  of heads, chests, thighs; shadows wrap bottom-right.
- Limited AA: extra ramp tones on curved rims, not a blur.

## Animation

- Wiki GIFs are **single-frame stills** (GCE delay tag 20 cs / 200 ms).
- Idle, if we add one later, should be an original 4-frame bob at 200 ms.

## Bugadeiro (test subject)

Callsign **Bugadeiro** (was Fuso). Role: bug-developer.
Palette: Claude / Anthropic orange `#D97757` + cream, cyan visor.
Gear: wrench medal, magnifier (rear), wrench (front).
Mass language: compact beginner biped (Primity Baby / Tinpet-M), **not** a beetle.
