---
agent: bug-developer
split: wide-l
layout: split
label: 19 · Conversa 1: sobe um nginx
spine: agentes
run: a2a-send
---
### // CONVERSA 1 · A2A
# "sobe um nginx pra mim"
::: chat
eu: Bugadeiro, sobe um nginx no namespace demo com uma página num ConfigMap dizendo "Olá, SRE Day Campinas".
bug-developer: Criei `deploy/nginx`, `cm/nginx-pagina` e `svc/nginx` no namespace demo. A página responde na porta 80.
:::
+++
```term title=A2A_1.0_e_depois step=1 anim=none
$ curl -X POST :8083/agents/kagent/bug-developer \
    -H 'A2A-Version: 1.0' -d '{"method":"SendMessage",…}'
+ <h1>Olá, SRE Day Campinas</h1>
! sem o header: -32009 VERSION_NOT_SUPPORTED
```
???
Tudo por conversa. Aqui ele aplica direto pelo API server (é só a vitrine); o conserto mais tarde vai por PR.
A2A do 1.0: POST /agents/{ns}/{name} na porta 8083 do kagent-controller, header A2A-Version: 1.0 obrigatório; role é ROLE_USER. Testado no EKS em 25/11 (plantonista respondeu "Oi!"). Depois no palco: `kubectl get deploy,cm,svc -n demo` e `curl -s localhost:8080 | grep h1`.
