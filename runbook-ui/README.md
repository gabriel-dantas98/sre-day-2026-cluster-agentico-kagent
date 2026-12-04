# — gd · runbook

Notebook de shell para a talk **Cluster Agêntico com kagent** (SRE Day, 02/12/2026). Cada célula é um comando do runbook; o output aparece ao vivo (SSE), fica gravado em disco e pode ser reproduzido depois. Visual do design system gdantas · Operator (tokens vendorizados em `public/vendor/`).

## Subir

```bash
cd runbook-ui
./start.sh          # live: roda de verdade, usando as credenciais AWS e o contexto kube do seu shell
./start.sh --dry    # simulado: nada é executado (bom para ensaiar e para desenvolver sem cluster)
# abre http://127.0.0.1:4747
```

Precisa de Node 20+ (uma dependência: `yaml`; o `start.sh` roda `npm install` na primeira vez). O servidor escuta só em `127.0.0.1`, recusa `Host`/`Origin` de fora e exige o header `X-Runbook` nos POSTs.

Para que o `put-secrets.sh` rode de dentro da UI, exporte `OPENAI_API_KEY` (e `ANTHROPIC_API_KEY`) **antes** de subir o servidor. Os valores nunca aparecem na saída: tudo que casa com `KEY|TOKEN|PASSWORD|SECRET` no ambiente, mais padrões `sk-…`, `AKIA…`, JWT e `NOME_SECRETO=valor`, vira `***`.

| var | padrão | para quê |
| --- | --- | --- |
| `PORT` | `4747` | porta |
| `REPO_DIR` | pasta acima de `runbook-ui/` | raiz que contém `eks-demo/` |
| `EKS_DIR` | `$REPO_DIR/eks-demo` | onde estão o Terraform, `demo/` e `scripts/` |
| `A2A_URL` | port-forward gerenciado em `:18083` | base do controller kagent para o painel de chat |
| `RUNS_DIR` | `runbook-ui/.runs` | onde ficam as execuções gravadas |

O `EKS_DIR` precisa ter os scripts e manifests da versão atual do repo (`install-argocd.sh`, `enable-userns.sh`, `demo/`, ...). Se a cópia local estiver velha, clone o repo e aponte `REPO_DIR` para ele, ou copie `eks-demo/` por cima (sem apagar `.terraform/` e `terraform.tfvars`).

## O que tem na tela

- **células** em ordem, vindas de `runbook.yaml`: markdown, shell e o painel de chat A2A.
- **rodar**, **parar**, **▶▶ daqui** (roda desta célula até o fim, para na primeira falha, pede confirmação nas perigosas), **rodar tudo**, `Shift+Enter` na célula em foco.
- saída com stdout (branco) e stderr (rosa), exit code, duração, recolher/expandir (por célula e todas).
- **histórico + replay**: cada execução vira `.runs/<id>.jsonl`. O seletor de histórico abre uma execução antiga, `↺ replay` toca com os tempos originais (4x), e o seletor de **sessão** no topo carrega todas as células de uma rodada de "rodar tudo".
- a coluna da esquerda é o ClusterGrid do runbook: um quadradinho por célula (verde ok, rosa falhou, âmbar rodando).
- **células perigosas**: `danger: apply` pede um clique em "confirmar e rodar"; `danger: destroy` só libera depois de digitar `destroy`. O servidor recusa a chamada sem a confirmação, não é só a UI.
- **chat A2A** (seção 7): escolha um agente, mande a mensagem; o servidor faz `SendMessage` (JSON-RPC, A2A 1.0) no gateway do controller via port-forward e mostra o texto, com o JSON bruto recolhido.

## Editar o runbook

Tudo está em `runbook.yaml` (formato no cabeçalho do arquivo). Recarregue a página para ver a mudança; ids precisam ser únicos. `live: true` marca célula que só lê ou é idempotente. `dry:` define a saída simulada no modo dry.

## Estrutura

```
runbook-ui/
  server.mjs        # http, SSE, execução, máscara de segredos, A2A, persistência
  lib/runbook-cells.mjs  # parser flat de células (servidor + npm test)
  runbook.yaml      # células
  start.sh
  public/           # index.html, app.js, style.css, sprites/, fonts/, vendor/ (tokens, components, pixel-icons)
  .runs/            # gerado, fora do git
```

## Evidência e testes

- `docs/`: screenshots da UI rodando contra o cluster de verdade (`live-results.json` tem o resultado de cada célula read-only).
- `test/live_run.py`, `live_chat.py`, `live_runfrom.py`: scripts Playwright que clicam na UI (rodar células, conversar com um agente, "rodar daqui"). Rodam no Mac, contra `http://127.0.0.1:4747`.
- `./start.sh --dry` + `python3 test/live_run.py` é o jeito de ensaiar sem cluster.
- `npm test` — validação estática do `runbook.yaml` (sem cluster; roda no CI).
