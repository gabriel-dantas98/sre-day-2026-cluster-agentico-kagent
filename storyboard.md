# Storyboard v1.3 — Cluster Agêntico com kagent (SRE Day Campinas, 2–3/12/2026)

Para revisão do Gabs. Sem arte final. v1.1/v1.2 incorporam as respostas de 25/11 (t1066u, t1067u). v1.3 tira as analogias (t1069u): onde havia uma, fica o marcador `<!-- analogia: Gabs define -->` para o Gabs preencher. Alvo: 40 min. Cada slide: **texto na tela** (curto), *nota do palestrante*, visual e o que acontece ao avançar (→).
Convenções: `[lê]` roda sozinho ao aparecer · `[escreve]` fica armado, Enter confirma, → pula · `[chat]` conversa A2A com o agente no próprio slide. Tudo roda no Mac via servidor local (127.0.0.1, motor do runbook-ui) e tem modo `--dry` para ensaio.
Mood board: `art/moodboard/moodboard-v1.png`.

---

## Tempo (40 min)

| Bloco | Slides | Min |
|---|---|---|
| Abertura | 01–07 | 5 |
| Cluster + GitOps | 08–09 | 4 |
| Conceitos | 10–13 | 6 |
| Agentes | 14–22 | 10 |
| O caso | 23–27 | 9 |
| Fechamento | 28–30 | 4 |
| Folga (demo/perguntas) | | 2 |

## Bloco 1 · Abertura (≈5 min)

**01 · Capa**
- Tela: "Cluster Agêntico com kagent" · "SRE Day Campinas · 2–3 dez 2026" · "Gabriel Dantas Gomes — gd".
- Nota: abre direto com os seis bots; "hoje eles vão trabalhar ao vivo".
- Visual: os 6 sprites lado a lado no pé da tela, título grande em Martian wide, um único traço amber.
- →: nada roda.

**02 · Quem fala**
- Tela: "Gabs" · SRE / plataforma no QuintoAndar · sócio da Kickops · FIAP: aluno do MBA AI Engineering & Multi-Agents (abr/2026–abr/2027) · Eng. da Computação FIAP (2016–2020) · gdantas.com.br.
- Nota: 20 segundos. Plataforma é o lugar de onde vejo o problema. (FIAP conforme gdantas.com.br/cv e LinkedIn /in/gabrieldantasg, consultados em 25/11/2026.)
- Visual: avatar à esquerda, 4 linhas mono à direita, cada uma entra num passo.
- →: 4 passos (uma linha por vez).

**03 · O desafio**
- Tela: eyebrow `// AGENTES EM PLATAFORMA` · título "Plataforma sem runtime para os próprios agentes" · "cada time sobe agente do seu jeito: notebook, script, SaaS." <!-- analogia: Gabs define -->
- Nota: os times de produto já têm agentes; plataforma, que dá runtime pra todo mundo, não tem runtime para os próprios agentes.
- Visual: três caixas (notebook, script local, SaaS) em linha fina; a dor atual acende amber.
- →: 3 passos (uma dor por vez: sem isolamento · segredo no .env · ninguém vê o que o agente fez).

**04 · O que um runtime de agente precisa** (pode fundir com o 03 se o tempo apertar)
- Tela: checklist de 6 itens: sandbox · identidade e segredos · tools (MCP) · agente fala com agente (A2A) · observabilidade · GitOps.
- Nota: é a régua da tabela seguinte.
- Visual: lista com ▸; o item atual em amber.
- →: 6 passos.

**05 · Quem mais faz isso**
- Tela: tabela (linhas entram uma a uma): kagent · LangSmith Agent Server (ex-LangGraph Platform) · Gemini Enterprise Agent Platform + ADK · Bedrock AgentCore · Microsoft Foundry Agent Service · Claude Managed Agents · Kubiya. Colunas: onde roda · CRD/GitOps · MCP · A2A · self-host · licença.
- Nota: só kagent mora no meu cluster como CRD e é Apache 2.0; LangSmith self-host existe mas é Enterprise.
- Visual: tabela densa em Plex; linha do kagent em amber no último passo.
- →: 7 passos. Fonte no rodapé (links na seção Fontes).

