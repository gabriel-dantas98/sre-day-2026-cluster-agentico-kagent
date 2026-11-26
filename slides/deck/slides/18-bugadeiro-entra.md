---
layout: split
label: 18 · Bugadeiro entra no cluster
split: wide-l
run: apply-bug-agent, agents-ready
---
### // SYNC
# Bugadeiro *entra no cluster*
```term title=1_git_log
$ git log --oneline -1 -- eks-demo/demo/03-bug-developer/
4d9212c dev-loop validado no EKS real
```
```term title=2_argo_sync
$ argocd app sync agent-bug-developer
OutOfSync → Syncing → Synced · Healthy
```
```term title=3_ready
$ kubectl get agent -n kagent bug-developer
+ bug-developer   READY True   REVISION fdb7880a…
```
+++
!agent bug-developer
???
Commit já está no repo; o apply é o sync. Sprite "acende" quando Ready.
