# kagent localmente: instalação e ciclo de desenvolvimento/teste

Pesquisa de 25/11/2026 sobre kagent **1.0.x** (1.0.0 em 09/11/2026, 1.0.1 em 12/11/2026). Tudo aqui vem da documentação oficial (kagent.dev) e do repositório `kagent-dev/kagent`; onde a fonte não diz nada, está escrito "não documentado".

## TL;DR

- Existem dois caminhos locais: **usuário** (kind ≥ v0.32 com Kubernetes ≥ 1.37 + `kagent install`) e **contribuidor** (`make create-kind-cluster && make build && make kagent-cli-install`, que compila as imagens do checkout).
- O ciclo de iteração de um agente é **reaplicar o YAML** (`kubectl apply` ou `kagent apply -f`) → o controller compila uma **nova revisão** → **sessões novas** usam a revisão nova; sessões já abertas continuam na antiga. Não existe hot reload dentro de uma sessão.
- Para testar: `kagent agent session create` + `kagent agent invoke`; A2A direto via HTTP JSON-RPC ou `grpcurl` na porta 8083 (header `A2A-Version: 1.0` obrigatório); o controller também expõe as próprias agents como MCP em `/mcp`.
- **Não há feature de evals** na documentação do kagent 1.0. O projeto testa com e2e em kind, usando LLM real ou um **mock LLM** (`go/core/hack/mockllm`).
- **Recursos mínimos de laptop: não documentados.** Precisa de uma chave de provedor (OpenAI, Anthropic, Gemini…) ou de um Ollama local.

## 1. Rodar o kagent localmente

### 1.1 Caminho do usuário (release publicado)

