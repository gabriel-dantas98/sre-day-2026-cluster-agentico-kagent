---
layout: split
label: 28 · Postmortem
spine: schedule
split: wide-r
---
### // FECHANDO O CICLO
# *Postmortem* <!-- analogia: Gabs define -->
::: flow dir=col
[1] @sao-jeronimo Jerônimo escreve | a partir das sessões e evidências
[2] @bug-developer Bugadeiro abre o PR | único com o GitHub App
[3] merge humano | clicado no GitHub
[4] mkdocs serve | 127.0.0.1:8000, sem Pages
:::
+++
```markdown step=1 nostep
postmortems/2026-12-02-promql-invalida.md
postmortems/evidencias/operator.log
postmortems/evidencias/events.txt
```
- linha do tempo :: Schedule 16h35 → PR → merge
- causa :: PromQL inválido + webhook desligado
- evidências :: log do operator · Event · /api/v1/rules
- ação :: reativar o webhook fora da demo
???
Jerônimo escreve a partir das sessões e evidências; Bugadeiro (o único com o App) abre o PR; eu clico merge no GitHub; vira página no mkdocs local.
Pendente: a tool sao-jeronimo-runbooks está Accepted=False porque a imagem sao-jeronimo-rag:demo não foi construída.
