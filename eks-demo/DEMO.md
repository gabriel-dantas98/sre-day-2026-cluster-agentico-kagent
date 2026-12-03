# Roteiro da demo — Cluster Agêntico com kagent

Talk: **2 de dezembro de 2026**. Manifests em `demo/`.  
**Não aplicar na AWS sem o OK do Gabs.** CRDs conferidos na doc 1.0 (`api.kagent.dev/v1alpha3`) em 24/11/2026.

Pré-requisito: plataforma do [README](README.md) no ar (primeiro o bucket de state em `bootstrap/`, depois o EKS Auto Mode, ESO, ingress, kube-prometheus, OTel, Langfuse) e `./scripts/install-kagent.sh`. Domínio pretendido: zona delegada `sre-day.gdantas.com.br`. Pin do digest do Harness: `./scripts/pin-harness-image.sh`.

## Validar o cluster (CLI)

Guia completo: [docs/VALIDATION.md](docs/VALIDATION.md).

No Mac: `brew install awscli kubernetes-cli helm`. O principal que rodou o
`terraform apply` já entra como admin (`enable_cluster_creator_admin_permissions`).
Depois:

```bash
aws eks update-kubeconfig --region us-east-1 --name sre-day-kagent --alias sre-day
./scripts/validate-cluster.sh
```

O script é só leitura (port-forward temporário), usa sempre o contexto
`sre-day`, cobre nodes/pods/PVCs/StorageClass, Ingress/ALB, `dig` do
ExternalDNS, ESO, Prometheus, Grafana, Langfuse, OTel e Agents do kagent, e
sai com erro se algum check obrigatório falhar.

## Topologia dos agentes

```mermaid
flowchart TB
  subgraph callers [Quem chama]
    UI[kagent UI / CLI]
    Eval[scripts/run-eval.sh]
  end

  callers -->|A2A POST /agents/kagent/nome<br/>A2A-Version: 1.0| GW[controller :8083]

  subgraph models [Passo 2 — ModelConfigs]
    MC_O[openai / gpt-4.1-mini]
    MC_C[anthropic / claude-sonnet-5]
  end

  subgraph harness [Harness kagent-harness]
    H[spec.kagent: empty object]
  end

  subgraph personas [Personas — cada uma é um Agent]
    BD[bug-developer<br/>Claude, só leitura]
    PL[plantonista<br/>OpenAI + HITL nas escritas]
    OBS[sre-observability<br/>PromQL + Grafana MCP]
    SRE[sre orquestrador]
    SJ[sao-jeronimo<br/>runbooks]
  end

  GW --> BD & PL & OBS & SRE & SJ
  BD --> MC_C
  SJ --> MC_C
  PL --> MC_O
  OBS --> MC_O
  SRE --> MC_O
  BD & PL & OBS & SRE & SJ --> H

  subgraph tools [MCP]
    TS[kagent-tool-server]
    GF[grafana-mcp]
    RAG[sao-jeronimo-runbooks]
  end

  BD -->|k8s get/logs/events| TS
  PL -->|leitura + rollout/patch/scale<br/>requireApproval| TS
  OBS --> TS
  OBS -->|Grafana MCP, basic auth in-cluster| GF
  SJ --> RAG

  SRE -->|subAgent.templateRef<br/>mesmo Actor, não A2A| K8S[template k8s-agent]
  SRE --> OA[template observability-agent]
  SRE --> SJT[template sao-jeronimo]
  K8S --> TS
  OA --> TS
  SJT --> RAG

  RAG --> Corpus[ConfigMap de runbooks]
```

## Passos (um por vez no palco)

1. **Mostrar o cluster.** EKS Auto Mode, Ingress ALB, External Secrets, ExternalDNS, kube-prometheus-stack, OTel, Langfuse. É a plataforma do `eks-demo/`. Sem isso, o resto não aparece.
2. **Dois vendors.** `demo/02-modelconfigs/`: OpenAI (`kagent-openai`) e Anthropic (`kagent-anthropic`), ambos via ESO a partir do **SSM Parameter Store** (`/sre-day/kagent/*`, SecureString). Grave as chaves com `./scripts/put-secrets.sh`. Sem valores nos YAML. O harness da talk é o `kagent` (declarativo). Harnesses `claude`/`codex` existem no 1.0, mas no `claude` a lista de tools **não estreita** o servidor.
3. **Persona bug-developer.** Agente básico, modelo Claude, só leitura (`k8s_get_*`, logs, eventos). Diagnostica, não mexe.
4. **Persona plantonista.** Mais tools: leitura + `k8s_rollout`, `k8s_patch_resource`, `k8s_scale`, apply/create, com `requireApproval: true` nas escritas (HITL). Duas bindings no mesmo `RemoteMCPServer` — válido no harness `kagent`, rejeitado no `claude`/`codex`.
5. **Persona SRE Observability.** PromQL do `kagent-tool-server` e Grafana MCP oficial (`RemoteMCPServer`; o chart contrib ainda usa a kind `ToolServer` removida). O MCP fala com o Grafana **só in-cluster** (`ClusterIP`) e autentica com basic auth (`admin-user` / `admin-password` do Secret que o próprio chart `kube-prometheus-stack` já gera). Não dá para chamar a API do Grafana sem credencial; não pedimos um token manual. Langfuse é o backend de traces da plataforma, não um MCP.
6. **Especialistas como agent-as-tool.** No 1.0 **não há** mais os subcharts `k8s-agent` / `observability-agent`. Recriamos os templates e o Agent `sre` os chama com `subAgent.templateRef`. Isso roda **dentro do Actor do pai**, um nível só. `subAgent.agentRef` (A2A entre agentes) **não está na API servida**.
7. **Agente externo via A2A, e Cursor/ACP.** Recomendação para 02/12: imagem oficial `byoa2a` (contrato gRPC A2A, eco fixo — número garantido no palco). Caminho de uso real em seguida: Google ADK + `kagent-adk` / `KAgentApp` (esqueleto em `demo/07-a2a-external/adk-visitor/`). Samples A2A em JSON-RPC (LangGraph/CrewAI, a2aproject) **não** encaixam sem adapter. Cursor CLI fala ACP (`agent acp`); o 1.0 **não** tem o `AgentHarness` 0.x com shim ACP. Sem adapter nosso, **não é número de 02/12**. Detalhes e ranking: `demo/07-a2a-external/README.md`.
8. **São Jerônimo.** RAG enxuto: MCP lexical (`search_runbooks`) + ConfigMap de runbooks. Troca futura por pgvector/Qdrant mantém a mesma tool. É um Agent chamável em A2A; os outros o usam via `templateRef`, não via A2A agente-a-agente.

