# Passo 7 — agente externo via A2A, e Cursor via ACP

Nada deste diretório se aplica no cluster até a gente piná-lo com digest e
construir a imagem. É o roteiro da investigação, com as fontes.

## Ranking para 02/12 (prontidão)

| # | Candidato | Prontidão p/ 02/12 | Uso no palco | Fonte |
| --- | --- | --- | --- | --- |
| 1 | Imagem oficial de contrato `go/core/test/byoa2a` (kagent / Solo) | **Alta.** Build + pin de digest + o molde `byo-harness.yaml.tmpl`. Fala o gRPC que o harness `byo` exige. | Eco / string fixa: prova o contrato A2A, não um especialista útil. | [Run your own agent image](https://kagent.dev/docs/kagent/latest/examples/a2a-byo/), [Bring your own agent](https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/) |
| 2 | Google ADK empacotado com `kagent-adk` / `KAgentApp` | **Média.** É o caminho oficial de “agente de verdade”, mas precisa de imagem nossa, card, e **chave do modelo dentro do Actor** (o ModelConfig gerenciado **não** é injetado no harness `byo`; `spec.env` só aceita literais, sem `secretKeyRef`). Esqueleto em `adk-visitor/`. | Visitante / “explica o cluster” — caso de uso de palco melhor que o eco. | [Bring your own agent — Option: Python](https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/), [Google ADK](https://google.github.io/adk-docs/) |
| 3 | Samples A2A da comunidade (a2aproject, ADK `to_a2a` em Cloud Run, servidores LangGraph / CrewAI / `kagent-langgraph` / `kagent-crewai` / `kagent-openai`) | **Baixa** para 02/12. Falam **JSON-RPC HTTP**. O BYO do kagent 1.0 **não alcança** um serviço que só fala JSON-RPC, e não há CR `RemoteA2AAgent` apontando para URL externa. | Só com um adapter gRPC que a gente ainda não tem. | [A2A samples](https://github.com/a2aproject/a2a-samples), limitações em [Bring your own agent](https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/) |

**Recomendação:** no palco de 02/12, o número garantido é o **byoa2a oficial** (item 1). O ADK visitor (item 2) é o follow-up de caso de uso, se der tempo de build/pin antes da talk. Não planejar JSON-RPC externo nem Cursor/ACP como número.

## A2A externo: o que o harness exige

O harness `byo` **exige**:

- `spec.byo: {}`
- `workload.image` pinado por `sha256` (tag sozinha é rejeitada)
- `workload.command` preenchido
- gRPC A2A na porta 80 (`lf.a2a.v1.A2AService`), **não** JSON-RPC
- `GET /readyz` na porta 8081

Fonte do contrato: [Bring your own agent](https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/).

Também **não existe** no 1.0 um CR do tipo "RemoteA2AAgent" apontando para uma
URL externa. O jeito de trazer um agente de fora para dentro do kagent é a
imagem BYO. Quem chama de fora (CLI, `run-eval.sh`, um bot) usa o gateway do
controller em `/agents/{namespace}/{name}`.

`subAgent.agentRef` (especialista com Session/Actor próprios, falando A2A) **não
está na API servida**. Entre agentes do cluster, o 1.0 só oferece
`subAgent.templateRef` (mesmo Actor do pai). Fonte: [Core concepts — Subagent tools](https://kagent.dev/docs/kagent/latest/about/core-concepts/).

O manifesto `byo-harness.yaml.tmpl` é o molde do item 1: troque
`REPLACE_IMAGE_DIGEST` depois do `make build-byo-a2a`. O esqueleto ADK está em
`adk-visitor/` + `adk-visitor-harness.yaml.tmpl`.

## Cursor via ACP: viável, mas não está pronto para 02/12

O que existe de verdade:

- Cursor CLI fala **ACP** (Agent Client Protocol) em stdio JSON-RPC:
  `agent acp`. Auth via `cursor_login` / `agent login`.
  Fonte: [Cursor CLI ACP](https://cursor.com/docs/cli/acp).
- kagent **0.x** tinha `AgentHarness` com um `acp-shim` (WebSocket ↔ stdio) para
  OpenClaw/Hermes. Esse recurso **foi removido no 1.0**.
  Fontes: [Agent Harness 0.x](https://kagent.dev/docs/kagent/0.x/concepts/agent-harness/),
  [release notes 1.0](https://kagent.dev/docs/kagent/latest/reference/release-notes/1.0/).
- O harness `byo` do 1.0 **não** é um servidor ACP. Ele espera A2A gRPC.

Para rodar um Cursor agent dentro do kagent hoje seria preciso **uma imagem
adapter** que:

1. autentique o CLI no sandbox (login interativo ou credencial — ruim/frágil
   num Actor gVisor, e a licença/ToS do Cursor para isso não está clara);
2. suba `agent acp` em stdio;
3. faça a ponte ACP JSON-RPC ↔ `lf.a2a.v1.A2AService` + `/readyz:8081`;
4. trate `session/request_permission` (HITL).

Não há adapter oficial publicado. **Não planejar isso como número da talk em
02/12.** Dá para citar na seção "o que vem depois": A2A nativo já, ACP/Cursor
só com um shim que a gente ainda não tem.
