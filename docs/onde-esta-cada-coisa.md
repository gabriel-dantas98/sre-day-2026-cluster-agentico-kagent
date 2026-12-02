# Onde está cada coisa no cluster

Mapa do que roda no EKS `sre-day-kagent` (us-east-1) e de onde isso é declarado neste repositório. Conferido no cluster ao vivo em **27/11/2026 ~00:55 (America/Sao_Paulo)**.

Quase toda a plataforma entra por **Helm no Terraform** (`helm_release` em `eks-demo/helm-*.tf`). Argo CD existe, mas no cluster só sincroniza o **demo-nginx** — não é um app-of-apps da plataforma (isso só aparece no branch `wip/gitops-slides-local`, que não está aplicado). kagent, Argo Events e os agentes foram instalados por **script / `kubectl apply`**, fora do state do Terraform.

`terraform apply` cria recurso pago. Veja o custo em [`eks-demo/README.md`](../eks-demo/README.md).

## Tabela

| Componente | Caminho no repo | Como sobe |
|---|---|---|
| VPC, EKS Auto Mode, IAM/Pod Identity, S3 Langfuse, ACM/DNS | `eks-demo/*.tf` (`vpc.tf`, `eks.tf`, `iam-pod-identity.tf`, `s3-langfuse.tf`, `acm.tf`) | Terraform |
| Namespaces da plataforma | `eks-demo/namespaces.tf` | Terraform |
| StorageClass `auto-ebs-sc` | `eks-demo/storageclass.tf` | Terraform |
| cert-manager | chart oficial; versão em `eks-demo/locals.tf`; release em `eks-demo/helm-cert-manager.tf` | Terraform (`helm_release`) |
| clickhouse-operator | `eks-demo/helm-clickhouse-operator.tf` | Terraform (`helm_release`) |
| External Secrets | values `eks-demo/values/external-secrets.yaml`; `eks-demo/helm-external-secrets.tf` | Terraform (`helm_release`) |
| ExternalDNS | `eks-demo/values/external-dns.yaml.tftpl`; `eks-demo/helm-external-dns.tf` | Terraform (`helm_release`, só se houver DNS) |
| kube-prometheus-stack (Prometheus, Grafana, Alertmanager) | `eks-demo/values/kube-prometheus-stack.yaml`; `eks-demo/helm-kube-prometheus.tf` | Terraform (`helm_release`) |
| OpenTelemetry operator + collector | `eks-demo/values/otel-collector.yaml.tftpl`; `eks-demo/helm-otel.tf` | Terraform (`helm_release`) |
| Langfuse (web, worker, Postgres, Redis, ClickHouse) | `eks-demo/values/langfuse.yaml.tftpl`; `eks-demo/helm-langfuse.tf` | Terraform (`helm_release`) |
| platform-extras: IngressClass ALB, Ingresses (`kagent` / `grafana` / `langfuse`), ClusterSecretStore SSM, ExternalSecrets das chaves | chart local `eks-demo/charts/platform-extras/`; `eks-demo/helm-platform-extras.tf` | Terraform (`helm_release`) |
| NodePool `demo` (`m5a.large`, máx. 2 nós) + `compute_config` do EKS sem o `general-purpose` gerenciado | `eks-demo/nodepools.tf`; `keep_builtin_general_pool` em `eks-demo/variables.tf` / `eks-demo/eks.tf` | Terraform (`kubernetes_manifest`) |
| NodeClass/NodePool `sre-day` (gVisor, `user.max_user_namespaces`) | `eks-demo/manifests/nodeclass-userns.yaml` (placeholders preenchidos por `eks-demo/scripts/enable-userns.sh`) | Script (`kubectl apply`), não está no Terraform |
| kagent + Agent Substrate (CRDs, controller, UI, tools, Postgres, ate-system) | `eks-demo/kagent-install-config.yaml`, overlay `eks-demo/values/kagent.yaml`, `eks-demo/scripts/install-kagent.sh` | Script (`kagent install` / Helm), fora do state |
| ModelConfigs, Agents, AgentTemplates, RemoteMCPServers, Harness | `eks-demo/demo/` (ex.: `03-bug-developer/`, `04-plantonista/`, `05-sre-observability/`, `08-sao-jeronimo/`, `00-harness/`) | `kubectl apply` dos manifests; **não** há Application do Argo pra isso |
| Argo CD | `eks-demo/scripts/install-argocd.sh` (chart `argo-cd` 10.19.1) | Script (`helm upgrade --install`), fora do state |
| Application `demo-nginx` | `eks-demo/manifests/argocd-nginx-application.yaml` · fonte `demo-apps/nginx/` | Argo CD (único app no cluster: Synced / Healthy) |
| Argo Events (controller, EventBus JetStream ×3, EventSource, Sensor) | chart instalado na hora (2.4.28); manifests `eks-demo/argo-events/` | Script (`helm`) + `kubectl apply`; fora do state |
| Tempo | `eks-demo/helm-kube-prometheus.tf` (`helm_release.tempo`, `var.enable_tempo`) | Terraform, **desligado** nesta demo (release não aparece no cluster) |

