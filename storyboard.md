# Storyboard v1 — Cluster Agêntico com kagent (SRE Day Campinas, 2–3/12/2026)

Para revisão do Gabs. Sem arte final. Cada slide: **texto na tela** (curto), *nota do palestrante*, visual e o que acontece ao avançar (→).
Convenções: `[lê]` roda sozinho ao aparecer · `[escreve]` fica armado, Enter confirma, → pula · `[chat]` conversa A2A com o agente no próprio slide. Tudo roda no Mac via servidor local (127.0.0.1, motor do runbook-ui) e tem modo `--dry` para ensaio.
Mood board: `art/moodboard/moodboard-v1.png`.

---

## Bloco 1 · Abertura (≈6 min)

**01 · Capa**
- Tela: "Cluster Agêntico com kagent" · "SRE Day Campinas · 2–3 dez 2026" · "Gabriel Dantas Gomes — gd".
- Nota: abre direto com os seis bots; "hoje eles vão trabalhar ao vivo".
- Visual: os 6 sprites lado a lado no pé da tela, título grande em Martian wide, um único traço amber.
- →: nada roda.

**02 · Quem fala**
- Tela: "Gabs" · SRE / plataforma no QuintoAndar · sócio da Kickops · FIAP · gdantas.com.br.
- Nota: 20 segundos. Plataforma é o lugar de onde vejo o problema.
- Visual: avatar à esquerda, 4 linhas mono à direita, cada uma entra num passo.
- →: 4 passos (uma linha por vez).

**03 · O desafio**
- Tela: eyebrow `// AGENTES EM PLATAFORMA` · título "Casa de ferreiro, espeto de pau" · "É como vender marmita sem cozinha: cada time improvisa o seu fogareiro."
- Nota: os times de produto já têm agentes; plataforma, que dá runtime pra todo mundo, não tem runtime para os próprios agentes.
- Visual: três "fogareiros" (notebook, script local, SaaS solto) em linha fina; o terceiro acende amber.
- →: 3 passos (uma dor por vez: sem isolamento · segredo no .env · ninguém vê o que o agente fez).

**04 · O que um runtime de agente precisa**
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

## Bloco 2 · O cluster (≈6 min)

**08 · Cluster bootstrap**
- Tela: eyebrow `// EKS AUTO MODE` · título "O condomínio" · legenda numerada: 1 terreno (EKS Auto Mode) · 2 portaria (ALB) · 3 placa com o endereço (ExternalDNS, sre-day.gdantas.com.br) · 4 cofre (ESO + SSM) · 5 apartamentos trancados (NodePool gVisor) · 6 câmeras e interfone (Prometheus, Grafana, Alertmanager) · 7 livro de ocorrências (Langfuse) · 8 síndico com a planta (Argo CD).
- Nota: tudo isso subiu por Terraform + Argo; o terreno é AWS, o resto é git.
- Visual: isométrico hairline do condomínio, uma peça acesa por passo, legenda à esquerda.
- →: 8 passos; no último `[lê]` `kubectl get nodepools,nodes` + pods por namespace.

**09 · GitOps**
- Tela: título "A planta na prefeitura" · "É como a planta aprovada: obra fora da planta o fiscal manda desfazer." · árvore app-of-apps (raiz → plataforma → kagent → agentes).
- Nota: nada de kubectl apply nos YAMLs; o Argo lê o repo pela deploy key. Agentes ficam em sync manual: o sync é o "apply" do palco.
- Visual: árvore com sync-waves; camada atual acesa.
- →: 3 passos (camadas) + `[lê]` lista de Applications com wave/sync/health.

## Bloco 3 · Conceitos do kagent (≈7 min)

**10 · As peças**
- Tela: título "A cozinha do restaurante" · mapa: receita → AgentTemplate · cozinheiro escalado → Agent · fogão/gás → ModelConfig · estação de trabalho → Harness · utensílios → tools (RemoteMCPServer) · caderno de técnicas → Skills · comanda entre cozinheiros → A2A · onde quebra: cozinheiro aqui não prova a comida, quem prova é você (HITL).
- Nota: AgentTemplate não roda sozinho; o Agent junta template + harness.
- Visual: mapa "vida real → sistema", uma linha por passo.
- →: 8 passos.

**11 · Onde o agente roda**
- Tela: título "O quarto com a porta trancada" · controller (operador) · Agent Substrate: worker quente, actor por conversa, sandbox gVisor, suspende quando para, volta em ~150 ms.
- Nota: cada conversa é um sandbox com filesystem e rede próprios; a chave do modelo não entra no sandbox, é injetada no gateway de saída.
- Visual: isométrico: nó → worker pod → caixinhas (actors) dentro de uma grade (gVisor); uma acesa.
- →: 4 passos (controller · worker · actor/gVisor · suspend/resume).

