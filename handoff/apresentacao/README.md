# Handoff da apresentação — SRE Day 02/12/2026

Talk: **Cluster Agêntico com kagent**, SRE Day, 2 de dezembro de 2026, Campinas.
Repo: [gabriel-dantas98/sre-day-2026-cluster-agentico-kagent](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent).
Cluster de demo: EKS `sre-day-kagent` (us-east-1). UI: https://kagent.sre-day.gdantas.com.br — Langfuse: https://langfuse.sre-day.gdantas.com.br (projeto `sre-day-kagent`).

Esta pasta é uma cópia (não um move) dos assets prontos para o agente de apresentação. Os originais continuam em `demo/`, `slides/assets/` e `slides/deck/assets/scenes/`. Sem segredos.

## O que tem aqui

| pasta | origem | o quê |
| --- | --- | --- |
| [`video/`](video/) | `demo/video/full-demo.mp4` | demo completa, 1920×1080, ~5 min 02 s, sem áudio |
| [`kagent-ui/`](kagent-ui/) | `slides/assets/kagent-ui/` | prints reais da UI do kagent (lista, tools, chat, MCP, sessões) |
| [`langfuse/`](langfuse/) | `slides/assets/langfuse/` | traces e dashboards reais (custo por agente/sessão, tokens, latência) |
| [`demo/`](demo/) | `slides/assets/demo/` | prints da demo: argo-ui + conversa do `primeiro-agente` |
| [`logos/`](logos/) | `slides/assets/logos/` | logos CNCF + IA (SVG e PNG 512 px) |
| [`cenas/`](cenas/) | `slides/deck/assets/scenes/` | cenas/rascunhos do deck (GIFs, MP4s, prompts) |

Cada subpasta tem um `CONTEXT.md` descrevendo os arquivos.

## Passos da demo (o vídeo segue esta ordem)

1. Helm: kagent, kagent-crds, substrate (Agent Substrate / `ate-system`), argo-events.
2. Controllers rodando: pods em `kagent`, `ate-system`, `argo-events`.
3. CRDs novos: `api.kagent.dev`, `ate.dev`, `argoproj.io`.
4. Primeiro agente: ModelConfig → RemoteMCPServer → AgentTemplate → Agent (`demo/first-agent/`), Ready em ~7 s.
5. Chat: leitura (pods/réplicas) e execução (`k8s_scale` 1→3 no `demo-agente/web`), depois a mesma conversa na UI do kagent.
6. Argo Events + UI própria (`demo-ui` / argo-ui): ConfigMap → EventSource → Sensor → A2A → resposta do agente.
7. Tracing: OTel → Langfuse (lista, detalhe, geração com tokens/custo, tool call, Home, Sessions, Users, dashboard de custo).

O roteiro reproduzível está em `demo/full-demo.sh` e `demo/README.md` (raiz do repo, não nesta pasta).

## Onde encaixar no deck (sugestão)

Numeração baseada no deck atual; ajustar se os slides tiverem mudado.

| asset | slide sugerido |
| --- | --- |
| `logos/` | capa, stack, “ferramentas” |
| `kagent-ui/04-mcp-servers.png` | ~10 (MCP servers / tools) |
| `kagent-ui/01-lista-agentes.png` + `05-sessoes.png` | ~13 (agentes no cluster) |
| `kagent-ui/02-detalhe-bugadeiro-tools.png` | ~16 (persona + tools) |
| `kagent-ui/03-conversa-bugadeiro.png` e/ou `demo/kagent-conversa-primeiro-agente.png` | ~19 (chat de leitura/execução) |
| `demo/argo-ui-*.png` | ~29b (Argo Events → agente) |
| `langfuse/01–05` | observabilidade: um trace com spans e tool calls |
| `langfuse/06–10` | dashboards de custo por agente, sessão, usuário |
| `video/full-demo.mp4` | bloco de demo (no lugar de botões ao vivo, se precisar) |
| `cenas/*` | vinhetas / transições do roteiro; ver `CONTEXT.md` de cenas |

## Real vs rascunho

**Real (gravado/capturado no cluster):** o vídeo inteiro, todos os prints de `kagent-ui/`, `demo/` e `langfuse/`, os logos oficiais.

**Rascunho / incompleto:** as cenas em `cenas/` — baleia, nginx, vigia-plantao e promql-quebrado têm draft + GIF/MP4 de rascunho; argo-events, grafos-dashboards, helm-gitops, jeronimo-postmortem e pr-humano estão só com `prompts.md` (ainda não geradas). Precisa de crédito Fal para motion de verdade.

## Lacunas úteis para quem monta o deck

- No Langfuse, Input/Output de algumas generations aparece como `undefined` (tokens, custo e latência vêm corretos; argumentos das tools também).
- Spans HTTP do `kagent-controller` (`POST /mcp`, `CreateSession`, `SendMessage`) não têm nome de agente; o dashboard mostra essas linhas com custo $0. Traces antigos (antes do processor `transform/langfuse`) aparecem como `n/a`.
- A tabela nativa de Sessions ainda mostra Total $0.00; o custo por sessão está no dashboard customizado e na API de metrics.
- O alvo da execução no vídeo é `demo-agente/web`, não o `demo-nginx` (ArgoCD com selfHeal desfazia o scale).
- O `primeiro-agente` escala sem HITL (para caber no vídeo). O `plantonista` segue com `requireApproval`.
- Codex não tem logo oficial distinto: use o da OpenAI. ExternalDNS só tem PNG. Karpenter não tem variante branca.
- Whoami (fotos, QR) está em `slides/assets/whoami/`, fora desta pasta.
