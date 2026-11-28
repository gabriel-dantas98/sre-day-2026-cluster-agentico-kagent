# langfuse/

Prints reais do Langfuse self-hosted do cluster (1600×900, tema escuro), projeto `sre-day-kagent`. Fonte: `slides/assets/langfuse/`. Sem chaves ou senha na tela.

O collector (`transform/langfuse`) mapeia `gen_ai.conversation.id` → session, `user.id` → user, `gen_ai.main_agent.name` → nome do trace e tag do agente. O dashboard “Custos por agente e sessão” é criado por `eks-demo/scripts/langfuse-dashboards.sh`.

| arquivo | o que mostra |
| --- | --- |
| `01-traces-lista.png` | lista de traces |
| `02-trace-leitura.png` | detalhe do trace de leitura (`primeiro-agente`) |
| `03-generation-tokens-custo.png` | span `generate_content gpt-4.1-mini` com tokens, custo e latência |
| `04-trace-execucao.png` | detalhe do trace de execução (scale) |
| `05-tool-call-k8s-scale.png` | tool call `k8s_scale` (namespace `demo-agente`, réplicas 2) |
| `06-home-dashboard.png` | Home: traces, custo do modelo (~US$ 0,02), tokens, observações no tempo |
| `07-sessions.png` | Sessions: 4+ sessões kagent, user `admin@kagent.dev` (a coluna Total pode aparecer $0; o custo está no dashboard 09) |
| `08-users.png` | Users: `admin@kagent.dev`, tokens e custo totais |
| `09-dashboard-custo-agente-sessao.png` | dashboard custom: custo total, custo/tokens por agente (`sre`, `primeiro-agente`, `plantonista`), custo por sessão |
| `10-dashboard-tempo-latencia.png` | mesma dashboard, embaixo: custo no tempo e latência p95 por agente |
