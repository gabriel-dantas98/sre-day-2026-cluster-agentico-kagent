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
export SESSION_ID=$(kagent agent session create --agent my-first-agent -o json | jq -r '.session.id')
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

(O corpo exato do `SendMessage` está no exemplo da doc; não copiei aqui para não fixar um formato que não testei.)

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

## 5. O que foi validado no box (25/11/2026)

- **Funcionou:** Docker 26 + kind v0.33 + `kindest/node:v1.37.0`; CLI `kagent` 1.0.1 instalado pelo `get-kagent`; `kagent install` começou (CRDs, CA, controller de PodCertificate).
- **Travou:** os nós do kind **não têm saída de rede** no box (o egress do box é um túnel só para processos do host; DNS e TCP de dentro do container falham). Carreguei a imagem do PodCertificate com `kind load` e ele subiu, mas o PostgreSQL de dev é fixado por digest (`postgres:18-alpine@sha256:…`) e `kind load` não preserva o digest do registry; o install abortou em `failed to wait for bundled PostgreSQL`.
- **Não validado:** invoke de agente. Ambiente removido (cluster kind apagado, imagens podadas, dockerd parado).
- **Para fechar a validação:** rodar no Mac (Docker Desktop tem rede normal) ou, no box, subir dois registries pull-through (docker.io e ghcr.io) em `--network host` e configurar `containerdConfigPatches` do kind com esses mirrors.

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
