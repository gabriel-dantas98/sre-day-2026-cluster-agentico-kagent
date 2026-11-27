---
layout: split
label: 09 · GitOps
spine: gitops
split: wide-l
run: argo-apps
---
### // GITOPS
# O repo é a *fonte da verdade*
> mudança fora do git é drift; o Argo mostra e reverte. <!-- analogia: Gabs define -->
::: tree
root | app-of-apps
  plataforma | ESO · DNS · observabilidade
    kagent | substrate + controller
      agentes | sync manual: o "apply" do palco
:::
+++
```term title=argocd_app_list step=5
platform     Synced  Healthy
kagent       Synced  Healthy
agent-*      manual  Healthy
```
???
Nada de kubectl apply nos YAMLs; o Argo lê o repo pela deploy key (read-only). Agentes ficam em sync manual: o sync é o "apply" do palco.
