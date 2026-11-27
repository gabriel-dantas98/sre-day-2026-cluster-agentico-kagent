---
layout: agent
label: 18 · Bugadeiro entra no cluster
run: apply-bug-agent, agents-ready
---
!agent bug-developer
+++
### // SYNC
# Bugadeiro *entra no cluster*
> OutOfSync → Synced → Ready
???
Commit já está no repo; o apply é o sync do Argo (`argocd app sync agent-bug-developer`). Depois: `kubectl get agent -n kagent bug-developer` → READY True.
Sprite "acende" quando Ready. Comandos ficam no runbook, não no telão.