Fonte: [Install kagent](https://kagent.dev/docs/kagent/latest/setup/installation/).

Requisitos: Kubernetes **1.37+** (Substrate depende de `PodCertificateRequest` e `ClusterTrustBundle`, GA no 1.37), kind **v0.32.0+**, `helm` 3, `kubectl` e o CLI `kagent` da mesma versão do release.

```bash
kind create cluster --name kagent --image kindest/node:v1.37.0
curl https://raw.githubusercontent.com/kagent-dev/kagent/refs/heads/main/scripts/get-kagent | bash -s -- --version v1.0.1
export OPENAI_API_KEY=...            # ou a chave do provedor escolhido (não commitar)

cat > kagent-values.yaml <<'Y'
config:
  server:
    grpcReflection: true             # para usar grpcurl nos exemplos de A2A/Schedules
Y
cat > kagent-config.yaml <<'Y'
install:
  kagent:
    valuesFiles: [kagent-values.yaml]
Y
kagent --config kagent-config.yaml install --namespace kagent
kubectl rollout status deployment/kagent-controller -n kagent --timeout=300s
```

O `kagent install` instala, em ordem: CRDs do kagent e do Substrate, o material de identidade (CA), o controller de PodCertificate, um **PostgreSQL de desenvolvimento** (`postgres:18-alpine`, sem pgvector), o `substrate-atelet`, o Substrate e o kagent. Ele não aceita flags de Helm; values entram pelo arquivo de config (`install.kagent.valuesFiles`).

Verificação e acesso:

```bash
kubectl get pods -n kagent                    # controller, kagent-default (worker), postgresql, tools, ui
kubectl get workerpools -n kagent             # kagent-default READY 1, SANDBOXCONFIG gvisor-default
kubectl port-forward -n kagent svc/kagent-controller 8083:8083   # API gRPC/HTTP, A2A e MCP
kubectl port-forward -n kagent svc/kagent-ui 8082:8080           # UI em http://localhost:8082
kagent dashboard                              # atalho para abrir a UI
```

Para instalar via Helm puro (como fazemos no GitOps), a doc exige banco próprio e os passos imperativos de identidade; ver a seção "Install with Helm" da mesma página e [Export the installation to Helm](https://kagent.dev/docs/kagent/latest/operations/export-to-helm/).

### 1.2 Caminho do contribuidor (build do checkout)

Fonte: [DEVELOPMENT.md](https://github.com/kagent-dev/kagent/blob/main/DEVELOPMENT.md) e [Makefile](https://github.com/kagent-dev/kagent/blob/main/Makefile).

Pré-requisitos: Docker + Buildx ≥ 0.23, Go ≥ 1.27.3, Helm, kind ≥ 0.33, kubectl ≥ 1.36, make, Node ≥ 24.13 com Corepack/Yarn, uv ≥ 0.10.4.

```bash
make create-kind-cluster      # kind + MetalLB (scripts/kind/setup-kind.sh, setup-metallb.sh)
export MODEL_PROVIDER=openAI  # ou anthropic, azureOpenAI, gemini, ollama (também via .env na raiz)
make build                    # compila e publica as imagens no registry local do kind (localhost:5001)
make kagent-cli-install       # compila o CLI, empacota os charts locais, roda `kagent install` e abre o dashboard
```

Targets úteis: `make run` (setup + deploy), `make deploy`, `make kagent-addon-install` (Istio, Grafana, Prometheus, metrics-server), `make helm-test` (render + helm unittest), `make helm-test-install` (dry-run do install), `make otel-local` (Jaeger em :16686), `make otel-collector-kind`, `make delete-kind-cluster`. Overrides pessoais de Helm vão em `HELM_ARGS` no `.env`.

Para rodar o **controller fora do cluster** (debug em IDE), a doc manda escalar o deployment a zero (`kubectl scale -n kagent deployment kagent-controller --replicas 0`) e apontar o agente para `http://localhost:8083` via `/config/config.json`.

## 2. Iterar em Agent, prompt e tools

Fontes: [Your first agent](https://kagent.dev/docs/kagent/latest/get-started/your-first-agent/), [System prompts](https://kagent.dev/docs/kagent/latest/agents/system-prompts/), [kagent apply](https://kagent.dev/docs/kagent/latest/reference/cli/kagent-apply/), [Your first MCP tool](https://kagent.dev/docs/kagent/latest/get-started/your-first-mcp-tool/).

- **Modelo de recursos:** `Harness` (runtime, imagem, WorkerPool, snapshots) + `AgentTemplate` (prompt, modelo, tools, skills) + `Agent` (junta os dois). O controller compila o par numa **revisão** e só marca `Ready` depois de preparar o snapshot do runtime (pode levar ~1 min).
- **Loop:** editar o YAML → `kubectl apply -f` ou `kagent apply -f arquivo.yaml` → `kagent agent get <nome>` até `READY=True` → criar **sessão nova** e testar.
- **Hot reload: não existe dentro da sessão.** "kagent resolves the prompt when it builds a revision, so the text that an agent runs with is fixed for the life of a Session. Editing the prompt affects sessions created after the edit, but not ones that are already running."
- **Erro de prompt/referência** aparece na condição `ResolvedRefs` do Agent; o kagent não gera revisão nova e continua servindo a última revisão boa. Condições: `Accepted`, `ResolvedRefs`, `Compatible`, `Ready` (`kubectl get agent X -o jsonpath='{.status.conditions}'`).
- **Prompt em ConfigMap** (`systemPromptFrom` + `dataSources`/`include`) permite editar o texto sem mexer no AgentTemplate; vale a mesma regra (revisão nova → sessões novas).
- **Tools:** o install cria o `RemoteMCPServer` `kagent-tool-server`; tools próprias entram com outro `RemoteMCPServer` apontando para qualquer URL alcançável pelo cluster (`STREAMABLE_HTTP` ou `SSE`). Para iterar num MCP server local, basta rodá-lo fora do cluster e apontar a URL para ele (precisa ser alcançável a partir do Worker; egress é controlado pelo Substrate, ver [Egress policies](https://kagent.dev/docs/kagent/latest/agents/egress-policies/)).
- **UI:** cria/edita agentes, abre sessões e mostra Schedules; é o caminho mais rápido para testar um prompt à mão.
- **BYO (Bring your own agent):** imagem própria atrás do harness `byo`, servindo A2A **gRPC na porta 80** e `GET /readyz` na 8081. Helpers: Go (`go/adk/pkg/app`) e Python com Google ADK (`kagent.adk.KAgentApp`). Para desenvolver o agente fora do cluster, rode a imagem com `/config/config.json` apontando o control plane para `localhost:8083` (DEVELOPMENT.md). Fonte: [Bring your own agent](https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/), [Run your own agent image](https://kagent.dev/docs/kagent/latest/examples/a2a-byo/).

## 3. Testar agentes e tools

### 3.1 Invocar pelo CLI

```bash
kagent agent get my-first-agent
export SESSION_ID=$(kagent agent session create --agent my-first-agent -o json | jq -r '.session.id')   # validado no EKS: o JSON traz .session.id e .session.preparedRevision
kagent agent invoke --session $SESSION_ID --task "What is 2+2?"
kagent agent session list -o json \
  | jq -r '.sessions[] | select(.agent.name == "my-first-agent") | .id' \
  | xargs -n1 kagent agent session delete   # limpeza
```

Fonte: [Your first agent](https://kagent.dev/docs/kagent/latest/get-started/your-first-agent/), [kagent agent invoke](https://kagent.dev/docs/kagent/latest/reference/cli/kagent-agent-invoke/).

### 3.2 A2A direto (curl / grpcurl)

Fonte: [A2A agents](https://kagent.dev/docs/kagent/latest/examples/a2a-agents/).

- O controller serve `lf.a2a.v1.A2AService` na **8083** (gRPC) e A2A **HTTP JSON-RPC** em `POST /agents/{namespace}/{name}`; agent card em `GET /agents/{namespace}/{name}/.well-known/agent-card.json`.
- **Header `A2A-Version: 1.0` obrigatório**; sem ele: `requested "0.3", served "1.0"`.
- `contextId` escolhe a sessão; sem `contextId` nem task ID, abre sessão nova.
- Os caminhos 0.x `/api/a2a/<ns>/<agent>/` **não existem mais** (o nosso `runbook-ui/server.mjs` precisa mirar o caminho novo).

```bash
curl -s -H 'A2A-Version: 1.0' http://localhost:8083/agents/kagent/my-first-agent/.well-known/agent-card.json | jq .
grpcurl -plaintext -H 'A2A-Version: 1.0' -d '{"tenant":"kagent/my-first-agent"}' \
  localhost:8083 lf.a2a.v1.A2AService/GetExtendedAgentCard
```

Chamada `SendMessage` testada no EKS real (25/11/2026), com port-forward `kubectl -n kagent port-forward svc/kagent-controller 8083:8083`:

```bash
curl -s -X POST http://localhost:8083/agents/kagent/plantonista \
  -H 'A2A-Version: 1.0' -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"SendMessage","params":{"message":{"messageId":"m1","role":"ROLE_USER","parts":[{"text":"Diga oi em uma palavra."}]}}}'
# -> {"jsonrpc":"2.0","id":1,"result":{"task":{"id":"...","artifacts":[{"parts":[{"text":"Oi!"}]}],"contextId":"...","history":[...]}}}
```

- A resposta do agente vem em `result.task.artifacts[].parts[].text`; `role` é `ROLE_USER` (enum do 1.0, não `user`).
- **Sem o header** o erro é `-32009 VERSION_NOT_SUPPORTED: requested "0.3", served "1.0"`.
- O agent card lista `supportedInterfaces` com JSON-RPC em `.../agents/kagent/<nome>` e gRPC na raiz com `tenant: kagent/<nome>`; as URLs são do DNS interno do cluster, então de fora use o port-forward.
- **Cuidado ao sondar o caminho antigo:** `GET /api/a2a/kagent/<nome>/.well-known/agent.json` responde **HTTP 200 com corpo vazio**. Não é um agente vivo; o caminho 0.x continua morto. Cheque o corpo, não só o status.

### 3.3 Agents como MCP

O controller expõe um MCP server em `http://localhost:8083/mcp` que lista as agents e sessões como tools; serve para testar um agente a partir do Claude Code/Cursor (`claude mcp add --transport http kagent http://localhost:8083/mcp`). Fonte: [Agents via MCP](https://kagent.dev/docs/kagent/latest/examples/agents-via-mcp/).

**Atenção:** o padrão é `config.server.auth.mode: insecure`; qualquer um que alcance a 8083 invoca qualquer agente. Port-forward só local.

### 3.4 Testes e evals do próprio projeto

Fonte: [CONTRIBUTING.md › Testing](https://github.com/kagent-dev/kagent/blob/main/CONTRIBUTING.md#testing), [go/core/test/e2e](https://github.com/kagent-dev/kagent/tree/main/go/core/test/e2e).

- Unit: `go test -race -skip 'TestE2E.*' -v ./...` (Go), `helm unittest helm/kagent`, `uv run pytest ./packages/**/tests/` (Python), `npm run test` (UI).
- E2E: em kind, com agentes reais e **LLM real ou mock** (`go/core/hack/mockllm`, pacote `github.com/kagent-dev/mockllm`). Cobrem A2A HTTP, MCP, skills, scheduled runs, HITL (`ask_user`), sandbox, suspend/resume, compaction etc. Rodam contra a API pública com `KAGENT_E2E_API_URL=http://<controller>:8083`.
- **Evals: não há** feature de avaliação de qualidade documentada no kagent 1.0 (nem no índice da doc). Caminho prático: tracing OTel ([Tracing](https://kagent.dev/docs/kagent/latest/observability/tracing/)) para o Langfuse que já temos, e um conjunto de prompts fixos rodados por `kagent agent invoke` ou A2A, comparando saídas. Para respostas verificáveis por máquina existe **structured output** (JSON Schema no AgentTemplate).

## 4. Recursos e chaves

- **CPU/RAM mínimos para laptop: não documentados** (nem na doc de instalação nem em [Operational considerations](https://kagent.dev/docs/kagent/latest/operations/operational-considerations/)). O install de avaliação sobe 1 controller, 1 Worker (`kagent-default`), PostgreSQL, tools, UI, atelet e o Substrate; estimar com folga (Docker Desktop com 4+ CPU e 8+ GB é palpite, não fonte).
- **Chaves:** o install lê a chave do provedor do ambiente e cria o `default-model-config`. Provedores na 1.0: OpenAI, Anthropic, Gemini, Azure OpenAI, Azure AI Foundry, Bedrock, Mistral, xAI, Ollama e qualquer endpoint OpenAI-compatible; Vertex AI e SAP AI Core **não** rodam na 1.0. Fonte: [Configure model providers](https://kagent.dev/docs/kagent/latest/setup/model-providers/).
- **Sem chave paga:** [Ollama](https://kagent.dev/docs/kagent/latest/setup/model-providers/ollama/) no cluster ou na máquina.
- As chaves ficam em Secret (`kagent-openai` etc.); nunca no repo. Rotação: [Operational considerations](https://kagent.dev/docs/kagent/latest/operations/operational-considerations/#rotate-the-model-provider-api-key).

## 5. O que foi validado

### 5.1 Num cluster real (EKS Auto Mode 1.37, kagent 1.0.1, 25/11/2026)

Tudo abaixo foi executado contra o cluster `sre-day-kagent`, com `kagent` CLI 1.0.1 e port-forward do controller em `localhost:8083`.

**Instalação (diferenças em relação ao caminho kind):**

- `kagent install` exige `OPENAI_API_KEY` no ambiente mesmo quando o Secret `kagent-openai` já existe (ESO). Sem ela: `OPENAI_API_KEY is not set`. Lemos a chave do SSM para a variável só dentro do processo, sem imprimir.
- Na segunda tentativa o CLI instalou CRDs, podcert, atelet e substrate, mas saiu com `failed to run helm (output omitted because it may contain credentials)` no passo do chart `kagent` (o Postgres de dev ainda estava montando `postgres-ca`: `combination of signerName and labelSelector matched zero ClusterTrustBundles`, que se resolve sozinho). Terminamos com o próprio chart: `helm upgrade --install kagent oci://ghcr.io/kagent-dev/kagent/helm/kagent --version 1.0.1 -n kagent --wait -f values/kagent.yaml` (é o fallback de `scripts/install-kagent.sh`). Funcionou.
- No Auto Mode o worker gVisor fica `Pending` ("didn't match Pod's node affinity/selector") até existir o NodePool `sre-day` com `user.max_user_namespaces=65536`. O NodeClass dele **tem que copiar role, subnets e security group do NodeClass `default` do cluster atual** (mudam a cada recriação, e `spec.role` é imutável). `scripts/enable-userns.sh` agora lê isso do cluster em vez de IDs fixos.
- Um `Harness` precisa estar `Ready` e o `kagent-default` WorkerPool com 1 réplica pronta antes dos Agents ficarem `Ready`. `pin-harness-image.sh` sem `SRC_HARNESS` pega o primeiro Harness (`claude-default`), que não tem imagem; use `SRC_HARNESS=kagent-default`.

**Loop de edição (Agent/AgentTemplate), testado com o template do `bug-developer`:**

| Passo | Resultado observado |
| --- | --- |
| `kagent agent session create --agent bug-developer` (sessão A) | `preparedRevision` = `ef09018a…`; `kagent agent invoke` respondeu normalmente |
| `kubectl apply` do **AgentTemplate** com prompt alterado ("comece toda resposta com REV2") | `status.desiredRevision` mudou para `fdb7880a…`; em menos de 10 s `latestSuccessfulRevision` igualou, `Ready=True`. A `generation` do **Agent** não mudou (a mudança foi no template, e o Agent a absorve) |
| Invoke na sessão A (antiga) | resposta **sem** `REV2` (continua na revisão antiga) |
| Sessão B criada depois | `preparedRevision` = `fdb7880a…`; resposta começou com `REV2` |
| `kubectl apply` com `modelConfig` inexistente | Agent `Ready=False`, `ResolvedRefs=False` ("resolve ModelConfig … not found"), `desiredRevision` vazio, **`latestSuccessfulRevision` preservado**; uma sessão nova criada nesse intervalo ainda veio com `preparedRevision=fdb7880a…` (última boa) |
| Re-apply do YAML original | `Ready=True` de novo em ~20 s |

Ou seja: o controle certo para ver a revisão é `kubectl get agent X -o jsonpath='{.status.desiredRevision} {.status.latestSuccessfulRevision}'`, e `session.preparedRevision` mostra com qual revisão cada sessão nasceu.

**Teste/A2A:** `kagent agent invoke` respondeu no `bug-developer` (Anthropic) e o `SendMessage` da seção 3.2 respondeu no `plantonista` (OpenAI). As tools do `kagent-tool-server` funcionaram (o `bug-developer` listou os namespaces do cluster).

**Resolvido (issue #6):** o `grafana-mcp` ficava `Accepted=False` (`calling "initialize": sending "initialize": Forbidden`) porque o mcp-grafana valida o header `Host` (proteção contra DNS rebinding) e só aceitava localhost; o kagent chama pelo DNS do Service. Fix: `--allowed-hosts` com os Hosts do Service em `demo/05-sre-observability/remotemcpserver-grafana.yaml`. O `sao-jeronimo-runbooks` ficava `Accepted=False` porque a imagem `sao-jeronimo-rag:demo` não existia no cluster; `scripts/build-sao-jeronimo.sh` faz build/push no ECR e aponta o Deployment para o digest. Com os dois aplicados, os servers descobrem as tools (80 no grafana-mcp, 1 no sao-jeronimo-runbooks) e os Agents ficam `Ready` com elas.

### 5.2 No box, com kind (tentativa anterior, 25/11/2026)

- **Funcionou:** Docker 26 + kind v0.33 + `kindest/node:v1.37.0`; CLI `kagent` 1.0.1 instalado pelo `get-kagent`; `kagent install` começou (CRDs, CA, controller de PodCertificate).
- **Travou:** os nós do kind **não têm saída de rede** no box (o egress do box é um túnel só para processos do host). O PostgreSQL de dev é fixado por digest e `kind load` não preserva o digest; o install abortou em `failed to wait for bundled PostgreSQL`. Por isso o loop foi validado no EKS (5.1), e no Mac com Docker Desktop (rede normal) o caminho kind deve funcionar.

### 5.3 PromQL inválido com `admissionWebhooks` desligado (premissa do slide 25)

kube-prometheus-stack 93.10.0 (operator v0.95.2) com `prometheusOperator.admissionWebhooks.enabled: false`. **Também é preciso `prometheusOperator.tls.enabled: false`**; sem isso o chart falha no render (`tls.enabled is true, but neither the certgen job … nor cert-manager … is enabled`). Não existe `ValidatingWebhookConfiguration` de Prometheus no cluster. Um `PrometheusRule` com `expr: sum(rate(http_requests_total[5m]) by (job) >` (parêntese mal posicionado e comparação sem lado direito) no namespace `demo`:

- `kubectl apply` **aceita** (o CRD não valida PromQL): `prometheusrule.monitoring.coreos.com/test-invalid-promql created`.
- O operator descarta a regra e só registra:

```text
ts=2026-11-26T02:28:48.709Z level=info caller=/workspace/pkg/operator/rules.go:147 msg="invalid rule" component=prometheus-controller key=observability/kube-prometheus-stack-prometheus prometheusrule=test-invalid-promql prometheusrule-namespace=demo err="5:11: group \"test-invalid\", rule 1, \"BrokenAlert\": could not parse expression: 1:35: parse error: unexpected <by> in aggregation"
ts=2026-11-26T02:28:48.711Z level=warn caller=/workspace/pkg/operator/rules.go:282 msg="skipping prometheusrule" component=prometheus-controller key=observability/kube-prometheus-stack-prometheus error="invalid rule" prometheusrule=test-invalid-promql namespace=demo
```

- **Detalhe que o slide deve levar em conta:** o operator também grava um **Event `Warning` `InvalidConfiguration`** no namespace da regra (`PrometheusRule test-invalid-promql was rejected due to invalid configuration: invalid rule`), visível com `kubectl -n demo get events`. O objeto `PrometheusRule` continua existindo, sem `status` de erro. O `Prometheus` segue `Reconciled=True`.
- Ou seja, o erro não fica só no log: aparece nos logs do operator **e** em um Event. Quem só olha `kubectl get prometheusrule` ou o Alertmanager não vê nada. A regra de teste e o namespace foram removidos depois.

## Fontes

- Install: https://kagent.dev/docs/kagent/latest/setup/installation/
- Your first agent / MCP tool: https://kagent.dev/docs/kagent/latest/get-started/your-first-agent/ · https://kagent.dev/docs/kagent/latest/get-started/your-first-mcp-tool/
- System prompts: https://kagent.dev/docs/kagent/latest/agents/system-prompts/
- Bring your own agent: https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/
- A2A: https://kagent.dev/docs/kagent/latest/examples/a2a-agents/
- Agents via MCP: https://kagent.dev/docs/kagent/latest/examples/agents-via-mcp/
- CLI: https://kagent.dev/docs/kagent/latest/reference/cli/kagent-apply/ · https://kagent.dev/docs/kagent/latest/reference/cli/kagent-dashboard/ · https://kagent.dev/docs/kagent/latest/reference/cli/kagent-agent-invoke/
- Model providers: https://kagent.dev/docs/kagent/latest/setup/model-providers/
- Repo: https://github.com/kagent-dev/kagent (README.md, DEVELOPMENT.md, CONTRIBUTING.md, Makefile, go/core/test/e2e/README.md)
