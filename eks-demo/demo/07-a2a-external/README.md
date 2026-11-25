# Passo 7 — agente externo via A2A, e Cursor via ACP

Nada deste diretório se aplica no cluster até a gente piná-lo com digest e
construir a imagem. É o roteiro da investigação, com as fontes.

## A2A externo: candidato real

Melhor candidato **compatível com o harness `byo` do kagent 1.0**:

1. A imagem de teste oficial `go/core/test/byoa2a` do próprio kagent
   ([Run your own agent image](https://kagent.dev/docs/kagent/latest/examples/a2a-byo/)).
   Prova o contrato (gRPC `lf.a2a.v1.A2AService` na porta 80 + `GET /readyz` na 8081).
   A resposta é uma string fixa — serve para o palco mostrar o contrato, não um agente útil.
2. Um agente Google ADK empacotado com [`kagent-adk` / `KAgentApp`](https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/)
   (exemplo clássico: weather agent). Esse é o caminho "agente de verdade" no BYO.

O harness `byo` **exige**:

- `spec.byo: {}`
- `workload.image` pinado por `sha256` (tag sozinha é rejeitada)
- `workload.command` preenchido
- gRPC A2A na porta 80, **não** JSON-RPC
- `GET /readyz` na porta 8081

Fonte do contrato: [Bring your own agent](https://kagent.dev/docs/kagent/latest/agents/bring-your-own-agent/).

### O que não encaixa direto

Muitos samples A2A da comunidade (a2aproject, ADK "to_a2a" em Cloud Run, etc.)
falam **JSON-RPC HTTP**. O BYO do kagent **não alcança** um serviço que só fala
JSON-RPC. Sem um adapter gRPC, esses agentes não sobem no harness.

Também **não existe** no 1.0 um CR do tipo "RemoteA2AAgent" apontando para uma
URL externa. O jeito de trazer um agente de fora para dentro do kagent é a
imagem BYO. Quem chama de fora (CLI, `run-eval.sh`, um bot) usa o gateway do
controller em `/agents/{namespace}/{name}`.

`subAgent.agentRef` (especialista com Session/Actor próprios, falando A2A) **não
está na API servida**. Entre agentes do cluster, o 1.0 só oferece
`subAgent.templateRef` (mesmo Actor do pai). Fonte: [Core concepts — Subagent tools](https://kagent.dev/docs/kagent/latest/about/core-concepts/).

O manifesto `byo-harness.yaml.tmpl` é um molde: troque `REPLACE_IMAGE_DIGEST`
depois do `make build-byo-a2a`.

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
