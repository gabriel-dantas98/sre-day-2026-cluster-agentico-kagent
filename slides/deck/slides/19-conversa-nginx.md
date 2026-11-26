---
layout: split
label: 19 · Conversa 1: sobe um nginx
run: a2a-send
---
### // CONVERSA 1 · A2A
# "sobe um nginx pra mim"
::: chat
eu: Bugadeiro, sobe um nginx no namespace demo com uma página num ConfigMap dizendo "Olá, SRE Day Campinas".
bug-developer: Criei `deploy/nginx`, `cm/nginx-pagina` e `svc/nginx` no namespace demo. A página responde na porta 80.
:::
+++
```term title=A2A_kagent_1.0 step=1 anim=none
$ curl -X POST localhost:8083/agents/kagent/bug-developer \
    -H 'A2A-Version: 1.0' \
    -d '{"method":"SendMessage", …}'
+ result.task.artifacts[].parts[].text
! sem o header: -32009 VERSION_NOT_SUPPORTED
```
```term title=depois step=3
$ kubectl get deploy,cm,svc -n demo
$ curl -s localhost:8080 | grep h1
<h1>Olá, SRE Day Campinas</h1>
```
???
Tudo por conversa. Aqui ele aplica direto pelo API server (é só a vitrine); o conserto mais tarde vai por PR.
A2A do 1.0: POST /agents/{ns}/{name} na porta 8083 do kagent-controller, header A2A-Version: 1.0 obrigatório; role é ROLE_USER. Testado no EKS em 25/11 (plantonista respondeu "Oi!").