**12 · Instalar = sync**
- Tela: título "O caminhão de mudança" · `helm chart kagent` via Argo → aparecem: substrate-crds, podcert, atelet, substrate, kagent-crds, kagent (controller, ui, tools, postgres).
- Nota: o chart é o caminhão; os values no git são a lista da mudança.
- Visual: isométrico das peças "pousando" no cluster uma por vez, conforme o sync.
- →: `[escreve]` argo sync das apps do kagent · `[lê]` pods de `kagent` e `ate-system` + CRDs.

**13 · A UI**
- Tela: "O balcão" · iframe da UI do kagent (127.0.0.1:8082).
- Nota: tour de 30 s: agentes, sessões, tools, agendamentos.
- Visual: janela grande; no dry, placeholder.
- →: `[lê]` port-forward da kagent-ui (fica rodando).

## Bloco 4 · Os agentes (≈10 min)

**14 · O contexto**
- Tela: "outros times já têm agentes. a gente, não." · "tanta coisa acontecendo que não dá pra parar e codar com LangChain, LangGraph, ADK." · "quero algo pronto: um cara que coloca coisa no cluster, outro que investiga."
- Nota: é o pedido real de um time de plataforma.
- Visual: três frases, uma por passo, a última com os 2 sprites (Bugadeiro, Vigia).
- →: 3 passos.

**15 · Bugadeiro**
- Tela: título "O pedreiro com a chave do canteiro" · "cria coisas no cluster: fala com a API do Kubernetes."
- Nota: primeiro agente = criador. Ele tem acesso de escrita ao API server, com escopo.
- Visual: sprite grande à esquerda, frase à direita.
- →: nada roda.

**16 · Anatomia do Bugadeiro**
- Tela: vista explodida: AgentTemplate (prompt) · ModelConfig (Anthropic) · tools MCP (kagent-tool-server: get/apply/create) · skill (`nginx-pagina`, gera o HTML) · RBAC (ServiceAccount, só namespace demo) · Harness.
- Nota: cada peça é um YAML no repo; mostro o arquivo com a linha acesa.
- Visual: arquivo aberto (template.yaml) à direita com highlight por passo; à esquerda o diagrama explodido.
- →: 6 passos de highlight.

**17 · Bugadeiro entra no cluster**
- Tela: `agent-bugadeiro` OutOfSync → Synced.
- Nota: commit já está no repo; o apply é o sync.
- Visual: terminal grande + sprite pequeno que "acende" quando Ready.
- →: `[lê]` git log do arquivo · `[escreve]` argo sync agent-bugadeiro · `[lê]` Agent Ready.

**18 · Conversa 1: "sobe um nginx pra mim"**
- Tela: chat. Eu: "Bugadeiro, sobe um nginx no namespace demo com uma página HTML num ConfigMap dizendo 'Olá, SRE Day Campinas'." Bugadeiro responde com o que criou.
- Nota: tudo por conversa. Depois mostro que existe de verdade.
- Visual: bolhas de chat; abaixo, terminal.
- →: `[chat]` mensagem A2A · `[lê]` `kubectl get deploy,cm,svc -n demo` · `[lê]` curl da página (port-forward) mostrando o HTML.

**19 · Vigia**
- Tela: título "O vigia da madrugada" · "só olha e pergunta antes de mexer (interfone)."
- Nota: segundo agente = investigação; lê estado, eventos, logs, métricas.
- Visual: sprite grande, frase.
- →: nada roda.

**20 · Anatomia do Vigia**
- Tela: AgentTemplate · ModelConfig (OpenAI) · tools: leitura do k8s, logs, eventos, PromQL, Grafana MCP · escritas com `requireApproval` · skill `alerta-quebrado` (onde procurar erro de regra).
- Nota: a diferença dele é o que ele lê: inclusive log do operator.
- Visual: igual ao 16 (consistência), arquivo com highlight.
- →: 5 passos de highlight.

**21 · Vigia entra no cluster**
- Tela: sync + primeira pergunta.
- →: `[escreve]` argo sync agent-vigia · `[lê]` Ready · `[chat]` "Vigia, como está o cluster agora?"

## Bloco 5 · O caso: o alerta que ninguém vê (≈8 min)

**22 · Divisor**
- Tela: "O alarme sem pilha" · "o alerta existe no git, o Argo diz Synced, e ele nunca vai tocar."
- Nota: erro que só aparece no log do operator. Ninguém olha lá.
- Visual: sprite do Vigia pequeno, muito preto.

**23 · Preparando o problema**
- Tela: diff do PR: nginx com problema + regra de alerta com erro de formatação (destacado).
- Nota: entra pelo caminho normal: PR → merge → Argo sync. Tudo verde.
- Visual: arquivo aberto com a linha errada acesa; ao lado o status do Argo.
- →: `[escreve]` git push / merge · `[escreve]` argo sync · `[lê]` Application Synced/Healthy (o verde mentiroso).

