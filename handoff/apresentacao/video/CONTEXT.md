# video/

`full-demo.mp4` — demo da talk, 1920×1080, tema escuro, **sem áudio**, **2 min 43 s** (~5,4 MB). Gravado em 30/11/2026 (America/Sao_Paulo) no EKS `sre-day-kagent`. Nada é simulado: os comandos rodaram de verdade; os trechos de navegador são Playwright na UI real.

Substitui o vídeo de 28/11 (~5 min 02 s). Pedido do Gabs: menos passos, applies na ordem dos slides, chat na UI (sem curl), o próprio agente publica a página, traces no Langfuse. Sem Argo Events / vigia-ui / nginx manual neste corte. Zooms ficaram de fora (corte cru, ok se o tempo apertasse).

Estrutura:

1. card de abertura
2. o que o `helm install` sobe (controllers, pods, CRDs) — VHS
3. `kubectl apply` na ordem dos slides, com um cut por YAML (ModelConfig → AgentTemplate → MCP + IngressClass → Agent) — VHS
4. `kubectl get` do que foi criado + UI do kagent (dashboard, agents, models, MCP) e 3 perguntas no chat
5. a página pública ao vivo (https://palestra.sre-day.gdantas.com.br)
6. traces das mesmas mensagens no Langfuse
7. encerramento

Fonte canônica: `demo/video/full-demo.mp4`. Para regravar: `demo/talk-demo/README.md`.
