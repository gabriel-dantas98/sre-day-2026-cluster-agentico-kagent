# Draft — PR no repo e merge humano

Status: rascunho **pendente**. O `image_gen` do Codex bateu no limite de uso do ChatGPT no meio da leva (mensagem: tentar de novo às 23:34 no fuso da conta). O prompt abaixo já está pronto para rerodar.

Ainda não aprovado. Não commitar. Não acrescentar à skill `agent-scenes` até o OK do Gabs.

- Cena: `pr-humano`
- Slides: 26 (alvo: 26 · Corrige no repo)
- Arquivo: `slides/deck/assets/scenes/pr-humano/pr-humano-draft.png`
- Método: Codex CLI `codex exec --enable image_generation --approve-for-me`, tool built-in `image_gen` (login ChatGPT), orquestrador `gpt-6-astra`
- Referências `-i`: `slides/deck/assets/agents/bug-developer.png`, `slides/deck/assets/agents/plantonista.png`
- Saída pedida: 16:9, visual Operator (fundo `#09080d`, âmbar `#dea627`), sem texto nem logos

## Prompt exato de `image_gen`

```
16:9 landscape illustration, 1920x1080, slide-ready, tight cinematic crop, no border, no frame, no letterboxing.

Operator talk look: deep dark background #09080d with a faint darker-violet #111018 ground plane or void; thin hairline accents and section lines in amber #dea627; clean isometric / slight 3/4 technical-illustration feel; sparse, readable, not cluttered chaos. Lighting from the upper-left, slight front. Cel-shaded hard surfaces, not photoreal, not 3D CGI path-traced, not watercolor, not anime, not noisy concept-art grit.

The robot characters must match the attached pixel-art mascots exactly in identity: comic-chunky squat battle-robot proportions, oversized signature heads, huge rounded shoulders, short heavy legs, thick boots, 1-pixel-like near-black ink outlines, 3-5 step cel shading, plastic/hard-metal armor. Characters stay clearly readable and fairly large in the frame (not tiny ants). Only the characters named in the composition may appear. No official logos or wordmarks on anyone.

No text, no letters, no digits, no watermark, no caption, no UI chrome, no official corporate logos, no Docker wordmark, no GitHub mark, no Argo mark, no Helm trademark, no Kubernetes mark, no Prometheus or Grafana wordmark.

Characters:
- Bugadeiro (creator / mechanic): Claude-orange #D97757 armor, cream/ivory chest and boot plates, helmet IS one giant orange toothed gear with a cyan visor in the hub. Holds a gold magnifier and/or a short gold wrench.
- Vigia (on-call investigator): Kubernetes-blue #326CE5 armor, white/black chest and boot plates, helmet IS one giant red warning siren/beacon with a cyan visor slit. Holds a coffee mug and/or a small pager.

Dedicated scene of the fix going through git: Vigia asked, Bugadeiro opened a pull request, and a human operator is about to approve the merge.

Characters present:
- Vigia (attached blue siren-helmet mascot), slightly behind, having delivered the finding (pager or a small evidence token, no text).
- Bugadeiro (attached orange gear-helmet mascot), presenting a small unmarked PR crate or sealed scroll (blank, no letters, no logo) toward the human.
- One stylized human operator, cel-shaded and simple, NOT photoreal, NOT a celebrity likeness, NOT a mascot: short dark hair, dark jacket with a tiny amber pin, standing at a dark console, hand on a large physical approval lever or hardware button (no logos, no text, no brand marks).

Setting: a dark Operator review desk / console in the void, thin amber hairline edges, a faint repo-shelf behind them. The beat is "the robot proposes, the human merges."

Composition: 16:9, three figures clearly readable, human and Bugadeiro as the focus, Vigia supporting. Clean isometric 3/4, lots of dark space. No GitHub mark, no cat silhouette, no wordmarks.
```
