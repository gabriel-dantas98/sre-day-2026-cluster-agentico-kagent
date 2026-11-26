---
layout: split
label: 10 · As peças
split: wide-r
anim: rise
---
### // CONCEITOS
# Os recursos do *kagent 1.0* <!-- analogia: Gabs define -->
::: flow dir=col
[1] AgentTemplate | prompt, modelo, tools, skills
[2] Agent | template + harness → revisão
[3] Harness | runtime e WorkerPool
:::
+++
<div class="compact">
- [1] AgentTemplate :: prompt, modelo, tools, skills
- [2] Agent :: template + harness → revisão
- [3] Harness :: runtime e WorkerPool
- [4] ModelConfig :: provedor + Secret
- [5] RemoteMCPServer :: tools via MCP
- [6] Skills :: instruções + arquivos versionados
- [7] A2A :: agente chama agente
- [8] HITL :: `requireApproval` pausa antes de agir
</div>
???
AgentTemplate não roda sozinho; o Agent junta template + harness e gera uma revisão.
