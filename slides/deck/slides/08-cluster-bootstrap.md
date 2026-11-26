---
layout: split
label: 08 · Cluster bootstrap
split: wide-l
run: nodes
---
### // EKS AUTO MODE
# Cluster *bootstrap* <!-- analogia: Gabs define -->
> Terraform cria a AWS; o resto é Application do Argo lendo este repo.
```term title=último_passo step=9
$ kubectl get nodepools,nodes
nodepool/general-purpose   Ready
nodepool/gvisor            Ready
+ 5 nodes Ready · 59 pods · 29 targets no Prometheus
```
+++
::: stack
EKS Auto Mode | 1.37 · us-east-1
ALB | ingress
ExternalDNS | sre-day.gdantas.com.br
External Secrets | + SSM Parameter Store
NodePool gVisor | m5a.large · sandbox
Prometheus + Grafana | Alertmanager · kube-prometheus-stack
Langfuse | traces dos agentes
Argo CD | app-of-apps
:::
???
Terraform cria a AWS (EKS, IAM/Pod Identity, S3, SSM); todo o resto é Application do Argo lendo este repo.
Uma peça acesa por passo; no último, [lê] `kubectl get nodepools,nodes` + pods por namespace (célula `nodes` do runbook-ui).
Validado em 25/11: 5 nodes (4 c6a.large + 1 m5a.large gVisor), 59 pods, 29 targets.
