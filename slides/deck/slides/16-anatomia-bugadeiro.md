---
layout: code
label: 16 · Anatomia do Bugadeiro
hl: 14, 15-16, 17-19, 20-23, 24-28, 29-34
---
### // ANATOMIA · bug-developer
# Cada peça é um *YAML no repo*
::: code file=eks-demo/demo/03-bug-developer/template.yaml lines=13-34
:::
+++
- papel :: description
- modelo :: ModelConfig `anthropic`
- prompt :: systemPrompt
- regras :: escopo e limites
- MCP :: `kagent-tool-server`
- tools :: k8s get/describe/logs/events
```term title=a_criar step=7 anim=none
github/github-mcp-server · token do GitHub App
skill nginx-pagina · RBAC só no namespace demo
```
???
Cada peça é um YAML no repo; mostro o arquivo com a linha acesa. Dois MCP servers, dois escopos: cluster (ServiceAccount) e repo (GitHub App).
O arquivo mostrado é o real (eks-demo/demo/03-bug-developer/template.yaml). GitHub MCP, skill nginx-pagina e RBAC de escrita ainda não estão no repo: card "a criar".