**06 · História do kagent**
- Tela: linha do tempo: jan/2025 primeiro commit · 17/mar/2025 anúncio na KubeCon EU (Solo.io) · 22/mai/2025 CNCF Sandbox · jun/2025 100 dias · ago/2026 "o futuro do kagent": runtime vai pro Agent Substrate · set–out/2026 17 alphas · 9–10/nov/2026 kagent 1.0 GA (Substrate 1.0, CNCF).
- Nota: começou como ferramenta interna da Solo para suporte; a 1.0 trocou Deployment-por-agente por sandbox.
- Visual: régua horizontal, marco atual aceso.
- →: 7 passos.

**07 · Curiosidades: já fez 1 ano?**
- Tela: "1 ano e 8 meses" (do anúncio até hoje) · "a 1.0 tem 3 semanas" · 4,5 mil estrelas · 941 forks · ~226 contribuidores · em produção: OutSystems, Swissquote (1.0 GA), DNB (plataforma de pagamentos).
- Nota: a gente achava que não tinha feito 1 ano. Fez, em março. O que é novinho é a 1.0.
- Visual: número gigante, depois a faixa de números, depois os 3 adopters como chips.
- →: 3 passos.

## Bloco 2 · O cluster (≈4 min)

**08 · Cluster bootstrap**
- Tela: eyebrow `// EKS AUTO MODE` · título "Cluster bootstrap" · legenda numerada: 1 EKS Auto Mode · 2 ALB (ingress) · 3 ExternalDNS (sre-day.gdantas.com.br) · 4 External Secrets + SSM · 5 NodePool gVisor · 6 Prometheus, Grafana, Alertmanager · 7 Langfuse (traces dos agentes) · 8 Argo CD. <!-- analogia: Gabs define -->
- Nota: Terraform cria a AWS (EKS, IAM/Pod Identity, S3, SSM); todo o resto é Application do Argo lendo este repo.
- Visual: isométrico hairline do cluster, uma peça acesa por passo, legenda à esquerda.
- →: 8 passos; no último `[lê]` `kubectl get nodepools,nodes` + pods por namespace.

**09 · GitOps**
- Tela: título "GitOps: o repo é a fonte da verdade" · "mudança fora do git é drift; o Argo mostra e reverte." <!-- analogia: Gabs define --> · árvore app-of-apps (raiz → plataforma → kagent → agentes).
- Nota: nada de kubectl apply nos YAMLs; o Argo lê o repo pela deploy key. Agentes ficam em sync manual: o sync é o "apply" do palco.
- Visual: árvore com sync-waves; camada atual acesa.
- →: 3 passos (camadas) + `[lê]` lista de Applications com wave/sync/health.

## Bloco 3 · Conceitos do kagent (≈7 min)

**10 · As peças**
- Tela: título "Os recursos do kagent 1.0" · lista: AgentTemplate (prompt, modelo, tools, skills) · Harness (runtime e WorkerPool) · Agent (template + harness → revisão) · ModelConfig (provedor + Secret) · RemoteMCPServer (tools via MCP) · Skills (instruções + arquivos versionados) · A2A (agente chama agente) · HITL (`requireApproval` pausa antes de agir). <!-- analogia: Gabs define -->
- Nota: AgentTemplate não roda sozinho; o Agent junta template + harness.
- Visual: diagrama de dependências entre os CRDs (Agent no centro), um recurso aceso por passo.
- →: 8 passos.

**11 · Onde o agente roda**
- Tela: título "Onde o agente roda: Agent Substrate" · controller (operador) · Agent Substrate: worker quente, actor por conversa, sandbox gVisor, suspende quando para, volta em ~150 ms. <!-- analogia: Gabs define -->
- Nota: cada conversa é um sandbox com filesystem e rede próprios; a chave do modelo não entra no sandbox, é injetada no gateway de saída.
- Visual: isométrico: nó → worker pod → caixinhas (actors) dentro de uma grade (gVisor); uma acesa.
- →: 4 passos (controller · worker · actor/gVisor · suspend/resume).

