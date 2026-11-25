# Runbook: Secret ausente

Sintoma: pods de demo-missing-secret em CreateContainerConfigError ou
`secret "demo-app-secret" not found`.

Checagem:
1. `kubectl describe pod` no namespace demo-sre.
2. `kubectl get secret demo-app-secret -n demo-sre` — deve faltar.

Correção nesta demo:
- Crie o Secret `demo-app-secret` com a chave `KEY=ok` (`k8s_create_resource` / apply).
- Reinicie o deploy `demo-missing-secret`. Pedir aprovação.
- Sucesso: secret existe e os pods ficam Ready.
