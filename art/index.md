# Arte — Cluster Agêntico com kagent

Personagens originais para a talk, em dois estilos, para o Gabs comparar.

Inspiração: desenho animado de robôs dos anos 80 (G1), **sem** logo de facção e **sem** personagem conhecido. Cada agente tem um apetrecho e uma paleta próprios. Callsigns são só apelidos de palco.

A skill `anatomy` foi carregada, mas ela é para figuras isométricas de máquinas, não para personagem. Os retratos G1 saíram de geração de imagem; os sprites pixel foram desenhados em Python/Pillow (paleta compartilhada, 96×96, fundo transparente) e animados frame a frame.

Nada desta pasta foi enviado ao git.

## Como olhar primeiro

| Arquivo | O que é |
|---|---|
| [`grid.png`](grid.png) | Comparação: 6 linhas (agentes) × 3 colunas (ilustração G1, sprite pixel em nearest-neighbor, faixa do idle) |
| [`grid.gif`](grid.gif) | Os 6 idles pixel animados juntos |
| [`g1/contact-sheet.png`](g1/contact-sheet.png) | Contact sheet do estilo G1, com o lineup |
| [`pixel/contact-sheet.png`](pixel/contact-sheet.png) | Contact sheet do pixel, com a faixa do transform |

## Qual ficou melhor

- **Para apresentar a persona no slide:** a ilustração G1. Os retratos mais fortes são **São Jerônimo**, **Plantonista** e **SRE Observability**. O **lineup** (`g1/lineup.png`) é o melhor plano de equipe.
- **kagent helpers** e **bug-developer** no G1 ficaram um pouco mais “fofos” / chibi que um Sunbow clássico, mas leem imediatamente e combinam com o tom da demo.
- **Para animar no slide:** o pixel art. Idle em GIF (fundo transparente) entra fácil no Keynote/PowerPoint/Google Slides. O **transform do São Jerônimo** (biblioteca abre, rolos sobem, leão se ergue) é o fechamento da demo do RAG.
- No pixel, os que mais leem à distância são **Observability** (gráfico no peito), **Plantonista** (sirene + café) e **visitante** (anel portal). O leme do Helm aparece atrás da cabeça; o leão do Jerônimo é pequeno, mas está lá.

## Os 6 agentes

| id | Callsign | Papel | Apetrechos |
|---|---|---|---|
| `bug-developer` | Fuso | dev júnior, tools básicos (Claude) | chave inglesa, lupa, pochete quase vazia, amarelo aprendiz |
| `plantonista` | Vigia | on-call | sirene âmbar, pager, café do plantão, cinto cheio, vermelho + navy |
| `sre-observability` | Grafos | SRE de observabilidade | peito-CRT com gráficos, olho-radar, antenas, teal |
| `kagent-helpers` | Helm | agentes nativos do kagent | drone menor, leme (Helm) nas costas, buddy minúsculo, branco + azul |
| `a2a-visitor` | Forasteiro | agente externo A2A / Cursor via ACP | antenas, anel-portal menta, placa de visitante, índigo |
| `sao-jeronimo` | Jerônimo | RAG / MCP, o sábio | livro, baú-biblioteca no peito, leão mecânico companheiro, bronze e marfim |

## Estilo A — ilustração G1

Retratos 864×1152, fundo off-white. Lineup 1280×720.

- `g1/bug-developer.png`
- `g1/plantonista.png`
- `g1/sre-observability.png`
- `g1/kagent-helpers.png`
- `g1/a2a-visitor.png`
- `g1/sao-jeronimo.png`
- `g1/lineup.png`
- `g1/contact-sheet.png`

## Estilo B — pixel art

Sprites 96×96, paleta limitada compartilhada, fundo transparente nos PNG e nos GIF. WebM é VP9 4× (384×384) com `alpha_mode=1`; o GIF é o caminho mais seguro para transparência em slide. O gerador está em `pixel/build_sprites.py`.

### Estáticos

- `pixel/sprites/<id>.png` — 96×96
- `pixel/sprites/<id>@6x.png` — 576×576, nearest-neighbor, para olhar de perto

### Idle (8 frames, 120 ms, loop)

Respirar, piscar, e um movimento do apetrecho (chave/lupa, sirene+vapor, gráficos, leme+hover, anel+antena, rabo do leão).

- `pixel/idle/<id>.gif`
- `pixel/idle/<id>.webm`
- `pixel/strips/<id>-idle-strip.png`
- `pixel/frames/<id>/idle_00.png` … `idle_07.png`

### Transform (São Jerônimo, 16 frames, 90 ms)

- `pixel/transform/sao-jeronimo.gif`
- `pixel/transform/sao-jeronimo.webm`
- `pixel/strips/sao-jeronimo-transform-strip.png`
- `pixel/frames/sao-jeronimo-transform/xform_00.png` … `xform_15.png`

### Contact

- `pixel/contact-sheet.png`

## Grid de comparação

- `grid.png` — estático, o que o Gabs deve abrir primeiro
- `grid.gif` — idles juntos (3×2)
- `grid.webm` — a mesma grade, VP9

## Uso nos slides

1. Abre o cluster / a equipe com `g1/lineup.png`.
2. Cada etapa da demo entra com o retrato G1 da persona.
3. Enquanto o agente “pensa” ou age, loop do GIF de idle correspondente (fundo transparente).
4. No São Jerônimo / RAG, toca o transform uma vez.

Não há logo de facção nos arquivos finais (uma tentativa do visitante e do lineup saiu com distintivo e foi refeita).


---

## v2 — Medabots (o que o Gabs pediu depois)

A v1 (G1 + pixel livre) ficou em `g1/` e `pixel/`. A referência certa é **Medabots** (anime / GBA).

Abra primeiro:

- [`grid-v2.png`](grid-v2.png) — 6 linhas × 3 colunas: ilustração Medabots | sprite do harness (layout explodido GBA) | faixa do idle
- [`grid-v2.gif`](grid-v2.gif) — os 6 idles do harness juntos
- [`medabots/contact-sheet.png`](medabots/contact-sheet.png)
- [`pixel-medabots/contact-sheet.png`](pixel-medabots/contact-sheet.png)
- Harness: [`harness/README.md`](harness/README.md) — `python3 catalog.py && python3 render.py`
- Fontes das sprite sheets (só URLs; os PNGs não vão pro git): [`harness/SOURCES.md`](harness/SOURCES.md)

Callsigns iguais: Fuso, Vigia, Grafos, Helm, Forasteiro, Jerônimo.
