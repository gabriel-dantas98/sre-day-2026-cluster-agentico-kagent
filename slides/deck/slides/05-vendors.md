---
label: 05 · Quem mais faz isso
highlight: kagent
anim: rise
---
### // QUEM MAIS FAZ ISSO
# Runtimes de agente, *nov/2026*
| | onde roda | CRD / GitOps | MCP | A2A | self-host | licença |
|---|---|---|---|---|---|---|
| LangSmith Agent Server | LangChain cloud / k8s | não | sim | sim | só Enterprise | comercial |
| Gemini Enterprise + ADK | Google Cloud | não | sim | sim | não | comercial |
| Bedrock AgentCore | AWS | não | sim | sim | não | comercial |
| Microsoft Foundry Agent Service | Azure | não | sim | 1.0 | não | comercial |
| Claude Managed Agents | Anthropic | não | sim | não | não | comercial |
| Kubiya | runners em k8s | parcial | sim | não | runners | comercial |
| kagent | o seu cluster | sim, CRDs | sim | 1.0 | sim | Apache 2.0 |
<p class="src">fontes: docs de cada vendor, consultadas em 25/11/2026 · lista completa em storyboard.md</p>
???
Só o kagent mora no meu cluster como CRD e é Apache 2.0; LangSmith self-host existe mas é Enterprise.
Conferir a tabela com kagent-tabela-vendors.md antes da talk.
