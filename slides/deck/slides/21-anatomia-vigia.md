---
layout: code
label: 21 · Anatomia do Vigia
hl: 26-30, 31-37, 38-47, 48
---
### // ANATOMIA · plantonista
# O que ele *lê* (e o que pede pra escrever)
::: code file=eks-demo/demo/04-plantonista/template.yaml lines=26-48
:::
+++
- MCP :: `kagent-tool-server` · modelo `openai`
- lê :: k8s · logs · eventos · wait
- escreve :: rollout · patch · scale · apply
- HITL :: `requireApproval: true`
```term title=a_criar step=5 anim=none
PromQL + Grafana MCP · skill alerta-quebrado
Schedule */5 · log do operator
```
???
A diferença dele é o que ele lê: inclusive log do operator.
Arquivo real: eks-demo/demo/04-plantonista/template.yaml. Grafana MCP está Accepted=False (Forbidden) no cluster; skill alerta-quebrado ainda não existe no repo.
