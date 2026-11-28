# Draft — Bugadeiro sobe o nginx

Ainda não aprovado. Não commitar. Não acrescentar à skill `agent-scenes` até o OK do Gabs.

- Cena: `nginx`
- Slides: 18–19 (alvo: 19 · Conversa 1: sobe um nginx)
- Arquivo: `slides/deck/assets/scenes/nginx/nginx-draft.png`
- Método: Codex CLI `codex exec --enable image_generation --approve-for-me`, tool built-in `image_gen` (login ChatGPT), orquestrador `gpt-6-astra`
- Referências `-i`: `slides/deck/assets/agents/bug-developer.png`
- Saída pedida: 16:9, visual Operator (fundo `#09080d`, âmbar `#dea627`), sem texto nem logos

## Prompt exato de `image_gen`

```
16:9 landscape illustration, 1920x1080, slide-ready, tight cinematic crop, no border, no frame, no letterboxing.

Operator talk look: deep dark background #09080d with a faint darker-violet #111018 ground plane or void; thin hairline accents and section lines in amber #dea627; clean isometric / slight 3/4 technical-illustration feel; sparse, readable, not cluttered chaos. Lighting from the upper-left, slight front. Cel-shaded hard surfaces, not photoreal, not 3D CGI path-traced, not watercolor, not anime, not noisy concept-art grit.

The robot characters must match the attached pixel-art mascots exactly in identity: comic-chunky squat battle-robot proportions, oversized signature heads, huge rounded shoulders, short heavy legs, thick boots, 1-pixel-like near-black ink outlines, 3-5 step cel shading, plastic/hard-metal armor. Characters stay clearly readable and fairly large in the frame (not tiny ants). Only the characters named in the composition may appear. No official logos or wordmarks on anyone.

No text, no letters, no digits, no watermark, no caption, no UI chrome, no official corporate logos, no Docker wordmark, no GitHub mark, no Argo mark, no Helm trademark, no Kubernetes mark, no Prometheus or Grafana wordmark.

Characters:
- Bugadeiro (creator / mechanic): Claude-orange #D97757 armor, cream/ivory chest and boot plates, helmet IS one giant orange toothed gear with a cyan visor in the hub. Holds a gold magnifier and/or a short gold wrench.

Dedicated hero scene of Bugadeiro creating a small web stack, as if answering "spin up an nginx for me."

Characters present: one main Bugadeiro in the foreground, plus one smaller copy helping in parallel, both matching the attached orange gear-helmet mascot.

Setting: a clean isometric workshop platform in the dark void. They are assembling a compact generic web-server: a plain shipping-crate "pod" with a simple white/cream front plate (BLANK — no letters, no words, no "nginx" mark), a small service pipe or portal, and a ConfigMap-like cartridge or page-plate being slotted into the crate. Sparks from a wrench, a magnifier inspecting the joint. Amber hairline edges.

Composition: 3/4 isometric, Bugadeiro large in the left-center of the 16:9 frame, the web-stack on the right, lots of dark negative space. Not a crowd, not the whale scene. Calm, precise, constructive mood.
```
