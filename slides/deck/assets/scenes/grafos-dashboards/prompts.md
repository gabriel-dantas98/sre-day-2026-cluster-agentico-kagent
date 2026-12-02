# Draft — Grafos confirma a nova evidência

Status: rascunho **pendente**. O `image_gen` do Codex bateu no limite de uso do ChatGPT no meio da leva (mensagem: tentar de novo às 23:34 no fuso da conta). O prompt abaixo já está pronto para rerodar.

Ainda não aprovado. Não commitar. Não acrescentar à skill `agent-scenes` até o OK do Gabs.

- Cena: `grafos-dashboards`
- Slides: 27, 30 (alvo: 27 · Nova evidência)
- Arquivo: `slides/deck/assets/scenes/grafos-dashboards/grafos-dashboards-draft.png`
- Método: Codex CLI `codex exec --enable image_generation --approve-for-me`, tool built-in `image_gen` (login ChatGPT), orquestrador `gpt-6-astra`
- Referências `-i`: `slides/deck/assets/agents/sre-observability.png`
- Saída pedida: 16:9, visual Operator (fundo `#09080d`, âmbar `#dea627`), sem texto nem logos

## Prompt exato de `image_gen`

```
16:9 landscape illustration, 1920x1080, slide-ready, tight cinematic crop, no border, no frame, no letterboxing.

Operator talk look: deep dark background #09080d with a faint darker-violet #111018 ground plane or void; thin hairline accents and section lines in amber #dea627; clean isometric / slight 3/4 technical-illustration feel; sparse, readable, not cluttered chaos. Lighting from the upper-left, slight front. Cel-shaded hard surfaces, not photoreal, not 3D CGI path-traced, not watercolor, not anime, not noisy concept-art grit.

The robot characters must match the attached pixel-art mascots exactly in identity: comic-chunky squat battle-robot proportions, oversized signature heads, huge rounded shoulders, short heavy legs, thick boots, 1-pixel-like near-black ink outlines, 3-5 step cel shading, plastic/hard-metal armor. Characters stay clearly readable and fairly large in the frame (not tiny ants). Only the characters named in the composition may appear. No official logos or wordmarks on anyone.

No text, no letters, no digits, no watermark, no caption, no UI chrome, no official corporate logos, no Docker wordmark, no GitHub mark, no Argo mark, no Helm trademark, no Kubernetes mark, no Prometheus or Grafana wordmark.

Characters:
- Grafos (observability): Grafana-orange #F46800 armor with Prometheus-red #E6522C shoulders or boots, the entire torso IS one oversized dark dashboard screen with a simple orange sparkline and an orange bezel, simple visor helmet, may hold a small telescope.

Dedicated hero scene of Grafos in an observability bay, confirming that a metric rule now loads and an alert is active — the "new evidence" after the fix.

Characters present: one main Grafos matching the attached orange dashboard-torso mascot, plus one smaller copy at a second panel, both working in parallel. The main Grafos aims a small telescope at a wall of gauges; his torso-screen shows a simple rising orange sparkline (no digits, no letters).

Setting: a dark isometric observability room / bay, walls of abstract monitors with sparklines, bar ticks, and circular gauges — all unlabeled, no text, no numbers. A newly lit amber/orange alert beacon is active (not a disaster panic, a clear confirmed signal). Hairline amber section lines. Clean, triumphant, precise.

Composition: Grafos large in the left-center, dashboard wall filling the right, 3/4 isometric, plenty of dark negative space. Not the whale, no other agent types.
```
