# demo/

Prints da demo do `primeiro-agente` e da UI custom de Argo Events. Fonte: `slides/assets/demo/`. O código da UI e dos manifests está em `demo/argo-ui/` e `demo/first-agent/` no repo (não copiado para cá).

| arquivo | o que mostra | slide sugerido |
| --- | --- | --- |
| `argo-ui-pensando.png` | argo-ui logo após o clique (evento disparado, agente pensando) | ~29b |
| `argo-ui-respondido.png` | resposta do `primeiro-agente` (~11 s, tools `k8s_describe_resource` / `k8s_get_resources`) | ~29b |
| `kagent-dashboard-sessoes.png` | dashboard do kagent com as sessões da demo (6 agentes Ready) | ~13 / 19 |
| `kagent-conversa-primeiro-agente.png` | conversa completa: leitura (`k8s_get_resources` / `k8s_describe_resource`) + `k8s_scale` para 3 réplicas | ~19 |
