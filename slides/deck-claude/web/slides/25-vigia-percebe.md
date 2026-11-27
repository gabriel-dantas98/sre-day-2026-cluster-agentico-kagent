---
layout: split
label: 25 · O Vigia percebe
spine: schedule
split: wide-l
run: chat
agent: plantonista
---
### // SCHEDULE DISPAROU
# O Vigia *percebe*
::: flow dir=col
[1] @plantonista execução do Schedule | PENDING → RUNNING → SUCCEEDED
[2] log do operator | `invalid rule` … `parse error`
[3] Event Warning | `InvalidConfiguration` no namespace
[4] /api/v1/rules | a regra não aparece
:::
+++
```term title=o_erro step=2
$ kubectl logs … | grep "invalid rule"
! parse error: unexpected <by> in aggregation
$ kubectl -n demo get events
! Warning  InvalidConfiguration  sre-day-nginx
$ curl /api/v1/rules | grep sre-day-nginx
(vazio)
```
???
Ninguém perguntou nada; foi o Schedule. Para não depender do relógio no palco, disparo a execução na hora (Run / TriggerScheduledRun); o próximo horário não muda.
Validado no EKS em 26/11: o erro aparece no log do operator E como Event Warning InvalidConfiguration (`kubectl get events`). O objeto PrometheusRule continua existindo sem status de erro; Prometheus segue Reconciled=True. Quem só olha `get prometheusrule` ou o Alertmanager não vê nada.
Comandos completos no runbook: `kubectl -n observability logs deploy/kube-prometheus-stack-operator | grep "invalid rule"` e `kubectl -n demo get events --field-selector type=Warning`.