**24 · O Vigia percebe**
- Tela: chat. Vigia (por rotina ou pergunta): "a regra `sre-day-nginx` mudou e não carregou: o operator rejeitou (log), ela não aparece em /api/v1/rules."
- Nota: mostrar as evidências que ele juntou: log do operator, API de regras do Prometheus, commit que mudou.
- Visual: chat + 3 cards de evidência entrando um a um.
- →: `[chat]` "Vigia, os alertas do nginx estão funcionando?" · `[lê]` log do operator filtrado · `[lê]` regras carregadas no Prometheus.

**25 · Corrige no repo, não no chart**
- Tela: chat em cadeia: Vigia → Bugadeiro (A2A): "corrige a regra no repo e abre PR." Bugadeiro: link do PR.
- Nota: o conserto passa pelo git; nada de editar recurso na mão.
- Visual: duas bolhas com os sprites; card do PR (título, diff de 1 linha).
- →: `[chat]` pedido · `[lê]` `gh pr view` · `[escreve]` merge · `[escreve]` argo sync.

**26 · Nova evidência**
- Tela: regra carregada · alerta aparece no Alertmanager.
- →: `[lê]` /api/v1/rules · `[lê]` alertas ativos no Alertmanager · `[chat]` "Vigia, confirma?".

## Bloco 6 · Fechando o ciclo (≈5 min)

**27 · Postmortem**
- Tela: "o livro de ocorrências" · postmortem de verdade: linha do tempo, causa, evidências (prints, logs), ação.
- Nota: Jerônimo escreve a partir das sessões e das evidências; o arquivo fica publicado (local a definir).
- Visual: documento à direita sendo preenchido seção a seção; miniaturas das evidências.
- →: `[chat]` Jerônimo gera o postmortem · `[lê]` upload da evidência e link.

**28 · Rotinas e eventos**
- Tela: "como o agente fica de ouvido": ScheduledRun (cron, nova sessão a cada execução, guardado no banco do kagent) · khook (Hook CRD: pod-restart, pending, oom-kill, probe-failed, node-not-ready) · Alertmanager → webhook → A2A (nosso caminho para "o alerta mudou").
- Nota: o agendamento é nativo da 1.0; khook é projeto separado; mudança de regra não é evento do khook.
- Visual: três "orelhas" (relógio, sino de evento, campainha do Alertmanager) ligadas ao Vigia.
- →: 3 passos + `[lê]` agendamento existente (se houver).

**29 · Próximos passos**
- Tela: Helmiro atualiza o prompt do Bugadeiro (a "bronca") · Grafos entra com dashboards · Forasteiro (agente externo via A2A).
- Visual: linha com os sprites restantes.

**30 · Obrigado**
- Tela: gdantas.com.br · repo (QR) · "os YAMLs estão no git".
- Visual: os 6 sprites de novo, lado a lado.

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
- Scheduled runs (1.0): https://kagent.dev/docs/kagent/latest/agents/scheduled-runs/ · khook: https://github.com/kagent-dev/khook (último release v0.0.4, 18/09/2025) · Skills: https://kagent.dev/docs/kagent/latest/skills-and-mcp/skills/

## Perguntas em aberto para o Gabs

1. **Bugadeiro escreve direto no API server ou só por PR?** O slide 18 cria o nginx direto (kubectl via MCP); o 25 corrige por PR. Mantemos os dois caminhos, ou tudo por PR?
2. **Qual erro de formatação no alerta?** PrometheusRule com PromQL inválida costuma ser barrada no admission webhook do kube-prometheus-stack (aí o Argo mostra erro e o caso perde a graça). Candidatos que passam no apply e só aparecem no log do operator: `AlertmanagerConfig` com matcher/receiver inválido, ou regra que não casa com o `ruleSelector`. Escolho e testo no kind-lab?
3. **Como o Vigia "percebe" a mudança?** ScheduledRun a cada N min (nativo, prompt fixo), Alertmanager → webhook → A2A (precisa de um pequeno relay nosso), ou só pergunta ao vivo no palco?
4. **khook**: o último release é de set/2025 (antes da 1.0). Vale mostrar como "existe", ou fica fora?
5. **Bugadeiro abrindo PR**: qual credencial? (GitHub MCP com token fine-grained só neste repo, ou deploy key com escrita). Hoje a `argocd-sre-day` é read-only.
6. **Onde o postmortem e as evidências vão parar?** Repo (pasta `postmortems/`), Google Drive, Slack, ou e-mail pra você?
7. **Skills**: criamos `nginx-pagina` e `alerta-quebrado` como skills de verdade (precisam de fonte OCI, Git ou S3 com digest/commit fixo). Git deste repo serve?
8. **Seu papel na FIAP** no slide 02: aluno, professor ou só "FIAP"?
9. Duração alvo da talk (estimei ~40 min) e se o bloco 1 pode encolher mais.