**12 · Instalar = sync**
- Tela: título "Instalar = sync" · `helm chart kagent` via Argo → aparecem: substrate-crds, podcert, atelet, substrate, kagent-crds, kagent (controller, ui, tools, postgres). <!-- analogia: Gabs define -->
- Nota: os charts vêm do registry OCI; os values e a ordem (sync-waves) vêm deste repo. Os pré-requisitos imperativos (identidade, CA) rodam uma vez antes, por script.
- Visual: isométrico das peças "pousando" no cluster uma por vez, conforme o sync.
- →: `[escreve]` argo sync das apps do kagent · `[lê]` pods de `kagent` e `ate-system` + CRDs.

**13 · A UI**
- Tela: "kagent UI" · iframe da UI (127.0.0.1:8082). <!-- analogia: Gabs define -->
- Nota: tour de 30 s: agentes, sessões, tools, agendamentos. Quem quiser repetir em casa: kind com Kubernetes 1.37 + `kagent install`; passo a passo e ciclo de teste em `docs/dev-loop-local.md`.
- Visual: janela grande; no dry, placeholder.
- →: `[lê]` port-forward da kagent-ui (fica rodando).

## Bloco 4 · Os agentes (≈10 min)

**14 · O contexto**
- Tela: "outros times já têm agentes. a gente, não." · "tanta coisa acontecendo que não dá pra parar e codar com LangChain, LangGraph, ADK." · "quero algo pronto: um cara que coloca coisa no cluster, outro que investiga."
- Nota: é o pedido real de um time de plataforma.
- Visual: três frases, uma por passo, a última com os 2 sprites (Bugadeiro, Vigia).
- →: 3 passos.

**15 · Bugadeiro**
- Tela: título "Bugadeiro: o agente que cria" · "escreve no cluster pela API do Kubernetes; no repo, só por PR." <!-- analogia: Gabs define -->
- Nota: primeiro agente = criador. Escreve direto no API server (só no namespace `demo`); no repo, só por PR.
- Visual: sprite grande à esquerda, frase à direita.
- →: nada roda.

**16 · Anatomia do Bugadeiro**
- Tela: vista explodida: AgentTemplate (prompt) · ModelConfig (Anthropic) · tools MCP: kagent-tool-server (get/apply/create no k8s) + `github/github-mcp-server` oficial com o token do GitHub App (só toolsets de repo e PR) · skill (`nginx-pagina`, gera o HTML) · RBAC (ServiceAccount, só namespace demo) · Harness.
- Nota: cada peça é um YAML no repo; mostro o arquivo com a linha acesa. Dois MCP servers, dois escopos: cluster (ServiceAccount) e repo (GitHub App).
- Visual: arquivo aberto (template.yaml) à direita com highlight por passo; à esquerda o diagrama explodido.
- →: 7 passos de highlight.

**17 · Identidade do Bugadeiro**
- Tela: título "Duas identidades, dois escopos" · esquerda: ServiceAccount + Role → escreve no namespace `demo` · direita: GitHub App `bugadeiro-sre-day` → só este repo: lê código, abre PR; token de 1 h; merge é humano. <!-- analogia: Gabs define -->
- Nota: no cluster ele age direto, limitado por RBAC; no repo ele só propõe, e o merge exige um humano (branch protection no `main`).
- Visual: sprite no meio, duas setas para dois alvos (API server, GitHub) com o escopo escrito em cada uma; a do repo acende no 2º passo. A chave privada do App vem do SSM via ESO, nunca aparece.
- →: 2 passos + `[lê]` permissões do App (`gh api /repos/.../installation`, só nome e permissões).

**18 · Bugadeiro entra no cluster**
- Tela: `agent-bugadeiro` OutOfSync → Synced.
- Nota: commit já está no repo; o apply é o sync.
- Visual: terminal grande + sprite pequeno que "acende" quando Ready.
- →: `[lê]` git log do arquivo · `[escreve]` argo sync agent-bugadeiro · `[lê]` Agent Ready.

