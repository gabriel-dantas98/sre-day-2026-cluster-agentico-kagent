---
layout: code
label: 16 · Anatomia do Bugadeiro
agent: bug-developer
hl: 14, 16, 30, 34
---
### // ANATOMIA · bug-developer
# Cada peça é um *YAML no repo*
::: code file=eks-demo/demo/03-bug-developer/template.yaml lines=14,15-16,24,30,34
:::
+++
<ul class="list hero">
<li class="reveal" data-step="1"><span class="k">modelo</span> Anthropic</li>
<li class="reveal" data-step="2"><span class="k">lê</span> get, describe, logs, events</li>
<li class="reveal" data-step="3"><span class="k">no repo</span> só por PR</li>
</ul>
???
Arquivo real: eks-demo/demo/03-bug-developer/template.yaml. Mostro description, modelConfig e duas tools; o resto (systemPrompt, lista completa) está no repo.
GitHub MCP, skill nginx-pagina e RBAC de escrita ainda não estão no repo — a criar antes da talk. O template atual é só leitura.
Dois MCP servers, dois escopos: cluster (ServiceAccount) e repo (GitHub App).
