# Draft — Evento → Argo Events → Vigia

Status: rascunho **pendente**. O `image_gen` do Codex bateu no limite de uso do ChatGPT no meio da leva (mensagem: tentar de novo às 23:34 no fuso da conta). O prompt abaixo já está pronto para rerodar.

Ainda não aprovado. Não commitar. Não acrescentar à skill `agent-scenes` até o OK do Gabs.

- Cena: `argo-events`
- Slides: 29b (alvo: 29b · Com Argo Events)
- Arquivo: `slides/deck/assets/scenes/argo-events/argo-events-draft.png`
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

Dedicated scene of an event-driven wake-up: a configuration change triggers a relay, which wakes Vigia, who starts investigating. This is an event, not a polling schedule.

Characters present: one main Vigia matching the attached blue siren-helmet mascot, siren just lighting up, stepping forward from rest into investigation (coffee still in one hand). No other agent types.

Setting / flow, left to right across the 16:9 frame:
1) Left: a generic configuration tile or plate being placed or flipped (a ConfigMap-like cartridge, blank, no text) — the event.
2) Center: a pulse of amber light traveling through a simple sensor-relay / bow-shaped node (original mechanical relay, NOT the official Argo logo, no ship marks, no wordmark).
3) Right: the pulse reaches Vigia and his siren comes alive.

Clean isometric technical-illustration, strong left-to-right reading, dark void, amber hairline energy. Sparse and diagram-like but still a scene, not a UI mock, no labels, no digits. Not the whale.
```