**19 · Conversa 1: "sobe um nginx pra mim"**
- Tela: chat. Eu: "Bugadeiro, sobe um nginx no namespace demo com uma página HTML num ConfigMap dizendo 'Olá, SRE Day Campinas'." Bugadeiro responde com o que criou.
- Nota: tudo por conversa. Aqui ele aplica direto pelo API server (é só a vitrine, não é plataforma); o conserto mais tarde vai por PR.
- Visual: bolhas de chat; abaixo, terminal.
- →: `[chat]` mensagem A2A · `[lê]` `kubectl get deploy,cm,svc -n demo` · `[lê]` curl da página (port-forward) mostrando o HTML.

**20 · Vigia**
- Tela: título "Vigia: o agente que investiga" · "lê estado, eventos, logs e métricas; qualquer escrita pede aprovação." <!-- analogia: Gabs define -->
- Nota: segundo agente = investigação; lê estado, eventos, logs, métricas.
- Visual: sprite grande, frase.
- →: nada roda.

**21 · Anatomia do Vigia**
- Tela: AgentTemplate · ModelConfig (OpenAI) · tools: leitura do k8s, logs, eventos, PromQL, Grafana MCP · escritas com `requireApproval` · skill `alerta-quebrado` (onde procurar erro de regra) · Schedule: a cada 5 min.
- Nota: a diferença dele é o que ele lê: inclusive log do operator.
- Visual: igual ao 16 (consistência), arquivo com highlight.
- →: 5 passos de highlight.

**22 · Vigia entra no cluster + Schedule**
- Tela: sync · primeira pergunta · "Schedule a cada 5 min".
- Nota: o Schedule é nativo da 1.0 (Schedules): cron + prompt fixo, cada execução vira uma sessão nova. Fica no banco do kagent, não é CRD, então não passa pelo Argo.
- Visual: terminal + card do Schedule (cron `*/5 * * * *`, America/Sao_Paulo, prompt).
- →: `[escreve]` argo sync agent-vigia · `[lê]` Ready · `[chat]` "Vigia, como está o cluster agora?" · `[escreve]` cria o schedule via gRPC (`ScheduledRunService/CreateScheduledRun`, idempotente por `request_id`).

## Bloco 5 · O caso: o alerta que ninguém vê (≈9 min)

**23 · Divisor**
- Tela: "Alerta que não carrega" · "a regra está no git, o Argo diz Synced, e ela nunca vai disparar." <!-- analogia: Gabs define -->
- Nota: erro que só aparece no log do operator. Ninguém olha lá.
- Visual: sprite do Vigia pequeno, muito preto.

**24 · Preparando o problema**
- Tela: diff do PR: nginx com problema + `PrometheusRule` com PromQL inválido (linha acesa) · selo pequeno: "config de demo: webhook de validação desligado".
- Nota: na vida real o admission webhook do kube-prometheus-stack barra PromQL inválido no apply. Desliguei de propósito (`prometheusOperator.admissionWebhooks.enabled: false`) para o erro passar no Argo e só existir no log do operator e na API de regras do Prometheus. Não façam isso em produção. (A validar no kind-lab: com o webhook desligado o operator descarta a regra inválida no reconcile e loga; Prometheus segue de pé.)
- Visual: arquivo aberto + status do Argo; o selo de "config de demo" em pager.
- →: `[escreve]` git push / merge · `[escreve]` argo sync · `[lê]` Application Synced/Healthy (o verde mentiroso).

**25 · O Vigia percebe**
- Tela: execução do Schedule → sessão: "a regra `sre-day-nginx` mudou no último sync e não carregou: o operator rejeitou (log), ela não aparece em /api/v1/rules."
- Nota: ninguém perguntou nada; foi o Schedule. Para não depender do relógio no palco, disparo a execução na hora (Run / `TriggerScheduledRun`); o próximo horário não muda.
- Visual: linha do "Execution history" acendendo → abre a conversa → 3 cards de evidência (log do operator, API de regras, commit).
- →: `[escreve]` dispara o Schedule · `[lê]` estado da execução até SUCCEEDED · mostra a sessão · `[lê]` log do operator filtrado · `[lê]` regras carregadas no Prometheus.

