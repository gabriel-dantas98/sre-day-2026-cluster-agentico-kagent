---
label: 17 · Identidade do Bugadeiro
spine: agentes
run: secrets-check
---
### // IDENTIDADE
# Duas identidades, *dois escopos* <!-- analogia: Gabs define -->
::: flow lg
[1] ServiceAccount + Role | escreve só no namespace `demo`
[0] @bug-developer Bugadeiro | 
[2] GitHub App bugadeiro-sre-day | só este repo: lê código, abre PR · token de 1 h · merge é humano
:::
::: callout important step=3
a chave privada do App vem do SSM via External Secrets e nunca aparece.
:::
???
No cluster ele age direto, limitado por RBAC; no repo ele só propõe, e o merge exige um humano (branch protection no main).
[lê] permissões do App (`gh api /repos/.../installation`, só nome e permissões) — depende do GitHub App ser criado.
