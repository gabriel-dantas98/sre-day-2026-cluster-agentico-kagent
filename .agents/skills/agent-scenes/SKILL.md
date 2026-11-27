---
name: agent-scenes
description: Use when generating, editing, reproducing, or adding SRE Day talk scene illustrations of the kagent agents (Bugadeiro, Vigia, Grafos, Helm, Jerônimo), such as the robotic Docker-style whale cutaway or another scene to animate later.
---

# Cenas dos agentes (SRE Day)

Skill do repositório para reproduzir as cenas aprovadas pelo Gabs. O Codex CLI (`image_gen` built-in, login ChatGPT) foi o caminho que deu o melhor resultado nas mascotes e nesta cena. Não crie skill nova por variação: quando uma cena for aprovada, acrescente-a em **Cenas aprovadas** e grave o prompt exato.

Não commitar, publicar nem substituir um PNG aprovado sem o OK do Gabs. Não incluir logos oficiais, wordmarks, texto, números nem assinatura na arte. Não imprimir API keys.

## Método

```bash
codex exec \
  -C /workspace/sre-day-2026 \
  --approve-for-me \
  --enable image_generation \
  -i slides/deck/assets/agents/bug-developer.png \
  -i slides/deck/assets/agents/plantonista.png \
  -i slides/deck/assets/agents/sre-observability.png \
  -i slides/deck/assets/agents/sre.png \
  -i slides/deck/assets/agents/sao-jeronimo.png \
  --color never \
  --json \
  -o /tmp/scene-last.md \
  -
```

O prompt de `image_gen` vai no stdin (bloco verbatim da cena). As cinco imagens `-i` são **referência de identidade** das mascotes oficiais do deck, nesta ordem:

| ordem | arquivo | agente |
|---|---|---|
| 1 | `slides/deck/assets/agents/bug-developer.png` | Bugadeiro |
| 2 | `slides/deck/assets/agents/plantonista.png` | Vigia |
| 3 | `slides/deck/assets/agents/sre-observability.png` | Grafos |
| 4 | `slides/deck/assets/agents/sre.png` | Helm |
| 5 | `slides/deck/assets/agents/sao-jeronimo.png` | Jerônimo |

Tool: Codex CLI, `codex exec --enable image_generation`, tool built-in `image_gen` (login ChatGPT, sem `OPENAI_API_KEY`). Não usar o fallback `scripts/image_gen.py` a menos que o Gabs peça. O orquestrador usado na cena da baleia foi `gpt-6-astra`.

Depois de gerar, copie o PNG de `$CODEX_HOME/generated_images/` para o caminho da cena. Não commitar ainda.

## Especificação de saída

- Proporção 16:9, pronto para slide. A baleia saiu em 1672×941 PNG RGB (16:9); se o tool devolver outro tamanho 16:9, manter. Não adicionar borda, moldura nem letterbox.
- Visual Operator: fundo `#09080d`, acentos hairline âmbar `#dea627`, isométrico/técnico limpo, cel-shaded. Personagens iguais às mascotes (silhueta, capacete-assinatura, cores, proporção comic-chunky).
- Sem texto, letras, dígitos, marca d'água, logo oficial ou wordmark (a baleia é só inspirada na silhueta que carrega containers, não é o logo da Docker).
- Destino das cenas: `slides/deck/assets/scenes/<cena>/<cena>.png`

## Correção local (não regenerar a cena)

Se um detalhe pequeno falhar (por exemplo um objeto que, de longe, parece texto ou assinatura), não regenere o quadro inteiro. O `image_gen` em modo edit redesenha a cena e muda o restante. Gere o remendo, alinhe e componha **somente** a região afetada em cima do PNG aprovado. Confira o diff: zero pixels alterados fora da área.

## Cenas aprovadas

### baleia

- Arquivo final: `slides/deck/assets/scenes/baleia/baleia.png`
- Composição aprovada: variação 2 (isométrico / dry-dock 3/4). As variações 1 e 3 não devem ser reintroduzidas.
- Ajuste no arquivo final: a caixa de ferramentas no canto inferior direito (à direita do Bugadeiro com a lupa) foi substituída por um baú aberto com duas chaves claramente em forma de chave. No frame original as chaves, vistas à distância, liam como uma assinatura. O restante do quadro é o PNG gerado pelo prompt abaixo, intacto.

