# Runbook: ConfigMap inválido

Sintoma: app não sobe, logs com "invalid LOG_LEVEL" ou CrashLoop após montar o ConfigMap demo-badconfig.

Checagem:
1. `kubectl get configmap demo-badconfig -n demo-sre -o yaml`.
2. Valor esperado: `LOG_LEVEL=info` (debug, warn ou error também valem). `not-a-level` quebra o app.

Correção nesta demo:
- Patche o ConfigMap para `LOG_LEVEL=info`.
- `k8s_rollout` restart em `demo-badconfig`.
- Espere os pods ficarem Ready. Pedir aprovação nas escritas.
