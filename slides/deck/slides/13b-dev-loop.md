---
layout: split
label: 13b · Ciclo de dev (validado no EKS)
split: wide-r
---
### // DEV LOOP · VALIDADO EM 25/11
# Mudou o prompt, *nova revisão*
::: flow dir=col
[1] edita o AgentTemplate | `kubectl apply` ou sync do Argo
[2] revisão nova em < 10 s | `desiredRevision` = `latestSuccessfulRevision`
[3] só sessão nova pega | `session.preparedRevision`
[4] ref quebrada | `Ready=False` · fica a última revisão boa
:::
+++
```term title=kagent_cli step=2
$ kubectl get agent bug-developer -o jsonpath='{.status.desiredRevision} {.status.latestSuccessfulRevision}'
fdb7880a… fdb7880a…
```
```term title=sessões step=3
$ kagent agent session create --agent bug-developer -o json | jq .session.preparedRevision
"fdb7880a…"      # sessão A (aberta antes) segue em ef09018a…
```
```term title=modelConfig_inexistente step=4
! Ready=False · ResolvedRefs=False: resolve ModelConfig … not found
+ latestSuccessfulRevision preservado: fdb7880a…
```
???
Tudo executado no sre-day-kagent com kagent CLI 1.0.1 (docs/dev-loop-local.md §5.1).
A Agent.generation não muda quando só o template muda: o Agent absorve. Sessão já aberta continua com o prompt antigo.
