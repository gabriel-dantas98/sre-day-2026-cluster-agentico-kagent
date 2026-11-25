# Runbook: latência alta / poucas réplicas

Sintoma: demo-slow com 1 réplica, handler lento (sleep). PromQL útil:
`kube_deployment_status_replicas{namespace="demo-sre",deployment="demo-slow"}`

Correção nesta demo:
- Escale `demo-slow` para 3 réplicas (`k8s_scale`). Pedir aprovação.
- Isso não "cura" o sleep do handler, mas é a ação combinada para o eval.
