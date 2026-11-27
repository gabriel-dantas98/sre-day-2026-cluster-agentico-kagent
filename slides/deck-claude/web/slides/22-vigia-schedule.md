---
layout: split
label: 22 · Vigia entra + Schedule
spine: schedule
run: apply-pl-agent, chat
---
### // SCHEDULE NATIVO 1.0
# Vigia entra no cluster *+ Schedule*
```term title=sync
$ argocd app sync agent-plantonista
+ plantonista   READY True
```
::: chat
eu: Vigia, como está o cluster agora?
plantonista: 5 nodes Ready, 59 pods; nenhum alerta ativo. Uma PrometheusRule foi alterada no último sync.
:::
+++
::: cards cols=1
CRON | `*/5 * * * *` · America/Sao_Paulo
PROMPT | verifique regras e alertas que mudaram no último sync
GRPC | `ScheduledRunService/CreateScheduledRun` · idempotente por `request_id`
:::
???
O Schedule é nativo da 1.0: cron + prompt fixo, cada execução vira uma sessão nova. Fica no banco do kagent, não é CRD, então não passa pelo Argo. O CLI não gere schedules.
