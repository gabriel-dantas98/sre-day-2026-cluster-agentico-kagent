# Demo completa (vídeo) · Cluster Agêntico com kagent

**Vídeo da talk (atual):** [`video/full-demo.mp4`](video/full-demo.mp4) (1920×1080, **3 min 01 s**, sem áudio). Q3 e a landing com logo oficial foram regravados em 01/12/2026 (America/Sao_Paulo); o restante é do corte de 30/11. Roteiro curto: [`talk-demo/README.md`](talk-demo/README.md) e `./demo/talk-demo.sh`.

O texto abaixo documenta o roteiro *anterior* (28/11, com curl, scale e Argo Events / vigia-ui). Foi substituído no vídeo; os scripts `full-demo.sh` e `record/record.sh` permanecem no repo caso precisem ser revisitados.

| passo | o que aparece |
| --- | --- |
| 1 | `helm list` (kagent, kagent-crds, substrate*, argo-events) e `kubectl get nodes` |
| 2 | pods de `kagent`, `ate-system` (Agent Substrate) e `argo-events` |
| 3 | CRDs `api.kagent.dev`, `ate.dev`, `argoproj.io` + `kubectl api-resources --api-group=api.kagent.dev` |
| 4 | `first-agent/`: ModelConfig → RemoteMCPServer → AgentTemplate → Agent, `kubectl apply`, `wait Ready` (~7s) |
| 5 | `kagent agent session create` + `invoke` de leitura e de execução (`k8s_scale` web 1→3), prova com `kubectl get pods`; depois a mesma conversa na kagent UI com as tool calls |
| 6 | `argo-ui/deploy.sh` (namespace `demo-ui`) e a UI: botão cria ConfigMap → EventSource `configmap-alerta` → Sensor `vigia-ui` → argo-ui → A2A `SendMessage` → resposta do `primeiro-agente` |

## Reproduzir

```bash
# no Mac, com kubectl no contexto do cluster e brew install vhs
./demo/full-demo.sh reset                 # apaga só o que a demo cria (primeiro-agente, demo-agente)
./demo/record/record.sh                   # grava step1..6.mp4 em demo/record/out (VHS)
kubectl -n demo-ui port-forward svc/argo-ui 8090:8080 &
kubectl -n kagent port-forward svc/kagent-controller 8083:8083 &
(cd demo/record/browser && npm i && node record.mjs argo && node record.mjs kagent)   # usa o Chrome instalado
# no box/Linux: cards + stitch
python3 demo/record/cards.py && python3 demo/record/stitch.py <pasta-com-os-clipes> demo/video/full-demo.mp4
```

Ao vivo, sem gravar: `INTERACTIVE=1 ./demo/full-demo.sh` (ENTER entre os passos).

Notas:
- O alvo da execução é `demo-agente/web`, não o `demo-nginx`: o `demo-nginx` é do ArgoCD com selfHeal e desfaz o scale em segundos.
- O `primeiro-agente` não tem HITL (o `k8s_scale` roda direto) para a demo caber no vídeo. O `plantonista` segue com `requireApproval`.
- O Sensor `vigia-a2a` (o da talk) também dispara no mesmo ConfigMap e abre uma sessão no `plantonista`.

## Tracing (Langfuse)

O Langfuse é inicializado por código (`eks-demo/langfuse-init.tf`, headless init): org/projeto/chaves/usuário no SSM `/sre-day/langfuse/*` (SecureString) + Secret `langfuse/langfuse-init` (helm `additionalEnvFrom`) + Secret `observability/langfuse-otel` (header Basic do otel-collector). Prints em `slides/assets/langfuse/` (`record/browser/langfuse-shots.mjs`; credenciais lidas do SSM no momento, nunca na tela).

Os dashboards nativos (Home, Sessions, Users e o dashboard **Custos por agente e sessão**) estão em `slides/assets/langfuse/06-` a `10-`. O collector aplica `transform/langfuse` (`eks-demo/values/otel-collector.yaml.tftpl`): `gen_ai.conversation.id` → session, `user.id` → user, `gen_ai.main_agent.name` → `langfuse.trace.name` e tag do agente. O dashboard é criado por `eks-demo/scripts/langfuse-dashboards.sh` (API `/api/public/unstable`, chaves do Secret, nada impresso).