Prompt exato de `image_gen` (usar verbatim, inclusive o bloco de composição v2):

```
16:9 landscape illustration, 1920x1080, slide-ready, tight cinematic crop, no border, no frame, no letterboxing.

Operator talk look: deep dark background #09080d with a faint darker-violet #111018 ground plane or void; thin hairline accents and cutaway section lines in amber #dea627; clean isometric / slight 3/4 technical-illustration feel; sparse, readable, not cluttered chaos. Lighting from the upper-left, slight front. Cel-shaded hard surfaces, not photoreal, not 3D CGI path-traced, not watercolor, not anime, not noisy concept-art grit.

The five robot types must match the attached pixel-art mascots exactly in identity: comic-chunky squat battle-robot proportions, oversized signature heads, huge rounded shoulders, short heavy legs, thick boots, 1-pixel-like near-black ink outlines, 3-5 step cel shading, plastic/hard-metal armor. Characters stay clearly readable and fairly large in the frame (not tiny ants). No official logos or wordmarks on anyone.

Characters (use extra copies of each, working in parallel):
- Bugadeiro (creator / mechanic): Claude-orange #D97757 armor, cream/ivory chest and boot plates, helmet IS one giant orange toothed gear with a cyan visor in the hub. Holds a gold magnifier and/or a short gold wrench. Tasks: welding hull plates, assembling or seating a shipping container, tightening bolts, inspecting a joint with the magnifier.
- Vigia (on-call investigator): Kubernetes-blue #326CE5 armor, white/black chest and boot plates, helmet IS one giant red warning siren/beacon with a cyan visor slit. Holds a coffee mug and/or a small pager. Tasks: walking a catwalk checking the whale, peering into a compartment, watching gauges, on lookout near the head or fin.
- Grafos (observability): Grafana-orange #F46800 armor with Prometheus-red #E6522C shoulders or boots, the entire torso IS one oversized dark dashboard screen with a simple orange sparkline and an orange bezel, simple visor helmet, may hold a small telescope. Tasks: reading the whale's "heartbeat" on wall gauges, aiming the telescope at a panel, watching a cutaway engine-room meter bank.
- Helm (cluster helper / steersman): navy #0F1689 armor with gold accents, helmet IS one giant eight-spoke navy-and-gold ship's wheel with a cyan visor in the hub. Tasks: steering or guiding from a small bridge niche, guiding a container into the stack on the whale's back, coordinating placement.
- Jerônimo (knowledge / RAG elder): ivory and gold armor, helmet IS one great open book (two ivory pages with gold edges, visor in the gutter), one hand may hold a closed book or scroll. Tasks: consulting a small library compartment inside the whale, recording evidence, comparing notes from an open folio.

Whale: a HUGE OPEN robotic whale, original design inspired only by the familiar friendly cartoon whale silhouette that carries a stacked grid of shipping containers on its back. Plate-armor body, mechanical fluke and flippers, a small kind eye, cutaway / opened hull revealing interior compartments, ribs, cable looms, a container well, a tiny bridge, a library nook, an engine/metrics bay. Containers on the back are plain generic crates with amber hairline edges — no logos, no numbers, no text. Amber #dea627 edge light on seams, hinges, and section-cut rims.

No text, no letters, no digits, no watermark, no caption, no official corporate logos, no Docker wordmark.

Composition v2 — isometric workshop / dry-dock: a slightly elevated 3/4 isometric camera, looking down from the front-right. The robotic whale sits on a faint amber-hairline dry-dock cradle or isometric grid in the dark void, facing toward the left-front. Several hull plates are hinged open like hatches, so compartments read clearly in 3D depth. Containers are mid-loading onto the back. About 11–13 robot figures, with extra parallel copies: three Bugadeiros working the hull and a container, two Vigias on patrol (one on the head, one inside), two Grafos at different meter banks, two Helms guiding containers, two Jerônimos in a library bay. Strong sense of depth and parallel work. Clean Operator dark-and-amber isometric look.
```
