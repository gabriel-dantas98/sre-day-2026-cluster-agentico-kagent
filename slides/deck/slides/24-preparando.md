---
layout: split
label: 24 · Preparando o problema
run: argo-nginx
hl: 59, 62-64
---
### // PREPARANDO O PROBLEMA
# PromQL inválido, *Argo verde*
```yaml step=1
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata: { name: sre-day-nginx, namespace: demo }
spec:
  groups:
  - name: sre-day-nginx
    rules:
    - alert: NginxDown
      expr: sum(rate(http_requests_total[5m]) by (job) >   # ← inválido
```
```term title=argo step=3
$ argocd app sync demo-nginx
+ Synced · Healthy        # o verde mentiroso
```
+++
::: code file=eks-demo/values/kube-prometheus-stack.yaml lines=59-64
:::
<p class="seal reveal" data-step="2">config de demo · webhook de validação desligado · não façam isso em produção</p>
???
Na vida real o admission webhook do kube-prometheus-stack barra PromQL inválido no apply. Desliguei de propósito (`prometheusOperator.admissionWebhooks.enabled: false`, e também `tls.enabled: false`, senão o chart não renderiza) para o erro passar no Argo.
Validado no EKS em 26/11: o apply aceita (o CRD não valida PromQL).
