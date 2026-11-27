---
agent: plantonista
layout: split
label: 26 · Corrige no repo
spine: schedule
split: wide-l
run: chat
---
### // A2A · VIGIA → BUGADEIRO
# Corrige no repo, *não no chart*
::: chat
eu: Vigia, pede pro Bugadeiro corrigir no repo.
plantonista: Bugadeiro, a regra sre-day-nginx não carrega: parêntese no lugar errado na expr. Abre PR?
bug-developer: PR aberto: fix(rules): corrige PromQL de sre-day-nginx · autor bugadeiro-sre-day[bot]
:::
+++
::: cards cols=1
[4] PR #… | `bugadeiro-sre-day[bot]` · 1 arquivo · +1 −1
[5] MERGE | clicado por mim no GitHub · o slide não mergeia
[6] ARGO SYNC | `main` → Synced
:::
???
O conserto passa pelo git com a identidade do App. Eu abro o PR no GitHub e clico merge ao vivo; nenhum slide roda `gh pr merge`. Nada de editar recurso na mão nem mexer no chart.
A2A entre agentes: POST /agents/kagent/bug-developer (header A2A-Version: 1.0). Depende do GitHub App + refresh do token (pendente).
