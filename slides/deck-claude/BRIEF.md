/design Redesign the layout of this 16:9 conference talk deck and create new visual elements as editable Claude Design artboards. Keep the existing content and the Operator visual system. When the canvas is published, print the claude.ai / Claude Design shareable link clearly at the end (the full URL). That link is the deliverable.

# Goal
This is the talk deck for "Cluster Agêntico com kagent", SRE Day Campinas, 2 December 2026, 40 minutes, 36 slides. The speaker is Gabriel Dantas Gomes (Gabs). He wants to work on the deck together in Claude Design: improved diagramação (layout, hierarchy, spacing, alignment) and new visual elements he can later apply to the markdown-built deck and to the Google Slides copy.

Do not invent a fake URL. If you cannot publish a Claude Design project or artifact, say exactly what is missing (login, OAuth, tool, plan, consent) and stop. Do not modify files under any existing production deck. Do not git commit, git push, or print secrets / tokens / credentials.

# Visual system — gdantas "Operator" (mandatory)
Dark-only. Do not introduce a light theme, serif, or italic.
- Background: #09080d, raised surfaces #111018 / #18161f / #201d29
- Foreground: #f4f2f8, dim #a39fb0 / #8a8597
- Accent amber: #dea627 (and soft amber rgba(222,166,39,0.12), glow 0 0 24px rgba(222,166,39,0.35))
- Supporting: ok #7fb886, pager #c83ea7 / #e05cbf, violet #9650c0 / #b07ad6
- Rules: rgba(244,242,248,0.08) and 0.14. Hairline, not chunky.
- Radius: pods 2px, sm 6px, md 12px, lg 20px
- Type: Martian Mono for titles, labels, numbers, UI chrome, code. IBM Plex Sans for lede and body. No serif, no italic.
- Figures: isometric hairline (thin strokes, no heavy fills, no 3D skeuomorphism, no stock illustration).
- Full tokens are in ./tokens.css

# What to design (artboards)
16:9 (1920×1080) conference slides, not a website. Create a canvas with these artboards (Portuguese typography as written; do not rewrite the talk). Each artboard is a complete slide, plus a small "elements" board for reusable parts:

1. COVER — eyebrow `// SRE DAY CAMPINAS · 2–3 DEZ 2026`, title `Cluster Agêntico` / `com kagent`, speaker `Gabriel Dantas Gomes — gd`, row of 5 agent portraits (Bugadeiro, Vigia, Grafos, Helm, Jerônimo) as framed hairline figures / portrait slots.
2. SECTION DIVIDER — typographic, almost empty, amber word, e.g. `A plataforma` and another for `Os agentes` and `Alerta que não carrega`. Give two strong options.
3. VENDOR TABLE — title `Runtimes de agente, nov/2026`. Rows: LangSmith Agent Server, Gemini Enterprise + ADK, Bedrock AgentCore, Microsoft Foundry Agent Service, Claude Managed Agents, Kubiya, kagent. Columns: CRD / GitOps, self-host, licença. Highlight the kagent row. The current table has a weak white/light border problem — fix contrast, typographic alignment, and row highlight without cheap white strokes.
4. CLUSTER STACK / NUMBERS — a clean stack or isometric cluster of layers, plus a numbers board: big amber figures with short captions (the "o cluster, em números" slide). Invent improved frames for KPI numbers, not fake metrics.
5. GITOPS / SOURCE OF TRUTH — repo as source of truth: tree or flow of app-of-apps → Argo CD → cluster. Hairline isometric or a precise typographic tree, not clipart.
6. AGENT INTRO (Bugadeiro) — large character portrait slot on one side, name + role, short facts. This is a template also used for Vigia.
7. CODE ANATOMY — YAML-in-the-repo as a designed code frame (file tab, line highlight in amber, not a raw monospaced dump). Pair with a small "what each piece is" legend.
8. CHAT / DEMO — conversation "sobe um nginx pra mim" as designed chat bubbles (eu / bug-developer) plus a terminal frame and a video-placeholder frame (rounded hairline, play mark, caption) because the live talk will use pre-recorded video instead of a live ▶ button.
9. ARGO EVENTS FLOW — Evento → Argo Events → agente. Steps: EventSource `resource` (ConfigMap label `alerta=sre-day`) → Sensor HTTP trigger, no adapter → A2A 1.0 POST :8083/agents/kagent/plantonista → Vigia. Include a small validated-on-EKS log stack (`12:46:29 event published` / `12:46:35 a2a-plantonista ok`) and the official Argo logo if you can draw a fair monochrome/amber mark. This was validated on the real cluster.
10. THANK-YOU — `Obrigado`, next steps (Helm adjusts Bugadeiro prompt; Grafos + Grafana MCP; local loop `docs/dev-loop-local.md`; gdantas.com.br), agent lineup, and a QR-code slot (currently the QR points at https://gdantas.com.br/talks/sre-day-2026).
11. ELEMENTS SHEET — new reusable parts, clearly labeled, not a slide: section rule, amber highlight typography, card, chip, table row, code frame, terminal frame, chat bubble, agent portrait frame, flow node + connector + amber "packet", number/stat, video placeholder, quote/lede, speaker-note-safe footer with slide label like `29b · Com Argo Events (validado)`.

# Layout principles
- Strong typographic hierarchy: eyebrow (small mono, letter-spaced), title (display mono, amber only on the emphasized phrase), lede (Plex Sans), body/meta receding.
- More consistent padding and a real 16:9 grid. Breathing room. Do not fill every corner.
- One idea per slide. If a current pattern is dense (table, anatomy, flow + terminal), redesign so the eye has a path, not a wall of boxes.
- Keep step-reveal in mind (the live deck reveals bullets one by one) but each artboard should also read as a complete still.
- No lorem ipsum in place of the real Portuguese titles; short supporting labels may be invented if they clarify the element.

# Source
Read the slide markdown in ./slides/ (36 files, named NN-*.md) and ./tokens.css and ./DECK-README.md so the artboards match real content. Do not redesign all 36 as separate artboards — the 11 boards above are enough, using real wording from those slides.

# Output
Publish the canvas as a Claude Design project / artifact. End your reply with:

LINK: <the full https URL>
WHAT CHANGED:
- <3 short bullets of the layout and new-element improvements>

Do not implement a full HTML deck unless publishing the Design canvas fails.
