# Draft — Jerônimo escreve o postmortem

Status: rascunho **pendente**. O `image_gen` do Codex bateu no limite de uso do ChatGPT no meio da leva (mensagem: tentar de novo às 23:34 no fuso da conta). O prompt abaixo já está pronto para rerodar.

Ainda não aprovado. Não commitar. Não acrescentar à skill `agent-scenes` até o OK do Gabs.

- Cena: `jeronimo-postmortem`
- Slides: 28 (alvo: 28 · Postmortem)
- Arquivo: `slides/deck/assets/scenes/jeronimo-postmortem/jeronimo-postmortem-draft.png`
- Método: Codex CLI `codex exec --enable image_generation --approve-for-me`, tool built-in `image_gen` (login ChatGPT), orquestrador `gpt-6-astra`
- Referências `-i`: `slides/deck/assets/agents/sao-jeronimo.png`, `slides/deck/assets/agents/bug-developer.png`
- Saída pedida: 16:9, visual Operator (fundo `#09080d`, âmbar `#dea627`), sem texto nem logos

## Prompt exato de `image_gen`

```
16:9 landscape illustration, 1920x1080, slide-ready, tight cinematic crop, no border, no frame, no letterboxing.

Operator talk look: deep dark background #09080d with a faint darker-violet #111018 ground plane or void; thin hairline accents and section lines in amber #dea627; clean isometric / slight 3/4 technical-illustration feel; sparse, readable, not cluttered chaos. Lighting from the upper-left, slight front. Cel-shaded hard surfaces, not photoreal, not 3D CGI path-traced, not watercolor, not anime, not noisy concept-art grit.

The robot characters must match the attached pixel-art mascots exactly in identity: comic-chunky squat battle-robot proportions, oversized signature heads, huge rounded shoulders, short heavy legs, thick boots, 1-pixel-like near-black ink outlines, 3-5 step cel shading, plastic/hard-metal armor. Characters stay clearly readable and fairly large in the frame (not tiny ants). Only the characters named in the composition may appear. No official logos or wordmarks on anyone.

No text, no letters, no digits, no watermark, no caption, no UI chrome, no official corporate logos, no Docker wordmark, no GitHub mark, no Argo mark, no Helm trademark, no Kubernetes mark, no Prometheus or Grafana wordmark.

Characters:
- Jerônimo (knowledge / RAG elder): ivory and gold armor, helmet IS one great open book (two ivory pages with gold edges, visor in the gutter), one hand may hold a closed book or scroll.
- Bugadeiro (creator / mechanic): Claude-orange #D97757 armor, cream/ivory chest and boot plates, helmet IS one giant orange toothed gear with a cyan visor in the hub. Holds a gold magnifier and/or a short gold wrench.

Dedicated hero scene of Jerônimo writing the postmortem from sessions and evidence, in his library.

Characters present:
- Main focus: Jerônimo matching the attached ivory-and-gold open-book-helmet mascot, seated or standing at a lectern, writing in a large unmarked folio with a quill or stylus. Evidence around him: sealed scroll bundles, a small unlabeled token-timeline (shapes only, no digits or letters), a glowing log-tablet with abstract marks only.
- In the background, smaller: Bugadeiro (attached orange gear-helmet mascot) waiting to carry the finished folio away (he is the one who will open the PR). Do not make Bugadeiro larger than Jerônimo.

Setting: an intimate ivory-and-gold library nook in the dark void, shelves of unmarked books, amber hairline lamp light, a simple open book-stand (no product logos). Quiet, scholarly, closing-the-loop mood.

Composition: 3/4 isometric, Jerônimo large in the center, library receding into darkness. Slide-readable, not cluttered, not the whale.
```
