# Padrões do deck de referência (CNCF Campinas, jul/2026)

Fonte: [Transformando seu Developer Portal em um HUB de MCP's](https://docs.google.com/presentation/d/1aUIx47YCVrsTAOFaK25rTr6QvkCSscPjZQ1L6HMLXAo/edit) (48 slides, 16:9). Contact sheet: `reference/contact-sheet.png`.

Usar só a **organização** (estrutura, ritmo, como ele mostra código/imagem/humor). Não copiar marca, screenshots ou conteúdo interno do QuintoAndar. O visual do SRE Day continua Operator (dark-only, âmbar #dea627, Martian Mono + IBM Plex Sans, sem serif/itálico).

## Padrões

1. **Espinha narrativa, não um catálogo.** Abre com capa split (título à esquerda, ilustração à direita) + whoami pessoal e profissional. Em seguida um mapa do ecossistema, depois um diagrama de arquitetura que **volta várias vezes ganhando uma camada**. Só então o problema, a tese numa frase, o how-to, limitações honestas, recap do diagrama e o obrigado. O público sempre sabe onde está no mapa.

2. **Título é uma frase, não um rótulo.** Títulos grandes, falados, em português — às vezes o slide inteiro é uma sentença. O chrome do evento (nome, data, logo) é pequeno, nos cantos, e não compete com o título.

3. **Contraste de densidade.** Alterna slides densos (grade de ferramentas, tabela, code side-by-side) com slides quase vazios (uma frase, um meme, um screenshot full-bleed com uma linha de caption). Ele não tem medo de um slide que é só uma ideia.

4. **Imagem faz o trabalho.** Foto real no whoami; screenshot de produto quase ocupando o quadro, com caption curta; nuvem de logos no mapa; ilustração custom na capa e nas teses. O diagrama de arquitetura é reusado e *mutado* (mesma composição, camada nova), nunca redesenhado do zero.

5. **Código como arquivo de verdade, em sequência.** Path vira uma pílula (`src/plugins.ts`). O bloco é grande, com syntax highlight, às vezes em duas colunas, com seta ou adesivo "Important!" / "Pre-req!". Um mesmo snippet atravessa 3–4 slides, cada um acendendo um pedaço novo — é revelação, não um dump.

6. **Humor como transição, não como intervalo.** Meme entra no ponto técnico ("this is fine", trem vs. ônibus, "sell this pen"), apelido carinhoso ("Posto Ipiranga"), e no fechamento uma piada de validade ("conteúdo válido por 72 horas"). Alivia a pressão e emenda o argumento.

7. **Fechamento generoso e prático.** "Muito Obrigado!" enorme, a piada, QRs grandes (slides/código e um convite), chips de YouTube/blog. Não é um URL em 12pt no canto.

## Como isso cai no SRE Day (36 slides, Operator, 40 min)

- Manter o conteúdo e a ordem do roteiro atual; melhorar o *ritmo* e os elementos.
- Capa e obrigado no estilo split + QR grande + lineup dos agentes.
- Whoami (slide 02) mais pessoal/visual, no espírito do #!whoami, sem copiar o deck antigo.
- Um diagrama-espinha (cluster / gitops / agentes) que reaparece e ganha peça (Schedule, Argo Events).
- Divisores e teses mais "uma frase no palco".
- YAML/código com pílula de path, highlight âmbar e callout de atenção (tipo Important!), não tabela com borda branca.
- Screenshots do Argo Events e placeholders de vídeo no lugar do ▶ ao vivo: um quadro, uma caption.
- Humor só onde o roteiro já admite (analogias do Gabs, validade do conteúdo no obrigado) — não inventar meme solto.
