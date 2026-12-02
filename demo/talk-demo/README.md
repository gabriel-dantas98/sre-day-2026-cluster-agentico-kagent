# talk-demo — roteiro curto da palestra

Substitui `demo/full-demo.sh` no vídeo da talk (SRE Day 02/12/2026). Pedido do Gabs: menos passos, applies na ordem dos slides, chat na UI (sem curl), o próprio agente publica a página, traces no Langfuse. Sem Argo Events / vigia-ui nesta versão.

Vídeo resultante: `demo/video/full-demo.mp4`, 1920×1080, sem áudio, **2 min 43 s**, gravado em 30/11/2026 (America/Sao_Paulo). Corte cru (sem zooms).

## Ordem no palco (e no vídeo)

1. **O que o `helm install` sobe.** O cluster já tem o chart (`kagent install --namespace kagent --profile minimal`, com fallback `helm upgrade --install`). O script *não* reinstala: mostra `helm list`, os pods do namespace `kagent` (controller, UI, tools/MCP, Postgres) e os CRDs `*.kagent.dev` / `*.ate.dev`.
2. **`kubectl apply` na ordem dos slides**, com um cut por arquivo:
   1. `01-modelconfig.yaml` — qual LLM (a chave é um Secret, só o nome aparece)
   2. `02-agenttemplate.yaml` — prompt + modelo + tools
   3. `03-remotemcpserver.yaml` — MCP (`primeiro-tools` → kagent-tools)
   4. `04-resto.yaml` — namespace `demo-palestra` + IngressClass `alb-public` (ALB **separado** do da plataforma, público `0.0.0.0/0`; kagent/grafana/langfuse continuam no allowlist). O `certificateARNs` do arquivo é um exemplo (`123456789012`); troque pelo `terraform output -raw acm_certificate_arn` antes do apply.
   5. `05-agent.yaml` — o Agent, por último
3. **UI do kagent + kubectl.** Sem curl. Mostrar o que foi criado (Agents, Models, MCP Servers) e abrir um chat novo com `primeiro-agente`.
4. **Três perguntas no chat:**
   1. acesso ao cluster (nodes Ready + o que tem em `demo-palestra`)
   2. conexão MCP (lista das tools do `primeiro-tools`, sem consultar o cluster)
   3. “sobe um nginx com a página da palestra do Gabriel no SRE Day e publica em https://palestra.sre-day.gdantas.com.br usando o IngressClass `alb-public`”
5. **A página ao vivo** no navegador, depois os **traces das mesmas mensagens no Langfuse**.

## Comandos

```bash
./demo/talk-demo.sh          # passos 1–3 no terminal (estilo demo-magic)
./demo/talk-demo.sh 1        # só o helm/pods/CRDs
./demo/talk-demo.sh reset    # apaga só o que esta demo cria (agente, demo-palestra, alb-public)
```

Gravação (Mac, `vhs` + Playwright):

```bash
./demo/talk-demo.sh reset
./demo/record/talk-record.sh                 # talk-step{1,2,3}.mp4
# UI, na ordem, depois do passo 2 ter deixado o agente Ready:
(cd demo/record/browser && node talk-ui.mjs kagent)
# espera o ALB/DNS (~1–2 min), depois:
(cd demo/record/browser && node talk-ui.mjs palestra)
LANGFUSE_EMAIL=$(aws ssm get-parameter --name /sre-day/langfuse/user-email --with-decryption --query Parameter.Value --output text) \
LANGFUSE_PASSWORD=$(aws ssm get-parameter --name /sre-day/langfuse/user-password --with-decryption --query Parameter.Value --output text) \
  node demo/record/browser/talk-ui.mjs langfuse
unset LANGFUSE_PASSWORD LANGFUSE_EMAIL
python3 demo/record/talk-cards.py
python3 demo/record/talk-stitch.py demo/record/out demo/video/full-demo.mp4
```

A senha do Langfuse sai do SSM e não vai para a tela nem para o git.

## Limpeza

`./demo/talk-demo.sh reset` remove o `primeiro-agente`, o ModelConfig, o template, o RemoteMCPServer, o namespace `demo-palestra` (nginx + ingress) e o IngressClass `alb-public`. Não mexe nos agentes da talk (bug-developer, plantonista, etc.) nem no ALB da plataforma.


## Skill de design da página

O agente não inventa mais um HTML mínimo. A skill `palestra-page` (`demo/talk-demo/skills/palestra-page/`, identidade em `demo/brand/`) traz o template com o logo oficial do SREday, a cor `#713660` e a tipografia Montserrat/Roboto.

No cluster ela é instalada como ConfigMap `palestra-page-skill` no namespace `demo-palestra` (`06-palestra-page-skill.yaml`, aplicado depois do `04-resto.yaml`). O kagent 1.0.1 só aceita `spec.skills` com fonte OCI pinada em digest; git e S3 fazem o Golden Actor crashar. O AgentTemplate aponta o agente para esse ConfigMap e manda **montar** o `template.html` já existente no nginx (`items` key `template.html` path `index.html`, `mountPath` `/usr/share/nginx/html`, sem `subPath` e sem criar outro ConfigMap). Ler ou reaplicar o HTML inteiro faz o modelo (gpt-4.1-mini) travar.

Regravação do Q3 + página: `node talk-ui.mjs kagent-q3`, depois `palestra`, `python3 demo/record/talk-page-compose.py`, `python3 demo/record/talk-cards.py && python3 demo/record/talk-stitch.py`.
