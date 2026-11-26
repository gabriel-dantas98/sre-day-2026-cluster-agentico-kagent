---
layout: split
label: 09 · GitOps
run: argo-apps
---
### // GITOPS
# O repo é a *fonte da verdade*
> mudança fora do git é drift; o Argo mostra e reverte. <!-- analogia: Gabs define -->
```term title=argocd_app_list step=5
$ argocd app list -o wide
NAME            WAVE  SYNC     HEALTH
platform        0     Synced   Healthy
kagent          1     Synced   Healthy
agent-*         2     manual   Healthy
```
+++
::: tree
root | app-of-apps
  plataforma | ESO · DNS · observabilidade
    kagent | substrate + controller
      agentes | sync manual: o "apply" do palco
:::
???
Nada de kubectl apply nos YAMLs; o Argo lê o repo pela deploy key (read-only). Agentes ficam em sync manual: o sync é o "apply" do palco.
