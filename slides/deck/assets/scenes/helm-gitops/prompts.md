# Draft — Helm e o GitOps (instalar = sync)

Status: rascunho **pendente**. O `image_gen` do Codex bateu no limite de uso do ChatGPT no meio da leva (mensagem: tentar de novo às 23:34 no fuso da conta). O prompt abaixo já está pronto para rerodar.

Ainda não aprovado. Não commitar. Não acrescentar à skill `agent-scenes` até o OK do Gabs.

- Cena: `helm-gitops`
- Slides: 09, 12, 30 (alvo: 12 · Instalar = sync)
- Arquivo: `slides/deck/assets/scenes/helm-gitops/helm-gitops-draft.png`
- Método: Codex CLI `codex exec --enable image_generation --approve-for-me`, tool built-in `image_gen` (login ChatGPT), orquestrador `gpt-6-astra`
- Referências `-i`: `slides/deck/assets/agents/sre.png`
- Saída pedida: 16:9, visual Operator (fundo `#09080d`, âmbar `#dea627`), sem texto nem logos

## Prompt exato de `image_gen`

```
16:9 landscape illustration, 1920x1080, slide-ready, tight cinematic crop, no border, no frame, no letterboxing.

Operator talk look: deep dark background #09080d with a faint darker-violet #111018 ground plane or void; thin hairline accents and section lines in amber #dea627; clean isometric / slight 3/4 technical-illustration feel; sparse, readable, not cluttered chaos. Lighting from the upper-left, slight front. Cel-shaded hard surfaces, not photoreal, not 3D CGI path-traced, not watercolor, not anime, not noisy concept-art grit.

The robot characters must match the attached pixel-art mascots exactly in identity: comic-chunky squat battle-robot proportions, oversized signature heads, huge rounded shoulders, short heavy legs, thick boots, 1-pixel-like near-black ink outlines, 3-5 step cel shading, plastic/hard-metal armor. Characters stay clearly readable and fairly large in the frame (not tiny ants). Only the characters named in the composition may appear. No official logos or wordmarks on anyone.

No text, no letters, no digits, no watermark, no caption, no UI chrome, no official corporate logos, no Docker wordmark, no GitHub mark, no Argo mark, no Helm trademark, no Kubernetes mark, no Prometheus or Grafana wordmark.

Characters:
- Helm (cluster helper / steersman): navy #0F1689 armor with gold accents, helmet IS one giant eight-spoke navy-and-gold ship's wheel with a cyan visor in the hub.

Dedicated hero scene of Helm as the GitOps steersman: installing by syncing charts from the repo, not by hand.

Characters present: one main Helm matching the attached navy-and-gold ship's-wheel-helmet mascot, plus one smaller copy guiding a crate, both working in parallel.

Setting: a compact bridge / sync-yard in the dark void. Helm stands at a small ship's wheel or helm pedestal. Beside him, generic blueprint scrolls and chart-sheets (blank diagrams, no letters, no official Helm wheel trademark beyond his own head, no Argo logo). A repo-chest opens and plain chart-crates fly or slide in a tidy line into a small cluster platform, as if a sync is landing them in place. Amber hairline edges, gold and navy palette.

Composition: 3/4 isometric, Helm large in the left-center, the sync-stream of crates toward the right. Calm, precise, authoritative. Not the whale, no other agent types.
```
