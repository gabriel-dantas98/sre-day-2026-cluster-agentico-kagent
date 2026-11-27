---
layout: split
label: 12 · Instalar = sync
spine: kagent
run: kagent-status
---
### // INSTALAÇÃO
# Instalar = *sync* <!-- analogia: Gabs define -->
> charts do registry OCI; values e ordem (sync-waves) deste repo.
```term title=depois_do_sync step=7
$ kubectl get pods -n kagent
kagent-controller   1/1 Running
kagent-ui           1/1 Running
kagent-tools        1/1 Running
kagent-postgresql   1/1 Running
```
+++
::: stack
substrate-crds | wave 0
podcert | wave 0 · CA
atelet | wave 1
substrate | wave 1
kagent-crds | wave 2
kagent | controller · ui · tools · postgres
:::
???
Os pré-requisitos imperativos (identidade, CA) rodam uma vez antes, por script.
No cluster real o `kagent install` falhou e o kagent foi instalado com `helm upgrade --install` (fallback, 25/11).
