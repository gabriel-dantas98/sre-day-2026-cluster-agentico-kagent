# Deck · Cluster Agêntico com kagent (SRE Day Campinas 2026)

Deck completo da talk (40 min, 36 slides) no visual gdantas · Operator (dark, âmbar `#dea627`, Martian Mono + IBM Plex Sans).
> **Variante deck-claude (layout do Claude Code).** Este diretório é uma variante de *layout*: o visual Operator (dark, âmbar) com os padrões de organização de palestra do Gabs (`../PATTERNS.md`, do deck do CNCF Campinas de jul/2026): capa split, espinha de arquitetura que volta ganhando uma camada, código como arquivo com pílula de path e adesivo, quadro de vídeo gravado no lugar do ▶ ao vivo, obrigado com QR grande. O conteúdo e a ordem são os mesmos do roteiro. **Não é o deck de produção** (`slides/deck/`, publicado em https://gdantas.com.br/talks/sre-day-2026); rode `python3 build.py` aqui dentro, não em `slides/deck/`.

**O conteúdo mora em markdown**: `slides/NN-nome.md`, um arquivo por slide. O `index.html` é gerado; não edite ele.

## Editar e rodar

```bash
python3 slides/deck/build.py --watch          # regera o index.html a cada save
python3 -m http.server -d slides/deck 8765    # outro terminal → http://127.0.0.1:8765
```

Edite o `.md` no Cursor, salve, recarregue o navegador. Para reordenar, renomeie o arquivo (a ordem é alfabética; `13b-…` entra entre 13 e 14). Arquivo começando com `_` é ignorado.

Teclas: → / Espaço avança passo a passo (o slide revela tudo antes de trocar), ← volta, Home/End, número + Enter pula.
URL: `?clean` esconde o marcador de analogia · `?still` desliga animação · `?live` (sem efeito aqui: o slide 13 usa quadro de vídeo, e os botões ▶ ficam ocultos).

## Formato de um slide

```markdown
---
layout: split          # title (padrão) · split · agent · code · cover · section
label: 08 · Cluster bootstrap
split: wide-l          # wide-l / wide-r: proporção das colunas no split
anim: rise             # rise (padrão: sobe + fade) · none · keep (não esmaece itens passados)
run: nodes, agents-ready   # botões ▶ que disparam células do runbook-ui (ids do runbook-ui/runbook.yaml)
hl: 14, 15-16, 20-23   # só layout code: linhas acesas, uma entrada por passo
---
### // EYEBROW
# Título com *âmbar*
> lede (frase de apoio)
- item vira um passo
- CHAVE :: valor        (lista com rótulo)
- [3] item no passo 3   ([n] fixa o passo; vale para qualquer bloco)
+++                     (no split/agent/code: separa coluna esquerda | direita)
???
Notas do orador (tudo depois de ??? vai para as speaker notes).
```

Inline: `` `código` ``, `**forte**`, `*âmbar*`, `[texto](url)`, `\n` quebra linha. Linha começando com `<` passa como HTML.
`<!-- analogia: Gabs define -->` vira um selo discreto "analogia · gabs define" no canto (some com `?clean`).

### Blocos (todos animados; cada linha é um passo)

| Bloco | Uso | Animação |
|---|---|---|
| `::: flow` / `::: flow dir=col` / `sm` / `lg` | `rótulo \| detalhe`, `@bug-developer` põe o GIF do agente no nó | conectores se desenham e um pacote âmbar corre no passo atual |
| `::: stack` | camadas do cluster (`rótulo \| detalhe`) | peças pousam de cima, uma por passo |
| `::: tree` | indentação de 2 espaços = nível (app-of-apps) | ramo acende por passo |
| `::: cards cols=3` | `TÍTULO \| texto` | entram um a um |
| `::: chat` | `eu: …` / `bug-developer: …` / `plantonista: …` (avatar GIF) | bolhas entram por passo |
| `::: big size=xl` | `número \| legenda` | número conta até o valor |
| `::: lineup` | ids dos agentes numa linha | GIFs em loop |
| `::: code file=… lines=a-b` | **arquivo real do repo**; acende linhas do `hl:` | varredura âmbar na linha acesa |
| ` ```term title=x step=n sim anim=none ` | terminal; `$ ` prompt, `+ ` ok, `! ` alerta | linhas digitadas em sequência |
| `!agent <id>` | GIF grande do agente | loop |
| `spine: cluster\|gitops\|kagent\|agentes\|schedule\|eventos` (frontmatter) | espinha: mini no rodapé; no `layout: section` vira a pilha isométrica grande. Camadas só aparecem até a atual | estática |
| `::: callout important\|prereq [step=n]` | adesivo *Important!* / *Pre-req!* + uma frase | entra por passo |
| ` ```term … sticker=prereq ` / `::: code … sticker=important` | adesivo sobre o terminal / o arquivo | estática |
| `::: video` | linha 1 = legenda, linha 2 (opcional) = endereço na barra; `src=x.mp4` ou `img=x.png` troca o placeholder pelo vídeo/screenshot | estática |
| `::: qr` | `rótulo \| url`; imagem `assets/qr-deck.svg` (`python3 tools/make_qr.py [url]`) | estática |

Tudo respeita `prefers-reduced-motion`: sem transições, contagem ou digitação, e os GIFs trocam pelo PNG estático.

## Agentes (GIFs)

`assets/agents/<id>.gif` (loop curto, fundo transparente) + `<id>.png` (quadro estático). O scratch de geração (`art/codex-tests/`) não está no clone; estes arquivos são a versão publicada:

| id no cluster | nome no palco | animação |
|---|---|---|
| `bug-developer` | Bugadeiro | engrenagem gira, pisca |
| `plantonista` | Vigia | sirene pisca |
| `sre-observability` | Grafos | gráfico do peito corre |
| `sre` | Helm | leme gira |
| `sao-jeronimo` | Jerônimo | páginas do livro mexem |

Regerar exige o scratch `art/codex-tests/`, que não vem no clone. Use os GIFs desta pasta.

## Hook com o Mac

`run:` no frontmatter (ou `!run <id>` no corpo) desenha um botão ▶ que faz `POST http://127.0.0.1:4747/api/cells/<id>/run` no runbook-ui (`node runbook-ui/server.mjs`). O pedido é `no-cors`: a saída aparece no runbook-ui, não no slide. Células `danger` continuam pedindo confirmação no runbook-ui. Sem o runbook-ui rodando, o botão não faz nada.
O botão ▶ do runbook-ui só aparece em `localhost`/`127.0.0.1`; no site publicado ele fica oculto e inerte.

## PNGs

```bash
python3 slides/deck/build.py && python3 slides/deck/tools/render.py   # playwright + Pillow
```

Gera `png/NN-*.png` (último passo de cada slide, sem animação) e `png/contact-sheet.png`, e lista slides com conteúdo saindo do quadro.

## Site

https://gdantas.com.br/talks/sre-day-2026 — talk no site. Deck direto: https://gdantas.com.br/talks/sre-day-2026/deck/index.html

## Google Slides (edição a dois)

`python3 slides/deck/tools/make_pptx.py` gera `slides/deck/sre-day-2026.pptx` (texto em caixas editáveis, notas do orador, GIFs dos agentes, placeholders de vídeo das demos). O pptx vai para o Drive convertido em Google Slides; o markdown continua sendo a fonte do deck web. Fontes: Martian Mono e IBM Plex Sans (ambas no Google Fonts).