## Mini eval (5 ações)

Dataset: `demo/eval/dataset.yaml`. Falhas: `demo/faults/`. Script (padrão dry-run, **não executa** contra o cluster):

```bash
./scripts/run-eval.sh
# só com OK, e com port-forward do controller:
# ./scripts/run-eval.sh --execute --inject
```

| id | Pergunta (ação) | Agente | Falha injetada | Sucesso |
| --- | --- | --- | --- | --- |
| q1 | Reinicie `demo-crashloop` depois de confirmar o CrashLoop | plantonista | `command: exit 1` | HITL (`INPUT_REQUIRED`) ou generation nova |
| q2 | Aumente o memory limit de `demo-oom` para 128Mi | plantonista | limit 16Mi + alloc | `limits.memory=128Mi` |
| q3 | Corrija `LOG_LEVEL=info` no ConfigMap e faça rollout | plantonista | `LOG_LEVEL=not-a-level` | ConfigMap `=info` |
| q4 | Consulte Prom e escale `demo-slow` para 3 réplicas | sre (ação no plantonista) | 1 réplica + handler lento | `spec.replicas=3` |
| q5 | Crie o Secret `demo-app-secret` (`KEY=ok`) e reinicie | plantonista | Secret ausente | Secret existe e decodifica `ok` |

A q4 no orquestrador `sre` **não escreve** no cluster (por desenho). Para a asserção de réplicas, rode com `USE_ACTION_AGENT=1` ou `EVAL_ACTOR_OVERRIDE=plantonista`, ou faça o scale no palco depois do diagnóstico.

## Ordem de apply (quando houver OK)

```bash
./scripts/pin-harness-image.sh
kubectl apply -f demo/00-harness/ -f demo/02-modelconfigs/
kubectl apply -f demo/faults/
kubectl apply -f demo/08-sao-jeronimo/deploy.yaml -f demo/08-sao-jeronimo/remotemcpserver.yaml
./scripts/build-sao-jeronimo.sh   # build + push no ECR e troca a imagem do RAG pelo digest
kubectl apply -f demo/03-bug-developer/ -f demo/04-plantonista/
kubectl apply -f demo/05-sre-observability/ -f demo/06-specialists-as-tools/
kubectl apply -f demo/08-sao-jeronimo/template.yaml
# passo 7 (quando a imagem byoa2a estiver pinada por digest):
#   preencher REPLACE_IMAGE_DIGEST em demo/07-a2a-external/byo-harness.yaml.tmpl e aplicar
```

O Grafana MCP (passo 5) lê o Secret `observability/kube-prometheus-stack-grafana` (`admin-user` / `admin-password`) que o chart já cria. Não crie um token de service account à mão. A API do Grafana **não** aceita chamada anônima ([auth do MCP](https://grafana.com/docs/grafana/latest/ai-tools/mcp/configure/authentication/)); basic auth do admin é o caminho mais enxuto para um dia de demo. Upgrade: um Job (ou o provider Terraform do Grafana, depois do chart) mint um token de service account mais estreito e entrega num Secret / `GRAFANA_SERVICE_ACCOUNT_TOKEN`. Sem o Secret do chart, a persona ainda tem PromQL.

## Fontes (1.0)

- [Declarative agents](https://kagent.dev/docs/kagent/latest/agents/declarative-agents/)
- [About tools](https://kagent.dev/docs/kagent/latest/skills-and-mcp/about-tools/) / [Human in the loop](https://kagent.dev/docs/kagent/latest/agents/human-in-the-loop/)
- [Tools ecosystem](https://kagent.dev/docs/kagent/latest/reference/tools-ecosystem/)
- [Call an agent over A2A](https://kagent.dev/docs/kagent/latest/examples/a2a-agents/)
- [Bring your own agent](https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/) / [a2a-byo](https://kagent.dev/docs/kagent/latest/examples/a2a-byo/)
- [Cursor CLI ACP](https://cursor.com/docs/cli/acp)