**26 · Corrige no repo, não no chart**
- Tela: eu → Vigia: "pede pro Bugadeiro corrigir no repo." Vigia → Bugadeiro (A2A). Bugadeiro: link do PR, autor `bugadeiro-sre-day[bot]`.
- Nota: o conserto passa pelo git com a identidade do App. Eu abro o PR no GitHub e clico merge ao vivo; o slide não mergeia. Nada de editar recurso na mão nem mexer no chart.
- Visual: duas bolhas com os sprites; card do PR (título, autor bot, diff de 1 linha).
- →: `[chat]` pedido · `[lê]` `gh pr view` · (pausa: merge clicado por mim no GitHub) · `[lê]` espera o commit no `main` · `[escreve]` argo sync.

**27 · Nova evidência**
- Tela: regra carregada · alerta aparece no Alertmanager.
- →: `[lê]` /api/v1/rules · `[lê]` alertas ativos no Alertmanager · `[chat]` "Vigia, confirma?".

## Bloco 6 · Fechando o ciclo (≈4 min)

**28 · Postmortem**
- Tela: "Postmortem" · `postmortems/2026-12-0X-promql-invalida.md` + `postmortems/evidencias/…` · linha do tempo, causa, evidências, ação. <!-- analogia: Gabs define -->
- Nota: Jerônimo escreve a partir das sessões e evidências; Bugadeiro (o único com o App) abre o PR; eu clico merge no GitHub; vira página no mkdocs local (`mkdocs serve`, sem Pages).
- Visual: documento renderizado no mkdocs à direita, preenchido seção a seção; miniaturas das evidências.
- →: `[chat]` Jerônimo escreve e pede o PR ao Bugadeiro · `[lê]` `gh pr view` (arquivos) · (pausa: merge clicado no GitHub) · `[lê]` `git pull` + página no `mkdocs serve` (127.0.0.1:8000).

**29 · Schedules, de perto**
- Tela: "como o agente é acionado" · Schedule: cron de 5 campos + fuso + prompt fixo → nova sessão a cada execução · histórico com estado (PENDING → RUNNING → SUCCEEDED/FAILED/TIMED_OUT) · horário perdido é pulado, não acumula.
- Nota: é polling, não evento; para reagir a evento existem Alertmanager → webhook e o khook (projeto à parte), fora do escopo hoje. Atenção: com `auth.mode: insecure` (padrão) qualquer um que alcance a API mexe no Schedule.
- Visual: cron → Vigia → sessão; tabela de execuções.
- →: 2 passos + `[lê]` lista de execuções do Schedule.

**30 · Próximos passos e obrigado**
- Tela: Helmiro ajusta o prompt do Bugadeiro (a "bronca") · Grafos · Forasteiro (A2A externo) · gdantas.com.br · repo (QR) · "rodar local: docs/dev-loop-local.md".
- Visual: os 6 sprites lado a lado.

---

## Fontes (fatos dos slides 05–07)

