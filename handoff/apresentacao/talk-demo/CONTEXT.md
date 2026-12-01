# talk-demo/

Prints da demo curta no EKS `sre-day-kagent`. Fonte: `slides/assets/talk-demo/`. Q1/Q2 e Langfuse são de 30/11/2026; Q3, a landing com logo oficial e a barra de endereço foram regravados em 01/12/2026 (America/Sao_Paulo).

| arquivo | o que mostra | encaixe no deck |
| --- | --- | --- |
| `01-home.png` | dashboard do kagent (6 agentes Ready, models, MCP, tools) | depois dos applies, “o que criamos” |
| `02-agentes.png` | lista com `primeiro-agente` Ready | ~agentes no cluster |
| `03-models.png` | ModelConfig `primeiro-modelo` (OpenAI, gpt-4.1-mini, Secret `kagent-openai`) | ~ModelConfig |
| `04-mcp.png` | RemoteMCPServer `primeiro-tools` | ~MCP |
| `05-chat-vazio.png` | New chat no `primeiro-agente` | transição para as perguntas |
| `06-q1-cluster.png` | Q1: nodes Ready + `demo-palestra` vazio (só leitura) | acesso ao cluster |
| `07-q2-mcp.png` | Q2: tools do MCP (`k8s_get_resources`, `k8s_describe_resource`, `k8s_get_events`, `k8s_apply_manifest`, `k8s_create_resource`) | conexão MCP |
| `08-q3-deploy.png` | Q3: o próprio agente aplica o nginx e devolve https://palestra.sre-day.gdantas.com.br | deploy ao vivo |
| `09-palestra.png` | a página pública no ar (logo oficial do SREday, título, Gabriel Dantas, 02/12/2026 16h30) | após o Q3 |
| `10-langfuse-lista.png` | traces `generate_content gpt-4.1-mini` do `primeiro-agente` (~23h31) | observabilidade |
| `11-langfuse-detalhe.png` | detalhe do Q3: tool `k8s_apply_manifest`, tokens e custo (~US$ 0,003) | observabilidade |

Sem senhas na tela. No Langfuse, Input/Output de algumas generations aparece `undefined` (tokens, custo, latência e o tool call vêm corretos).

O roteiro reproduzível está em `demo/talk-demo/README.md` e `demo/talk-demo.sh`.

| `12-palestra-skill-preview.png` | preview da landing com logo oficial do SREday, cores `#713660`, 16h30 (template da skill `palestra-page`) | após o Q3 |
| `13-palestra-com-url.png` | a mesma página com a barra de endereço `https://palestra.sre-day.gdantas.com.br` | após o Q3 |

A skill de design (`demo/talk-demo/skills/palestra-page/`, instalada no cluster como ConfigMap `palestra-page-skill`) é o que o agente deve usar no deploy. Identidade oficial em `demo/brand/` (site/repo do SREday). O kagent 1.0.1 só aceita skills via OCI com digest; git/S3 bloqueiam o Golden Actor, por isso a instalação na demo é o ConfigMap + o systemPrompt do AgentTemplate. O agente **não lê nem copia** o `template.html` (é grande por causa do logo embutido): monta o ConfigMap já existente no nginx (`key: template.html` → `path: index.html`, `mountPath: /usr/share/nginx/html`, **sem `subPath`**).

