# Draft — Vigia percebe o PromQL inválido

Ainda não aprovado. Não commitar. Não acrescentar à skill `agent-scenes` até o OK do Gabs.

- Cena: `promql-quebrado`
- Slides: 23–25 (alvo: 25 · O Vigia percebe)
- Arquivo: `slides/deck/assets/scenes/promql-quebrado/promql-quebrado-draft.png`
- Método: Codex CLI `codex exec --enable image_generation --approve-for-me`, tool built-in `image_gen` (login ChatGPT), orquestrador `gpt-6-astra`
- Referências `-i`: `slides/deck/assets/agents/plantonista.png`
- Saída pedida: 16:9, visual Operator (fundo `#09080d`, âmbar `#dea627`), sem texto nem logos

## Prompt exato de `image_gen`

```
16:9 landscape illustration, 1920x1080, slide-ready, tight cinematic crop, no border, no frame, no letterboxing.

Operator talk look: deep dark background #09080d with a faint darker-violet #111018 ground plane or void; thin hairline accents and section lines in amber #dea627; clean isometric / slight 3/4 technical-illustration feel; sparse, readable, not cluttered chaos. Lighting from the upper-left, slight front. Cel-shaded hard surfaces, not photoreal, not 3D CGI path-traced, not watercolor, not anime, not noisy concept-art grit.

The robot characters must match the attached pixel-art mascots exactly in identity: comic-chunky squat battle-robot proportions, oversized signature heads, huge rounded shoulders, short heavy legs, thick boots, 1-pixel-like near-black ink outlines, 3-5 step cel shading, plastic/hard-metal armor. Characters stay clearly readable and fairly large in the frame (not tiny ants). Only the characters named in the composition may appear. No official logos or wordmarks on anyone.

No text, no letters, no digits, no watermark, no caption, no UI chrome, no official corporate logos, no Docker wordmark, no GitHub mark, no Argo mark, no Helm trademark, no Kubernetes mark, no Prometheus or Grafana wordmark.

Characters:
- Vigia (on-call investigator): Kubernetes-blue #326CE5 armor, white/black chest and boot plates, helmet IS one giant red warning siren/beacon with a cyan visor slit. Holds a coffee mug and/or a small pager.

Dedicated hero scene of Vigia catching a hidden broken metric-rule while the GitOps cabinet still looks healthy.

Characters present: one main Vigia matching the attached blue sentry mascot with the giant red siren helmet, now lit/active. He is inspecting a cracked amber formula-pipe or a snapped gauge (the invalid rule), coffee set aside, pager glowing.

Setting: contrast is the point. On one side, a tidy GitOps cabinet or sync-chest shows a deceptively calm green healthy lamp (a simple round lamp, no logo, no text) — everything looks Synced. On the other, Vigia has found the real problem: a broken/cracked rule-pipe, a warning-event spark, and an unspooling operator log as abstract glowing tape with NO letters or digits. The rule is missing from a hollow empty frame where a gauge should be.

Composition: 3/4 isometric, Vigia large in the center-right, the false-green cabinet on the left, the broken pipe under his inspection. Tense, investigative, still clean and slide-readable. Not the whale.
```
