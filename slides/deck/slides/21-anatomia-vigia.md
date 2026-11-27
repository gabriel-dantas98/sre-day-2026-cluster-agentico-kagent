---
layout: code
label: 21 · Anatomia do Vigia
agent: plantonista
hl: 14, 16, 43, 48
---
### // ANATOMIA · plantonista
# O que ele *lê* (e o que pede pra escrever)
::: code file=eks-demo/demo/04-plantonista/template.yaml lines=14,15-16,38,43,48
:::
+++
<ul class="list hero">
<li class="reveal" data-step="1"><span class="k">modelo</span> OpenAI</li>
<li class="reveal" data-step="2"><span class="k">lê</span> k8s, logs, eventos</li>
<li class="reveal" data-step="3"><span class="k">escreve</span> só com requireApproval</li>
</ul>
???
Mesmo layout da anatomia do Bugadeiro, pra comparar no palco.
Arquivo real: eks-demo/demo/04-plantonista/template.yaml. Mostro description, modelConfig, a binding de escrita e requireApproval: true.
Grafana MCP está Accepted=False (Forbidden) no cluster; skill alerta-quebrado ainda não existe no repo — a criar.
A diferença dele é o que ele lê: inclusive log do operator.
