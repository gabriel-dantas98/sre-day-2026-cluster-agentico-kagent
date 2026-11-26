---
layout: split
label: 25 · O Vigia percebe
split: wide-r
run: chat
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
```term title=kubectl_logs_prometheus-operator step=2
$ kubectl -n observability logs deploy/kube-prometheus-stack-operator | grep "invalid rule"
! level=info msg="invalid rule" prometheusrule=sre-day-nginx
! err="… could not parse expression: 1:35: parse error: unexpected <by> in aggregation"
! level=warn msg="skipping prometheusrule" error="invalid rule"
```
```term title=kubectl_get_events step=3
$ kubectl -n demo get events --field-selector type=Warning
TYPE     REASON                 OBJECT
! Warning  InvalidConfiguration   prometheusrule/sre-day-nginx
  PrometheusRule sre-day-nginx was rejected due to invalid configuration: invalid rule
```
```term title=prometheus step=4
$ curl -s localhost:9090/api/v1/rules | jq '.data.groups[].name' | grep sre-day-nginx
(vazio)
```
???
Ninguém perguntou nada; foi o Schedule. Para não depender do relógio no palco, disparo a execução na hora (Run / TriggerScheduledRun); o próximo horário não muda.
Validado no EKS em 26/11: o erro aparece no log do operator E como Event Warning InvalidConfiguration (`kubectl get events`). O objeto PrometheusRule continua existindo sem status de erro; Prometheus segue Reconciled=True. Quem só olha `get prometheusrule` ou o Alertmanager não vê nada.