- Anúncio (17/03/2025): https://www.globenewswire.com/news-release/2025/03/17/3043753/0/en/solo-io-announces-kagent-agentic-ai-framework-for-cloud-native-ecosystem.html
- CNCF Sandbox em 22/05/2025 e 1º commit em 21/01/2025: https://www.cncf.io/projects/kagent/
- 100 dias (27/06/2025, anúncio na keynote da KubeCon EU): https://www.solo.io/blog/celebrating-100-days-of-kagent
- 1.0 GA (10/11/2026), OutSystems e Swissquote: https://www.solo.io/blog/announcing-kagent-1-0-ga · https://www.globenewswire.com/news-release/2026/11/10/3399805/0/en/solo-io-brings-agent-substrate-to-enterprise-production.html
- Release v1.0.0 (09/11/2026) e v1.0.1 (12/11/2026): https://github.com/kagent-dev/kagent/releases
- DNB: https://www.kagent.dev/blog/dnb-kagent-agentgateway
- Estrelas/forks/contribuidores: API do GitHub em 25/11/2026 (4.524 / 941 / ~226).
- LangSmith Agent Server (ex-LangGraph Platform), self-host só Enterprise: https://docs.langchain.com/langsmith/deploy-overview
- Foundry Agent Service, A2A 1.0: https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents
- Kubiya (runners em k8s, MCP): https://docs.kubiya.ai/mcp/overview
- Scheduled runs (1.0, consultado em 25/11/2026): https://kagent.dev/docs/kagent/latest/agents/scheduled-runs/ (cron de 5 campos, "Every few minutes" de 1 a 30 min, nova sessão por execução, guardado no banco, gerido pela UI ou `kagent.api.v1.ScheduledRunService`; o CLI não gere schedules)
- FIAP (slide 02): https://gdantas.com.br/cv (Formação) e https://www.linkedin.com/in/gabrieldantasg (Education), consultados em 25/11/2026
- GitHub MCP oficial: https://github.com/github/github-mcp-server
- Webhook de validação de PrometheusRule: `prometheusOperator.admissionWebhooks.enabled` (padrão `true`) no values do kube-prometheus-stack 93.11.0: https://github.com/prometheus-community/helm-charts/blob/main/charts/kube-prometheus-stack/values.yaml
- GitHub Apps (token de instalação expira em 1 h): https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app · khook: https://github.com/kagent-dev/khook (último release v0.0.4, 18/09/2025) · Skills: https://kagent.dev/docs/kagent/latest/skills-and-mcp/skills/

## Decisões (25/11)

1. Bugadeiro cria o nginx direto pelo API server; a correção do alerta vai por PR.
2. Erro = PromQL inválido numa PrometheusRule, com `prometheusOperator.admissionWebhooks.enabled: false` nos values do GitOps (config de demo, dita no slide 24).
3. Detecção = Schedule nativo do kagent 1.0 a cada 5 min, disparado na hora no palco.
4. PRs do Bugadeiro via GitHub App restrito a este repo.
5. Postmortem + evidências em `postmortems/` neste repo, renderizado com mkdocs só local (`mkdocs.yml` na raiz, `docs/postmortems` → `../postmortems`).
6. 40 min.
7. Merge ao vivo clicado no GitHub; nenhum slide roda `gh pr merge`.
8. MCP do GitHub = `github/github-mcp-server` oficial com o token do App.

## A fazer pelo Gabs: GitHub App do Bugadeiro (não criado)

1. GitHub → Settings → Developer settings → GitHub Apps → New: nome `bugadeiro-sre-day`, webhook desligado.
2. Permissões de repositório: Contents read/write, Pull requests read/write, Metadata read. Nada de org, Actions, Administration ou Workflows.
3. "Only on this account" → Install → "Only select repositories" → `sre-day-2026-cluster-agentico-kagent`.
4. Gerar a private key (.pem) e guardar no SSM como SecureString (ex.: `/sre-day/kagent/github-app/private-key`), junto com App ID e Installation ID. Não colar no chat nem no repo.
5. Proteção do `main`: exigir PR (o bot não faz push direto e não mergeia).
6. Eu ligo o resto: ExternalSecret → Secret no namespace do agente → `github/github-mcp-server` (oficial) recebe o token de instalação (1 h), renovado a partir da chave do App.

## Perguntas em aberto

1. **khook** ficou só numa nota do slide 29. Ok assim?
2. **Kickops** (slide 02): não aparece em gdantas.com.br/cv nem no LinkedIn; manter?
3. **A validar no kind-lab**: com o webhook desligado, o operator descarta a PromQL inválida e só loga (slide 25 depende disso).
4. **Renovação do token do App**: o token de instalação dura 1 h; o `github-mcp-server` não renova sozinho. Precisa de um sidecar/CronJob que gere o token a partir da chave (decido na implementação).
