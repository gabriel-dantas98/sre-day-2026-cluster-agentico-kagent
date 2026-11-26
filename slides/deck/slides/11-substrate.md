---
layout: split
label: 11 · Onde o agente roda
---
### // RUNTIME
# Onde o agente roda: *Agent Substrate* <!-- analogia: Gabs define -->
- controller :: operador: CRD → revisão
- worker :: pod quente no NodePool gVisor
- actor :: um por conversa, sandbox gVisor
- suspend :: para quando ocioso, volta em ~150 ms
+++
::: flow dir=col
[1] kagent-controller | reconcilia Agent → revisão
[2] worker pod | NodePool gVisor (m5a.large)
[3] actor por conversa | filesystem e rede próprios
[4] suspend / resume | snapshot em S3 · ~150 ms
:::
???
Cada conversa é um sandbox com filesystem e rede próprios; a chave do modelo não entra no sandbox, é injetada no gateway de saída.
