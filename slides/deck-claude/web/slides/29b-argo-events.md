---
layout: split
label: 29b · Com Argo Events (validado)
spine: eventos
split: wide-l
---
### // E SE FOSSE POR EVENTO? · VALIDADO NO EKS EM 26/11
# Evento → *Argo Events* → agente
::: flow dir=col
[1] EventSource `resource` | ConfigMap com label `alerta=sre-day`
[2] @argo Sensor | trigger HTTP, sem adaptador
[3] A2A 1.0 | `POST :8083/agents/kagent/plantonista`
[4] @plantonista Vigia | sessão nova, investiga sozinho
:::
+++
```term title=log_26/11 step=5
+ 12:46:29  event published
+ 12:46:29  triggering cm
+ 12:46:35  a2a-plantonista ok
```
???
Testado de verdade no sre-day-kagent: Argo Events 2.4.28 (v1.9.11), EventBus JetStream, EventSource resource (ConfigMap em demo-events), Sensor com trigger HTTP direto no kagent-controller. Funcionou sem adaptador: o dest `params.message.parts.0.text` vira array de objetos; o método do A2A 1.0 é `SendMessage` (o `message/send` do 0.3 responde -32601 method not found); `messageId` é obrigatório (usei o uid do ConfigMap); `role` é `ROLE_USER`. O agente recebeu a mensagem, abriu sessão nova e respondeu (prints em assets/argo-events/). Manifests e o payload do Sensor (url, headers, dest method/messageId/role/parts) em eks-demo/argo-events/. Diferença para o Schedule: aqui o gatilho é evento, não polling a cada 5 min. Sem auth no 8083 (auth.mode insecure): só dentro do cluster, nunca no ALB.
Log completo (EventSource "Succeeded to publish an event", Sensor "Triggering actions after receiving dependency cm", "Successfully processed trigger 'a2a-plantonista'") nos prints em assets/argo-events/.
