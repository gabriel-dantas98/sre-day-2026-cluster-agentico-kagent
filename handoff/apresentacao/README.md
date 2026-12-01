# Handoff da apresentação — SRE Day 02/12/2026

Talk: **Cluster Agêntico com kagent**, SRE Day, 2 de dezembro de 2026, 16h30, Campinas.
Repo: [gabriel-dantas98/sre-day-2026-cluster-agentico-kagent](https://github.com/gabriel-dantas98/sre-day-2026-cluster-agentico-kagent).
Cluster de demo: EKS `sre-day-kagent` (us-east-1). UI: https://kagent.sre-day.gdantas.com.br — Langfuse: https://langfuse.sre-day.gdantas.com.br (projeto `sre-day-kagent`). Página publicada pelo agente: https://palestra.sre-day.gdantas.com.br.

Esta pasta é uma cópia (não um move) dos assets prontos para montar o deck (passar para o Claude). Os originais continuam em `demo/`, `slides/assets/` e `slides/deck/assets/scenes/`. Sem segredos.

## O que tem aqui

| pasta | origem | o quê |
| --- | --- | --- |
| [`video/`](video/) | `demo/video/full-demo.mp4` | demo curta, 1920×1080, **3 min 01 s**, sem áudio (substitui o corte de 28/11) |
| [`talk-demo/`](talk-demo/) | `slides/assets/talk-demo/` | prints da demo nova: UI, 3 perguntas, página ao vivo, traces |
| [`kagent-ui/`](kagent-ui/) | `slides/assets/kagent-ui/` | prints anteriores da UI (lista, tools, chat do Bugadeiro, MCP, sessões) |
| [`langfuse/`](langfuse/) | `slides/assets/langfuse/` | traces e dashboards de custo (01–10, de antes desta regravação) |
| [`demo/`](demo/) | `slides/assets/demo/` | prints da demo antiga (argo-ui + conversa com scale). **Não entram neste vídeo.** |
| [`logos/`](logos/) | `slides/assets/logos/` | logos CNCF + IA (SVG e PNG 512 px) |
| [`cenas/`](cenas/) | `slides/deck/assets/scenes/` | cenas/rascunhos do deck (GIFs, MP4s, prompts) |

Cada subpasta tem um `CONTEXT.md` descrevendo os arquivos.

## Passos da demo (o vídeo segue esta ordem)

Pedido do Gabs (30/11): menos passos, applies na ordem dos slides, chat na UI, o agente publica o nginx, depois o Langfuse.

1. **O que o Helm sobe.** O cluster já tem o chart (`kagent install --namespace kagent --profile minimal`). O vídeo *não* reinstala: mostra `helm list` (kagent, kagent-crds, substrate), os pods em `kagent` (controller, UI, tools/MCP, Postgres) e os CRDs `*.kagent.dev` / `*.ate.dev`.
2. **`kubectl apply` na ordem dos slides**, com um cut por arquivo: ModelConfig `primeiro-modelo` → AgentTemplate → RemoteMCPServer `primeiro-tools` → namespace `demo-palestra` + IngressClass `alb-public` (ALB **separado**, público) → ConfigMap da skill `palestra-page` → Agent `primeiro-agente` por último.
3. **UI do kagent + kubectl.** Sem curl. Dashboard, Agents, Models, MCP Servers, e um chat novo com `primeiro-agente`.
4. **Três perguntas no chat:** (1) nodes Ready e o que tem em `demo-palestra` (só leitura); (2) tools do MCP `primeiro-tools`, sem consultar o cluster; (3) o próprio agente sobe um nginx com a página da palestra e publica em https://palestra.sre-day.gdantas.com.br, usando a skill de design `palestra-page` (logo oficial do SREday, cor `#713660`, Montserrat/Roboto). Identidade em `demo/brand/`.
5. **A página ao vivo** no navegador, depois os **traces dessas mensagens no Langfuse** (generate_content do `primeiro-agente`, tool `k8s_apply_manifest`, tokens e custo).

O roteiro reproduzível está em `demo/talk-demo/README.md` e `demo/talk-demo.sh` (raiz do repo, não só nesta pasta). Reset depois da gravação: `./demo/talk-demo.sh reset`.

## Onde encaixar no deck (sugestão)

Numeração baseada no deck atual; ajustar se os slides tiverem mudado.

| asset | slide sugerido |
| --- | --- |
| `logos/` | capa, stack, “ferramentas” |
| `talk-demo/03-models.png` | ModelConfig |
| `talk-demo/04-mcp.png` e/ou `kagent-ui/04-mcp-servers.png` | ~10 (MCP servers / tools) |
| `talk-demo/02-agentes.png` e/ou `kagent-ui/01-lista-agentes.png` | ~13 (agentes no cluster) |
| `kagent-ui/02-detalhe-bugadeiro-tools.png` | ~16 (persona + tools) |
| `talk-demo/06-q1-cluster.png`, `07-q2-mcp.png`, `08-q3-deploy.png` | bloco da demo (as 3 perguntas) |
| `talk-demo/09-palestra.png` | a página no ar (logo oficial do SREday) |
| `talk-demo/12-palestra-skill-preview.png` e `13-palestra-com-url.png` | landing com logo oficial + URL (skill de design) |
| `talk-demo/10-langfuse-lista.png`, `11-langfuse-detalhe.png` | traces da demo |
| `langfuse/06–10` | dashboards de custo por agente, sessão, usuário |
| `video/full-demo.mp4` | bloco de demo (3 min 01 s) |
| `cenas/*` | vinhetas / transições; ver `CONTEXT.md` de cenas |
| `demo/argo-ui-*.png` | só se o deck ainda tiver o bloco de Argo Events (saiu desta demo) |

## Real vs rascunho

**Real (gravado/capturado no cluster):** o vídeo novo, todos os prints de `talk-demo/`, `kagent-ui/`, `demo/` e `langfuse/`, os logos oficiais.

**Rascunho / incompleto:** as cenas em `cenas/` — baleia, nginx, vigia-plantao e promql-quebrado têm draft + GIF/MP4 de rascunho; argo-events, grafos-dashboards, helm-gitops, jeronimo-postmortem e pr-humano estão só com `prompts.md` (ainda não geradas). Precisa de crédito Fal para motion de verdade.

## Lacunas úteis para quem monta o deck

- Corte cru nos trechos de terminal e no chat; na página ao vivo há zoom leve e barra de endereço composta (`https://palestra.sre-day.gdantas.com.br`).
- O IP atual do Mac pode estar fora do allowlist do ALB da plataforma (kagent/langfuse/grafana). A gravação da UI do kagent usou `kubectl port-forward`. Não abrir `0.0.0.0/0` nesse ALB; no dia da talk, incluir o IP do local (e o do Mac, se for apresentar de lá).
- No Langfuse, Input/Output de algumas generations aparece como `undefined` (tokens, custo e latência vêm corretos; o tool `k8s_apply_manifest` também).
- Spans HTTP do `kagent-controller` (`POST /mcp`, `CreateSession`, `SendMessage`) não têm nome de agente; o dashboard mostra essas linhas com custo $0. Traces antigos (antes do processor `transform/langfuse`) aparecem como `n/a`.
- A tabela nativa de Sessions ainda pode mostrar Total $0.00; o custo por sessão está no dashboard customizado e na API de metrics.
- `helm list` no terminal VHS quebra um pouco as colunas (timestamps longos). Os nomes dos releases e os CRDs/pods leem bem.
- O YAML do AgentTemplate é longo e também quebra linha no terminal 1920×1080.
- O DNS local do Mac às vezes não resolve `palestra.sre-day.gdantas.com.br` (alias + AAAA com EvaluateTargetHealth); a gravação usa 8.8.8.8 + `host-resolver-rules`.
- A IngressClass `alb-public` usa um ALB **separado** (`sre-day-palestra`). Não abrir `0.0.0.0/0` no ALB da plataforma (kagent/grafana/langfuse).
- Não mexer no `demo-nginx` (ArgoCD selfHeal). O alvo desta demo é o namespace `demo-palestra`.
- Whoami (fotos, QR) está em `slides/assets/whoami/`, fora desta pasta.
