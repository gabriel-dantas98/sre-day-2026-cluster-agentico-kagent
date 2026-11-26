---
layout: split
label: 29b · Com Argo Events (validado)
---
<p class="eyebrow">// E SE FOSSE POR EVENTO? · VALIDADO NO EKS EM 26/11</p>
<h1 class="title with-mark"><img class="argo-mark" src="assets/argo-events/argo-icon-color.svg" alt="Argo"><span>Evento → <span class="amber" style="white-space:nowrap">Argo Events</span> → agente</span></h1>
::: flow dir=col
[1] EventSource `resource` | ConfigMap com label `alerta=sre-day`
[2] @argo Sensor | trigger HTTP, sem adaptador
[3] A2A 1.0 | `POST :8083/agents/kagent/plantonista`
[4] @plantonista Vigia | sessão nova, investiga sozinho
:::
+++
```yaml step=2
# Sensor (trecho) — payload[].dest monta o JSON-RPC
url: http://kagent-controller.kagent:8083/agents/kagent/plantonista
headers: { A2A-Version: "1.0" }
payload:
  - { src: { value: SendMessage },       dest: method }
  - { src: { dataKey: body.metadata.uid }, dest: params.message.messageId }
  - { src: { value: ROLE_USER },         dest: params.message.role }
  - { src: { dataTemplate: "O ConfigMap … mudou" },
      dest: params.message.parts.0.text }
```
<img class="pic reveal" data-step="4" src="assets/argo-events/02-evento-e-sensor-disparando.png" alt="log do EventSource e do Sensor disparando">
???
Testado de verdade no sre-day-kagent: Argo Events 2.4.28 (v1.9.11), EventBus JetStream, EventSource resource (ConfigMap em demo-events), Sensor com trigger HTTP direto no kagent-controller. Funcionou sem adaptador: o dest `params.message.parts.0.text` vira array de objetos; o método do A2A 1.0 é `SendMessage` (o `message/send` do 0.3 responde -32601 method not found); `messageId` é obrigatório (usei o uid do ConfigMap); `role` é `ROLE_USER`. O agente recebeu a mensagem, abriu sessão nova e respondeu (prints em assets/argo-events/). Manifests em eks-demo/argo-events/. Diferença para o Schedule: aqui o gatilho é evento, não polling a cada 5 min. Sem auth no 8083 (auth.mode insecure): só dentro do cluster, nunca no ALB.
