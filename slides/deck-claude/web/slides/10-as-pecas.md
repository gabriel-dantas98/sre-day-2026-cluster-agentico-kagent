---
layout: title
label: 10 · As peças
spine: kagent
anim: rise
---
### // CONCEITOS
# Os recursos do *kagent 1.0* <!-- analogia: Gabs define -->
::: flow dir=col
[1] AgentTemplate | prompt, modelo, tools, skills
[2] Agent + Harness | template + runtime → revisão
[3] RemoteMCPServer | tools via MCP
[4] A2A + HITL | agente chama agente; `requireApproval` pausa
:::
???
AgentTemplate não roda sozinho; o Agent junta template + harness e gera uma revisão.
No palco uso estes quatro. O resto (ModelConfig, Skills versionadas, WorkerPool) fica no repo e no storyboard.
