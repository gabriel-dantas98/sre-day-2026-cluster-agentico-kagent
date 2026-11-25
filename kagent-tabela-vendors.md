# tabela de features — sre day 2026 (cluster agêntico com kagent)

checagem em 24/11/2026. células curtas; `?` = não deu pra afirmar com as fontes. o vertex ai agent engine entrou no gemini enterprise agent platform; a coluna usa esse nome curto.

| feature | kagent oss | solo enterprise | cursor cloud | claude managed | bedrock agentcore | vertex / gemini |
|---|---|---|---|---|---|---|
| quem hospeda | teu cluster k8s | teu cluster + suporte | saas cursor (aws) | saas anthropic | saas aws | saas google |
| self-hosted | sim, no cluster | sim; air-gap, fips | só enterprise (team pools) | sandbox/serviço, beta | não; instances na conta | não; vpc-sc |
| runtime / isolamento | substrate + gvisor (ou microvm) | igual + gestão do fleet | microvm firecracker, conta isolada | sandbox por sessão | microvm por sessão | sandbox linux gerenciado |
| definição do agente | crd + gitops | crd/gitops + ui + sso | ui, api, slack, pr | api / sdk, beta | api, harness, container | api, adk, runtime |
| tools via mcp | sim, remotemcpserver | sim + injeção no egress | sim; http recomendado | sim, url + vault | sim, runtime e gateway | sim, agent gateway |
| multiagente / a2a | sim, a2a nativo | igual | paralelo; não é a2a k8s | lead + especialistas | sim, mcp e a2a | sim, a2a |
| aprovação humana | gate de tools + perguntas | igual | review do pr (cmd auto) | por tool; mcp pede ok | policy no gateway; hitl parcial | policy no gateway; hitl ? |
| memória | vetorial entre sessões | igual + admin de checkpoint | estado da conversa / snapshot | memória entre sessões | memory short + long | memory bank |
| observabilidade | otel, logs, prometheus | + dashboards e analytics | log de sessão, audit | tracing da sessão | otel + cloudwatch | otel + cloud trace |
| multicluster | não nativo / ? | sim, federação | não (saas) | não (saas) | não (regiões aws) | não (gcp) |
| preço | apache 2.0 + llm | licença solo (consulta) | premium us$30+; uso do modelo | tokens + us$0,08/h | consumo vcpu/mem | consumo vcpu/mem |
| melhor uso | agents de ops no cluster | o mesmo, com governança | código que abre pr | tarefa longa geral | agents na conta aws | agents no gcp |

## secrets

kagent (oss e enterprise, 1.0): a credencial não entra no agente. o modelconfig aponta um secret do k8s no mesmo namespace (`apikeysecret` + `apikeysecretkey`). no mcp, o `remotemcpserver.headersfrom` lê um secret ou configmap. dá pra usar `actorjwt` ou `tokenpassthrough` no lugar da chave. o egress gateway do substrate busca o secret e troca o placeholder `kagent-credential-injected` no header de saída. pra rotacionar, atualiza o secret e reinicia o gateway (ele faz cache). no 0.x o agente era um deployment e a chave podia ir no pod; o pr #2868 trocou esse workaround pela injeção no gateway.