Serviços ao vivo (nome / porta, conferidos no cluster):

| UI / API | Namespace | Service | Porta |
|---|---|---|---|
| Argo CD UI | `argocd` | `argocd-server` | 80 (HTTPS 443 também; o install liga `server.insecure`) |
| Grafana | `observability` | `kube-prometheus-stack-grafana` | 80 |
| Prometheus | `observability` | `kube-prometheus-stack-prometheus` | 9090 |
| Langfuse | `langfuse` | `langfuse-web` | 3000 |
| kagent UI | `kagent` | `kagent-ui` | 8080 |
| Argo Events | `argo-events` | só `eventbus-default-js-svc` (NATS/JetStream) | — |

Argo Events **não tem interface**. A UI de eventos do ecossistema Argo é a do **Argo Workflows** (`argo-server`); esse componente não está instalado. EventSource/Sensor se olham com `kubectl` (ou o Argo CD, se um dia forem um Application).

Ingress no ALB (grupo `sre-day`), se o seu IP estiver em `allowed_cidrs`: `https://kagent.sre-day.gdantas.com.br`, `https://grafana.sre-day.gdantas.com.br`, `https://langfuse.sre-day.gdantas.com.br`. Argo CD e Prometheus **não** têm Ingress — use o Makefile.

Port-forward: `make urls` e os targets no [Makefile](../Makefile) da raiz.

## Uso e right-size (aplicado em 27/11/2026)

Medido no cluster ligado ~25 h, janela de **12 h** no Prometheus (não há metrics-server, então não roda `kubectl top`). O right-size foi **aplicado** em 27/11/2026 (branch `infra-dx`).

### Antes → depois

| | Antes | Depois |
|---|---|---|
| Nós | 4× `c6a.large` (2 vCPU / 4 GiB, `general-purpose`) + 1× `m5a.large` (`sre-day`) | **3× `m5a.large`** (2 vCPU / 8 GiB, uma por AZ) |
| Pools | `general-purpose` (gerenciado) + `sre-day` | `system` (vazio), `demo` (nosso, `eks-demo/nodepools.tf`, peso 50, máx. 2 nós) e `sre-day` (gVisor, máx. 3 nós) |
| Pedidos de CPU | 5,80 (Langfuse 3,15) | ~4,0 (Langfuse web e ClickHouse `1` → `250m`, Keeper 3× `250m` → `100m`) |
| Uso real (12 h) | CPU média 7,5%, máx. 13,6%; memória média 50%, máx. 86% (nos `c6a`) | pedidos: ~4,0 de 5,34 CPU e ~12 de ~21 GiB alocáveis |

O Auto Mode gerou os nós novos no pool `sre-day` (sem taint, mesmo preço), então hoje os 3 nós estão lá; o pool `demo` fica como primeira escolha para crescer (peso maior). O pool `sre-day` ganhou `limits` (6 vCPU) para o custo não passar de 3 nós.

### Custo dos nós (us-east-1, On-Demand Linux, lista pública ~nov/2026)

`c6a.large` = **US$ 0,0765/h**, `m5a.large` = **US$ 0,086/h**.

| | Antes | Depois |
|---|---|---|
| EC2 | US$ 0,392/h | US$ 0,258/h |
| Taxa Auto Mode (~12% do On-Demand) | ~US$ 0,047/h | ~US$ 0,031/h |
| Nós (EC2 + Auto Mode) | **~US$ 0,439/h** | **~US$ 0,289/h** |
| Economia | — | **~US$ 0,15/h** (~US$ 3,60/dia, ~US$ 25/semana) |

Control plane (US$ 0,10/h), NAT e ALB não mudaram.

### Como foi aplicado e como voltar

- `eks-demo/values/langfuse.yaml.tftpl`: pedidos de CPU baixos (web, ClickHouse, Keeper).
- `eks-demo/nodepools.tf`: NodePool `demo` (`m5a.large`, NodeClass `default` — que **não** se patcha, o controller reverte).
- `eks-demo/eks.tf` + `var.keep_builtin_general_pool` (padrão `false`): tira o `general-purpose` gerenciado do `compute_config`.
- Migração em dois passos (os pods precisam de onde pousar antes de o pool antigo sumir): `terraform apply -var keep_builtin_general_pool=true` (cria `demo`), depois `terraform apply`.
- Rollback: `terraform apply -var keep_builtin_general_pool=true` traz de volta o `general-purpose`.
