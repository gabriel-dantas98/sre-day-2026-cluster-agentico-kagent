# Langfuse: traces do kagent (lacunas da issue #9)

Resumo do que foi corrigido, do que é limitação do Langfuse e como validar.
Nenhum comando abaixo imprime chaves.

## O que mudou

| Lacuna | Causa | Correção |
| --- | --- | --- |
| Input/Output `undefined` nas generations | `captureContent` do kagent vem `false` por padrão e o runtime Go ADK deste digest não propagava a configuração do Helm para os spans. Os spans `generate_content` saíam sem `gen_ai.input.messages` e `gen_ai.output.messages`. | `config.runtimeDefaults.telemetry.captureContent: true` em `values/kagent.yaml` e `spec.env` com `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=SPAN_ONLY` em `demo/00-harness/kagent-harness.yaml` (a variável vale por Harness e vence o default). |
| Traces `POST /mcp` sem agente, custo $0 | O `kagent-controller` chama o próprio `/mcp` a cada ~5 min. Cada chamada vira um trace raiz com 1 span, sem sessão e sem agente. | Processor `filter/langfuse_noise` no collector descarta só o span raiz `POST /mcp` do controller. Chamadas `/mcp` dentro de um trace de agente não são afetadas. |
| Spans do controller (`CreateSession`, `SendMessage`, `TaskStoreService/*`) sem nome de agente | São spans de infraestrutura do mesmo trace. O controller não sabe o agente: o span só traz o IP do serviço de destino e o OpenTelemetry Collector não copia atributos entre spans de um trace. | Esses spans ganham `metadata.component = controller` para dar para filtrar. O nome do agente continua nos spans do próprio agente (`invoke_agent`, `generate_content`, `a2a.request`). |

Traces antigos, anteriores ao processor `transform/langfuse`, continuam aparecendo como `n/a`. Não dá para reescrever dados já ingeridos.

## Limitações que não são do repositório

- **Sessions com $0.00 na tabela nativa.** O custo da generation é calculado pelo Langfuse (tabela de preços do modelo) e a tabela de Sessions pode somar só o custo enviado pelo cliente. É o bug upstream [langfuse/langfuse#15109](https://github.com/langfuse/langfuse/issues/15109). A API de metrics e o dashboard de custos somam certo. Confira com a consulta de metrics abaixo ou atualize o Langfuse e teste de novo.
- **p95 de `SendMessage` ~10 s.** O span do controller engloba a chamada A2A inteira (orquestrador, subagente e modelo). O modelo responde em 1 a 2 s. Para o tempo do modelo, use a latência do span `generate_content`.

## Atenção: conteúdo sensível

Com `captureContent` os prompts, as respostas e o system prompt de todos os agentes vão para o Langfuse. Em um cluster de demo isso é o que se quer. Em produção, restrinja o acesso ao Langfuse e defina retenção. Para desligar: `captureContent: false` e `NO_CONTENT` no Harness. A configuração só vale para Sessions criadas depois que o Agent for recompilado.

## Como aplicar sem Terraform

```bash
# collector (as mesmas mudanças de values/otel-collector.yaml.tftpl)
terraform -chdir=eks-demo apply -target=helm_release.otel_collector

# kagent
helm upgrade kagent oci://ghcr.io/kagent-dev/kagent/helm/kagent --version 1.0.1 \
  -n kagent --reuse-values --set config.runtimeDefaults.telemetry.captureContent=true

# harness (recompila os Agents; espere status.latestSuccessfulRevision mudar)
kubectl apply -f eks-demo/demo/00-harness/kagent-harness.yaml
```

## Como validar

```bash
kagent agent session create --agent primeiro-agente -o json   # use uma Session nova
kagent agent invoke --session <id> --task "Audit check: quanto é 2+2?"

# generation com input/output preenchidos (API v2, Langfuse 4.x em modo events)
kubectl -n langfuse port-forward svc/langfuse-web 13000:3000 &
BASIC=$(kubectl -n observability get secret langfuse-otel -o jsonpath='{.data.LANGFUSE_OTEL_BASIC}' | base64 -d)
curl -s -H "Authorization: Basic $BASIC" \
  'http://localhost:13000/api/public/v2/observations?type=GENERATION&limit=1&fields=core,basic,usage,io'
```

Resultado esperado: `input` e `output` com JSON, `totalCost` > 0 e `sessionId` igual ao da Session. Nos logs do collector (`kubectl -n observability logs deploy/otel-collector`) não deve haver `error` e o trace `POST /mcp` raiz não deve mais chegar ao Langfuse.

Em Langfuse 4.x no modo `events_only`, `/api/public/traces` e `/api/public/sessions` retornam erro por design. Use `/api/public/v2/observations` e `/api/public/v2/metrics`.
