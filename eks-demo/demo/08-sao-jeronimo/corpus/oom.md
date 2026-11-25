# Runbook: OOMKilled

Sintoma: container Last State OOMKilled, reason OOMKilled, restartCount alto.
Métrica: `container_memory_working_set_bytes` perto do limite, ou `kube_pod_container_status_last_terminated_reason{reason="OOMKilled"}`.

Checagem:
1. `kubectl describe pod` — Last State Reason OOMKilled.
2. Compare requests/limits de memória.

Correção nesta demo:
- demo-oom tem limit `16Mi` e um processo que aloca memória. Patche o limit para `128Mi` (`k8s_patch_resource`) e, se preciso, faça rollout. Pedir aprovação.
