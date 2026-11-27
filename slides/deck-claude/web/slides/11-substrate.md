---
layout: title
label: 11 · Onde o agente roda
spine: kagent
anim: rise
---
### // RUNTIME
# Onde o agente roda: *Agent Substrate* <!-- analogia: Gabs define -->
::: flow dir=col
[1] kagent-controller | reconcilia Agent → revisão
[2] worker pod | NodePool gVisor (m5a.large)
[3] actor por conversa | filesystem e rede próprios
[4] suspend / resume | snapshot em S3 · ~150 ms
:::
???
Cada conversa é um sandbox com filesystem e rede próprios; a chave do modelo não entra no sandbox, é injetada no gateway de saída. Essa frase vai no slide seguinte.