external secrets operator: caminho oficial. o chart documenta `extraobjects` com exemplo de `externalsecret`, e o guia de operação diz pra preencher o secret do modelo assim. a comunidade usa vault → eso → secret do k8s (posts do maniak, ago/2026; comentário no pr #2174 sobre vault no eks). o pr #2241 (vault secrets operator no chart) foi fechado em favor do `extraobjects`.

vault agent injector / csi sidecar no actor: sem evidência oficial. o desenho é o gateway ler um secret do k8s, não um volume no sandbox gvisor. injector/csi só entra se sincronizar pra um secret, ou se o secret ficar no pod do mcp (fora do actor). montar a chave no actor ia contra o modelo atual.

gvisor / substrate: o actor tem filesystem e rede próprios; a docs diz que a chave não vai pro ambiente nem pro fs do agente. o padrão da comunidade (maniak) é deixar a chave no pod mcp, do outro lado da parede. não achei docs oficiais testando injector/csi dentro do actor.

solo enterprise: a mesma injeção no egress (tls termina no gateway, o agente não segura a chave). extras: sso/oidc e rbac do catálogo. acesso on-behalf-of a mcp ainda está marcado como planejado, não ga.

cursor: secrets no dashboard, cifrados com kms, injetados como env na vm no start. “runtime secrets” saem do transcript, do output e do commit. mcp http (recomendado): a credencial fica fora da vm, a tool passa por proxy. mcp stdio: o server roda na vm e o agente vê o config. sem evidência de vault/eso (é saas).

claude managed agents: vault da anthropic. o agent declara o mcp sem auth; a sessão recebe `vault_ids`; a injeção é no boundary e o agente só vê placeholder. sem evidência de secret do k8s ou eso.

bedrock agentcore: identity faz broker de oauth/api key; o agente não deve carregar chave de longa duração. vertex / gemini: credencial de mcp só vai ao endpoint configurado; tokens de storage são downscoped. nos dois, o detalhe fino de eso/vault no teu cluster não se aplica (são saas).

## fontes

kagent / solo:

- https://kagent.dev/docs/kagent/latest/about/what-is-kagent/
- https://kagent.dev/docs/kagent/latest/setup/model-providers/about-model-providers/
- https://kagent.dev/docs/kagent/latest/about/substrate-runtime/networking-and-egress/
- https://kagent.dev/docs/kagent/latest/agents/egress-policies/
- https://kagent.dev/docs/kagent/latest/skills-and-mcp/about-tools/
- https://kagent.dev/docs/kagent/latest/get-started/your-first-mcp-tool/
- https://kagent.dev/docs/kagent/latest/operations/operational-considerations/
- https://kagent.dev/docs/kagent/latest/about/substrate-runtime/sandboxing/
- https://docs.solo.io/kagent/latest/about/what-is-kagent/
- https://www.solo.io/blog/announcing-kagent-1-0-ga
- https://github.com/kagent-dev/kagent/pull/2868
- https://github.com/kagent-dev/kagent/pull/2174
- https://github.com/kagent-dev/kagent/issues/345
- https://maniak.io/articles/2026-08-16-secure-sandbox-substrates-kagent-aws/
- https://maniak.io/articles/2026-08-17-aws-budget-sandboxagent-kagent-howto/

cursor / claude:

- https://cursor.com/docs/cloud-agent
- https://cursor.com/docs/cloud-agent/security
- https://cursor.com/docs/cloud-agent/capabilities
- https://cursor.com/pricing
- https://platform.claude.com/docs/en/managed-agents/overview
- https://platform.claude.com/docs/en/managed-agents/vaults
- https://claude.com/platform/claude-managed-agents

bedrock / vertex:

- https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html
- https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-how-it-works.html
- https://aws.amazon.com/bedrock/agentcore/pricing/
- https://aws.amazon.com/blogs/machine-learning/introducing-agent-to-agent-protocol-support-in-amazon-bedrock-agentcore-runtime/
- https://docs.cloud.google.com/gemini-enterprise-agent-platform/overview
- https://docs.cloud.google.com/gemini-enterprise-agent-platform/build/managed-agents/sandbox-environment
- https://docs.cloud.google.com/gemini-enterprise-agent-platform/optimize/observability/overview
- https://cloud.google.com/products/gemini-enterprise-agent-platform/pricing

landscape citado na intro da palestra:

- https://www.cncf.io/projects/agent-substrate/
- https://kubernetes.io/blog/2026/03/20/running-agents-on-kubernetes-with-agent-sandbox/
- https://www.cncf.io/announcements/2026/03/23/general-availability-of-dapr-agents-delivers-production-reliability-for-enterprise-ai/
