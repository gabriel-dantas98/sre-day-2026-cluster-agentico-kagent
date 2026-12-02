---
layout: split
label: 29 · Schedules, de perto
spine: schedule
---
### // COMO O AGENTE É ACIONADO
# Schedules, *de perto*
::: flow
[1] cron | 5 campos + fuso
[1] @plantonista Vigia | prompt fixo
[1] sessão nova | por execução
:::
+++
| execução | estado |
|---|---|
| 16:30 | SUCCEEDED |
| 16:35 | RUNNING |
| 16:40 | PENDING |
- horário perdido :: é pulado, não acumula
???
É polling, não evento. Para reagir a evento existem Alertmanager → webhook e o khook (projeto à parte, último release v0.0.4 de 18/09/2025), fora do escopo hoje.
Atenção: com `auth.mode: insecure` (padrão) qualquer um que alcance a API mexe no Schedule.
