# Onde está cada coisa no cluster

Mapa do que roda no EKS `sre-day-kagent` (us-east-1) e de onde isso é declarado neste repositório. Conferido no cluster ao vivo em **27/11/2026 ~00:55 (America/Sao_Paulo)**.

Quase toda a plataforma entra por **Helm no Terraform** (`helm_release` em `eks-demo/helm-*.tf`). Argo CD existe, mas no cluster só sincroniza o **demo-nginx** — não é um app-of-apps da plataforma (isso só aparece no branch `wip/gitops-slides-local`, que não está aplicado). kagent, Argo Events e os agentes foram instalados por **script / `kubectl apply`**, fora do state do Terraform.

**Não rode `terraform apply` nem altere o cluster sem o OK do Gabs.**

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

## Uso e direito a um cluster menor

Medido no cluster ligado ~25 h, janela de **12 h** no Prometheus (não há metrics-server, então não roda `kubectl top`). **Nada foi redimensionado nem aplicado.**

### Nós agora

| NodePool | Qtd | Tipo | vCPU / RAM | Alocável (aprox.) |
|---|---|---|---|---|
| `general-purpose` (Auto Mode) | 4 | `c6a.large` | 2 / 4 GiB | 1780m · ~3,0 GiB |
| `sre-day` (gVisor / userns) | 1 | `m5a.large` | 2 / 8 GiB | 1780m · ~6,9 GiB |
| `system` | 0 | — | — | — |

Pedidos dos pods (Running): **5,80 CPU e 12 GiB**, em 63 pods. Os mais pesados: Langfuse ClickHouse (1 CPU / 2 GiB), worker gVisor do kagent (1 CPU / 2 GiB), Langfuse web (1 CPU / 1,5 GiB). Langfuse sozinho pede 3,15 CPU / 5,1 GiB.

Pedidos vs alocável por nó (é isso que impede o Auto Mode de devolver máquina):

| Nó | Pool | CPU pedido | Memória pedida |
|---|---|---|---|
| 4× `c6a.large` | general-purpose | 56–84% | 65–93% |
| 1× `m5a.large` | sre-day | 70% | 38% |

Uso **real** (Prometheus, 12 h):

| Métrica | Média do cluster | Máximo no período |
|---|---|---|
| CPU | **7,5%** | **13,6%** (um `c6a.large` chegou a isso) |
| Memória | **50%** | **86%** (um `c6a.large`; os outros ~21–60%) |

Leitura: a CPU está ociosa. A memória aperta nos `c6a.large` (só ~3 GiB alocáveis) porque o formato 2 vCPU / 4 GiB é curto para ClickHouse + web + Prometheus. Não dá para apagar um nó **sem** baixar pedidos: 5,80 CPU não cabem em 3×1780m + 1780m de gVisor (5,34 CPU).

### Custo atual dos nós (us-east-1, On-Demand Linux, lista pública ~nov/2026)

`c6a.large` = **US$ 0,0765/h**, `m5a.large` = **US$ 0,086/h**.

| | Agora | Proposta |
|---|---|---|
| Forma | 4× `c6a.large` + 1× `m5a.large` | 2× `m5a.large` (geral) + 1× `m5a.large` (gVisor) |
| EC2 | US$ 0,392/h | US$ 0,258/h |
| Taxa Auto Mode (~12% do On-Demand) | ~US$ 0,047/h | ~US$ 0,031/h |
| Nós (EC2 + Auto Mode) | **~US$ 0,439/h** | **~US$ 0,289/h** |
| Economia | — | **~US$ 0,15/h** (~US$ 3,60/dia, ~US$ 25/semana) |

Control plane (US$ 0,10/h), NAT e ALB não mudam. A proposta só mexe no compute.

### O que precisaria mudar (não aplicado)

1. Baixar pedidos de CPU do Langfuse em `eks-demo/values/langfuse.yaml.tftpl` (web `1` → `250m`; o ClickHouse do operator hoje pede 1 CPU — cabe baixar para `250m` numa demo ociosa). Isso libera ~1,5 CPU de pedido e deixa 3× `m5a.large` (5,34 CPU alocáveis, ~21 GiB) com folga.
2. Trocar o *shape* do pool geral de `c6a.large` (4 GiB) para `m5a.large` (8 GiB) e limitar a **2 nós**. O NodePool gerenciado `general-purpose` do Auto Mode não expõe tipo de instância neste módulo Terraform — um NodePool nosso (mesmo NodeClass `default`) com limite é o caminho; o `default` NodeClass **não** deve ser patchado (o controller reverte).

O rascunho está em [`eks-demo/docs/rightsize-nodepools.tf.example`](../eks-demo/docs/rightsize-nodepools.tf.example). **Não aplique** sem o OK do Gabs.
