> Paths neste repo (a cópia no Mac usava `assets/` e `slides/` na raiz de `deck-claude/`):
> - slides do deck-claude: `slides/deck-claude/web/slides/*.md`
> - assets de agentes/argo: `slides/deck-claude/web/assets/`
> - whoami: `slides/assets/whoami/`
> - baleia: `slides/deck/assets/scenes/baleia/`
> - tokens: `slides/deck-claude/web/tokens.css`
> - README do deck de produção: `slides/deck/README.md`

Atualize o mesmo canvas https://claude.ai/artifact/8i25mz5ynEz2Qy9D8zLK7n — não crie um canvas novo, a menos que o produto exija. Não rode /design-login; se precisar de login ou consentimento, diga isso e pare.

Os arquivos reais estão nesta pasta. Use-os no lugar dos placeholders:

1) Agentes (GIF em loop; PNG é o quadro estático), em assets/agents/:
   bug-developer (Bugadeiro), plantonista (Vigia), sre-observability (Grafos), sre (Helm), sao-jeronimo (Jerônimo).

2) Cena da baleia: assets/scenes/baleia/baleia.png

3) Logo oficial do Argo e 4 prints do EKS em assets/argo-events/:
   argo-icon-color.svg (ou .png), 01-eventbus-eventsource-sensor.png, 02-evento-e-sensor-disparando.png, 03-sessao-criada-pelo-evento.png, 04-resposta-do-agente.png

4) QR do deck publicado: assets/qr-deck.png → https://gdantas.com.br/talks/sre-day-2026

5) Texto fiel dos 36 slides: slides/*.md. Tokens Operator: tokens.css. Também DECK-README.md.

6) NOVO — slide #!whoami logo depois da capa, no visual Operator, com os dados e as fotos reais (não placeholders):
   - Título: #!whoami
   - Gabriel Dantas — Osasco SP
   - Platform Engineer, Productivity Platform — DevEx AI, QuintoAndar
   - Engenharia da Computação, FIAP
   - Machine Learning Engineering, Postech FIAP
   - AI Engineering & Multi-agents, MBA FIAP
   - FIAP + Alura
   - Trabalho voluntário pastoral: EJC & Coroinhas e Acólitos, Paróquia Nossa Senhora Aparecida
   - Fotos 2×2, nesta ordem: assets/whoami/photo-tapete-corpus-christi.png, photo-palco.png, photo-bambu-lab.png, photo-evento.png
   - QR de links: assets/whoami/qr-gdantas-links.png → https://gdantas.com.br/links

Também use o Divisor B (régua de capítulos) nos três divisores.

Ao terminar, confirme o link (o mesmo ou um novo) e liste o que foi trocado ou adicionado.
