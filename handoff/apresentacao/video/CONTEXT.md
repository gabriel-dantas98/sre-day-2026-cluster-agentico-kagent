# video/

`full-demo.mp4` — demo da talk, 1920×1080, tema escuro, **sem áudio**, **3 min 01 s** (~6,3 MB). Q3 e a página foram regravados em 01/12/2026 (America/Sao_Paulo); o restante (Helm, applies, Q1/Q2, Langfuse) continua do corte de 30/11 no EKS `sre-day-kagent`. Nada é simulado: os comandos rodaram de verdade; os trechos de navegador são Playwright na UI real.

Substitui o vídeo de 28/11 (~5 min 02 s). Pedido do Gabs: menos passos, applies na ordem dos slides, chat na UI (sem curl), o próprio agente publica a página, traces no Langfuse. Sem Argo Events / vigia-ui / nginx manual neste corte. Zooms ficaram de fora (corte cru, ok se o tempo apertasse).

Estrutura:

1. card de abertura
2. o que o `helm install` sobe (controllers, pods, CRDs) — VHS
3. `kubectl apply` na ordem dos slides, com um cut por YAML (ModelConfig → AgentTemplate → MCP + IngressClass → Agent) — VHS
4. `kubectl get` do que foi criado + UI do kagent (dashboard, agents, models, MCP) e 3 perguntas no chat
5. a página pública ao vivo (https://palestra.sre-day.gdantas.com.br), com logo oficial, zoom leve e barra de endereço
6. traces das mesmas mensagens no Langfuse
7. encerramento

Fonte canônica: `demo/video/full-demo.mp4`. Para regravar: `demo/talk-demo/README.md`.

A landing usa a skill `palestra-page` (ConfigMap `palestra-page-skill`): o agente monta `template.html` como `index.html` no nginx, sem copiar o HTML.
