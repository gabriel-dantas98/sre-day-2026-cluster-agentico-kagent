---
layout: title
label: 24 · Preparando o problema
spine: schedule
run: argo-nginx
---
### // PREPARANDO O PROBLEMA
# PromQL inválido, *Argo verde*
::: compare
! sum(rate(http_requests_total[5m]) by (job) >
+ sum(rate(http_requests_total[5m])) by (job) > 0
:::
<p class="seal hero reveal" data-step="3">Argo · Synced · Healthy</p>
???
O erro: parêntese no lugar errado na expr. O Argo aplica o PrometheusRule e fica verde; a regra nunca carrega.
Na vida real o admission webhook do kube-prometheus-stack barra PromQL inválido no apply. Desliguei de propósito (`prometheusOperator.admissionWebhooks.enabled: false`, e também `tls.enabled: false` em eks-demo/values/kube-prometheus-stack.yaml linhas 59–64, senão o chart não renderiza) para o erro passar no Argo.
Validado no EKS em 26/11: o apply aceita (o CRD não valida PromQL). YAML completo da regra e do values no repo.
