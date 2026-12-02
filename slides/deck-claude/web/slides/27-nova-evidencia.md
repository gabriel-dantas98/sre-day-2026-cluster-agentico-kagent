---
agent: plantonista
layout: split
label: 27 · Nova evidência
spine: schedule
run: promql, alert-fire
---
### // DEPOIS DO MERGE
# Nova *evidência*
```term title=regras step=1
$ curl -s localhost:9090/api/v1/rules | jq '.data.groups[].name' | grep sre-day
+ "sre-day-nginx"
```
```term title=alertmanager step=2
$ amtool alert query alertname=NginxDown
+ NginxDown   active   demo
```
+++
::: chat
[3] eu: Vigia, confirma?
[3] plantonista: Regra carregada, nenhum Event InvalidConfiguration novo, alerta ativo no Alertmanager.
:::
???
[lê] /api/v1/rules · [lê] alertas ativos no Alertmanager · [chat] "Vigia, confirma?".
