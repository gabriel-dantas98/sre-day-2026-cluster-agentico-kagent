# SRE Day 2026 — plataforma de demo kagent em EKS Auto Mode

Esqueleto Terraform + Helm para a talk de **2 de dezembro de 2026**.  
`terraform apply` cria recursos pagos na conta AWS. A faixa de custo está no fim deste arquivo.

Baseado no exemplo oficial de Auto Mode do `terraform-aws-modules/eks` e no walkthrough da AWS: [ml-cluster-setup-tf](https://docs.aws.amazon.com/eks/latest/userguide/ml-cluster-setup-tf.html) (pasta `auto-mode`).

## Por que Helm no Terraform (e não ArgoCD)

A demo precisa subir e cair no mesmo dia, com um `terraform destroy`. `helm_release` entra no mesmo state da VPC/EKS: um apply, um destroy. ArgoCD ficaria melhor como narrativa de GitOps no palco, mas adiciona um control plane, um repositório, um bootstrap em dois tempos e um destroy mais sujo. Se no futuro a gente quiser mostrar GitOps, dá para trocar os releases deste módulo por um app-of-apps — o desenho dos add-ons permanece.

O kagent 1.0 é a exceção: a instalação oficial de Helm exige pools de certificado com `kubectl-ate` e um Postgres compartilhado. No dia da talk o caminho suportado para avaliação é o `kagent install` da CLI, com o overlay em `values/kagent.yaml`. Veja [Install kagent](https://kagent.dev/docs/kagent/latest/setup/installation/).

## Arquitetura

```mermaid
flowchart TB
  subgraph users [Público da demo]
    Dev[Laptop / Slack opcional]
  end

  subgraph dns [Route 53 + ACM]
    R53[Zona pública]
    ACM[Certificado *.dominio]
  end

  Dev -->|HTTPS| ALB
  R53 --> ALB
  ACM --> ALB

  subgraph eks [EKS Auto Mode 1.37 — us-east-1]
    ALB[ALB IngressClass alb]
    ALB --> UI[kagent-ui]
    ALB --> GR[Grafana]
    ALB --> LF[Langfuse web]

    ESO[External Secrets Operator]
    EDNS[ExternalDNS]
    PROM[kube-prometheus-stack]
    OTEL[OpenTelemetry Collector]
    OP[OpenTelemetry Operator]
    UI --> CTRL[kagent controller]
    CTRL --> OTEL
    OTEL -->|OTLP HTTP /api/public/otel| LF
    OTEL -.->|opcional| TEMPO[Tempo]
    PROM --> GR

    ESO -->|ClusterSecretStore| SSM
    ESO -->|ExternalSecret| SEC[Secrets kagent-openai / kagent-anthropic]
    SEC --> CTRL
    EDNS --> R53
  end

  subgraph aws [AWS]
    SSM[SSM Parameter Store<br/>/sre-day/kagent/*]
    S3[S3 Langfuse]
    LF --> PG[(Postgres in-cluster)]
    LF --> CH[(ClickHouse in-cluster)]
    LF --> KV[(Valkey in-cluster)]
    LF --> S3
  end

  CTRL -->|API OpenAI| OAI[OpenAI]
```

Pod Identity (não IRSA) autentica External Secrets, ExternalDNS e o Langfuse no S3. O Ingress usa o controller nativo do Auto Mode (`eks.amazonaws.com/alb`) — **não** instalamos o AWS Load Balancer Controller. Um único ALB (`alb.ingress.kubernetes.io/group.name: sre-day`) concentra os três hosts.

## O que o Gabs precisa fornecer

1. Credenciais AWS da conta **gabsdevops** (perfil CLI ou env), com permissão para EKS, VPC, IAM, S3, ACM, Route53 e SSM Parameter Store (`ssm:PutParameter` / `ssm:GetParameter*` em `/sre-day/*`, e `kms:Decrypt` na chave gerenciada `alias/aws/ssm`).
2. DNS: o domínio da talk é um **subdomínio delegado** `sre-day.gdantas.com.br` (não o ápice `gdantas.com.br`), para o ExternalDNS só mexer nessa zona. Sem a zona delegada, a plataforma sobe e as UIs ficam no `kubectl port-forward` ou no hostname do ALB. Antes do apply com DNS, confira a delegação: `dig NS sre-day.gdantas.com.br +short` tem que devolver os quatro NS da zona (a validação do ACM falha em 10 min se isso estiver faltando). Preencha `allowed_cidrs` com o seu IP público `/32` (e o do venue) — lista vazia deixa o ALB aberto na internet. Aperte também `endpoint_public_access_cidrs` no endpoint público do EKS (inclua o IP de quem roda o terraform).
3. As chaves dos modelos no **SSM Parameter Store**, como `SecureString` (KMS padrão `alias/aws/ssm`). O valor é a chave crua, não JSON. Grave com o script (entrada oculta, o valor não é impresso):

```bash
AWS_PROFILE=gabsdevops AWS_REGION=us-east-1 ./scripts/put-secrets.sh
```

Parâmetros padrão: `/sre-day/kagent/openai` (obrigatório) e `/sre-day/kagent/anthropic` (opcional). Terraform e este repositório só recebem os **nomes** dos parâmetros, nunca o valor. Não usamos Secrets Manager nem Vault: o ESO lê o Parameter Store via Pod Identity.

## Versões (conferidas em 24/11/2026)

| Peça | Versão |
| --- | --- |
| terraform-aws-modules/eks | 21.30.2 |
| terraform-aws-modules/vpc | 6.8.0 |
| terraform-aws-modules/eks-pod-identity | 2.11.0 |
| Kubernetes no EKS | 1.37 (kagent 1.0 exige 1.37+; EKS 1.37 entrou em standard support em 01/10/2026) |
| cert-manager | v1.21.3 |
| clickhouse-operator | 0.0.8 (pin do README do langfuse-k8s) |
| external-secrets | 2.15.0 |
| external-dns | 1.24.0 |
| kube-prometheus-stack | 93.10.0 |
| opentelemetry-operator / collector | 0.129.2 / 0.183.2 |
| langfuse (chart) | 2.2.6 (Langfuse v4) |
| kagent + kagent-crds | 1.0.1 |
| Grafana Tempo (opcional) | 3.2.1 |
| Terraform CLI | >= 1.10.0, < 2.0.0 (locking nativo S3; Mac do Gabs: 1.16.0); provider aws `~> 6.59` |
| State remoto | S3, nome em `backend.hcl` (exemplo `sre-day-2026-tfstate-123456789012`) / `eks-demo/terraform.tfstate` (`use_lockfile`, sem DynamoDB) |

## Langfuse: opção enxuta

Langfuse v4 precisa de Postgres, ClickHouse, Redis/Valkey e object storage. Aqui:

- **Postgres, Valkey e ClickHouse no cluster** (subcharts do chart oficial + operator). Evita RDS e ElastiCache, que teriam custo horário e um teardown extra.
- **S3 na conta AWS**, não SeaweedFS. É o que o [próprio chart recomenda](https://langfuse.com/self-hosting/deployment/kubernetes-helm) no lugar do object store bundled, e num dia de demo o bucket custa centavos.
- ClickHouse com **1 réplica**. cert-manager e o operator sobem antes do chart.

Senhas do Langfuse nascem em `random_password` e ficam só no state (gitignorado), via `set_sensitive`.

## State remoto (S3, locking nativo)

O state da plataforma fica no bucket nomeado em `backend.hcl`
(exemplo `sre-day-2026-tfstate-123456789012`; `eks-demo/terraform.tfstate`,
`encrypt=true`, `use_lockfile=true`). Não há tabela DynamoDB. O bucket é
criado pelo stack em [`bootstrap/`](bootstrap/), cujo state é **local**
(ovo-e-galinha). O nome do bucket não vai no `backend.tf`: `terraform init
-backend-config=backend.hcl`. Detalhes, `prevent_destroy` e ordem de
teardown: [bootstrap/README.md](bootstrap/README.md).

Commitar `.terraform.lock.hcl` (eks-demo e bootstrap). Só rode
`terraform init -upgrade` de propósito.

## Ordem de deploy

`terraform apply` cria a plataforma. Veja o custo no fim deste arquivo.

```bash
# 1) bucket de state (state local em bootstrap/)
cd bootstrap
cp terraform.tfvars.example terraform.tfvars   # ajuste bucket_name; o exemplo é 123456789012
terraform init
terraform apply
cd ..

# 2) plataforma (state no bucket)
cp terraform.tfvars.example terraform.tfvars
cp backend.hcl.example backend.hcl   # o mesmo bucket_name
# domínio pretendido: sre-day.gdantas.com.br + zone_id da zona delegada
# preencha allowed_cidrs e endpoint_public_access_cidrs com o seu IP/32
# se for usar DNS, a delegação NS tem que existir:
#   dig NS sre-day.gdantas.com.br +short
terraform init -backend-config=backend.hcl
# Se o provider Helm reclamar na primeira vez (cluster ainda não existe):
terraform apply -target=module.vpc -target=module.eks
terraform apply
aws eks update-kubeconfig --region us-east-1 --name sre-day-kagent --alias sre-day
./scripts/validate-cluster.sh   # read-only; ver docs/VALIDATION.md
# pode rodar antes ou depois do apply; precisa existir antes do install-kagent
./scripts/put-secrets.sh
./scripts/install-kagent.sh
# Langfuse: nada manual. O apply (langfuse-init.tf) cria org/projeto/chaves/usuário via headless init,
# grava em SSM /sre-day/langfuse/* e gera o Secret observability/langfuse-otel.
# Login: e-mail em /sre-day/langfuse/user-email, senha em /sre-day/langfuse/user-password (aws ssm get-parameter --with-decryption).
```

1. VPC + NAT único + EKS Auto Mode (`system`; pool geral nosso `demo` em `nodepools.tf`, `m5a.large`; `general-purpose` gerenciado desligado por padrão, `keep_builtin_general_pool`) + Pod Identity agent.
2. IAM Pod Identity, bucket S3, ACM (se houver domínio).
3. cert-manager → clickhouse-operator → External Secrets / ExternalDNS / kube-prometheus-stack → OpenTelemetry operator + collector → Langfuse → `platform-extras` (IngressClass, Ingresses, ClusterSecretStore, ExternalSecret).
4. CLI `kagent install` com `values/kagent.yaml` (ModelConfig OpenAI + tracing no collector).
5. Chaves de projeto do Langfuse no collector (o export OTLP só autentica depois desse passo).

Hosts, com a zona delegada: `kagent.sre-day.gdantas.com.br`, `grafana.sre-day.gdantas.com.br`, `langfuse.sre-day.gdantas.com.br`.

O Ingress usa um único ALB (`IngressClassParams.spec.group.name: sre-day`). O signup do Langfuse nasce desligado (`signUpDisabled: true`); para criar o primeiro usuário, ligue temporariamente, crie a conta e volte a desligar. PVCs usam a StorageClass padrão `auto-ebs-sc` (`ebs.csi.eks.amazonaws.com`, gp3). ExternalDNS roda com `policy: sync` só na subzona.

## Custo horário estimado (us-east-1, On-Demand)

Valores de **24/11/2026**, arredondados. São **estimativas** — o Auto Mode escolhe o instance type, e os preços mudam. Confira [EKS pricing](https://aws.amazon.com/eks/pricing/), [EC2 On-Demand](https://aws.amazon.com/ec2/pricing/on-demand/), [VPC/NAT](https://aws.amazon.com/vpc/pricing/) e [ELB](https://aws.amazon.com/elasticloadbalancing/pricing/).

**Medido (27/11/2026, depois do right-size):** 3× `m5a.large` (US$ 0,086/h cada) + taxa Auto Mode ≈ **US$ 0,29/h de nós**; com control plane, NAT e ALB a stack ociosa fica em ~US$ 0,50–0,55/h. A tabela abaixo é a hipótese original (2× `m7g.2xlarge`), mantida só como teto. Detalhes: [`docs/onde-esta-cada-coisa.md`](../docs/onde-esta-cada-coisa.md).

Hipótese original: ~2× `m7g.2xlarge` (8 vCPU / 32 GiB) para aguentar ClickHouse + Prometheus + Langfuse + workers do kagent.

| Item | Fonte | Estimativa US$/h |
| --- | --- | --- |
| Control plane EKS (standard support) | [EKS pricing](https://aws.amazon.com/eks/pricing/) | 0,10 |
| 2× m7g.2xlarge | ~2 × 0,3264 ([m7g.xlarge a 0,1632/h](https://cloud-credits.org/prices/ec2/m7g-xlarge/us-east-1) × 2) | ~0,65 |
| Taxa Auto Mode (~12% do On-Demand, por tipo) | [EKS Auto Mode](https://aws.amazon.com/eks/pricing/) | ~0,08 |
| NAT Gateway (1, single_nat_gateway) | 0,045/h + 0,045/GB | 0,045 + tráfego |
| ALB (1, group sre-day) | 0,0225/h + LCU | ~0,03 |
| IPv4 público (NAT + ENIs do ALB) | 0,005/h cada | ~0,015–0,025 |
| EBS gp3 dos PVCs (dezenas de GB) | ~0,08/GB-mês | ~0,02–0,05 |
| S3 + SSM Parameter Store + Route53 | mensal, irrelevante na hora | ~0,00 |
| **Faixa mais provável, stack ociosa** | | **~0,95–1,50** |
| Se o Auto Mode abrir 3 nós maiores | | **~1,80–2,50** |

Um dia de talk (~8 h) fica em torno de **US$ 8–20**. 24 h ligados: ~US$ 25–40. Fim de semana esquecido: ~US$ 50–80. OpenAI é à parte (tokens). Não deixe o cluster ligado depois da demo.

## Teardown

```bash
./scripts/teardown.sh   # pede para digitar "destroy"
```

O script fixa o contexto kubectl no alias `sre-day` (`aws eks update-kubeconfig --alias sre-day`), apaga os Ingress e os PVCs, espera os ALB `k8s-*` sumirem (em vez de um `sleep` fixo), desinstala o kagent que a CLI instalou fora do state, e roda `terraform destroy` **só do eks-demo**. Depois confira ALB, NAT, cluster, volumes EBS e o bucket do Langfuse. Os parâmetros SSM em `/sre-day/kagent/*` **não** são apagados. O bucket de state (`bootstrap/`) **também não**: destrua o eks-demo primeiro; o bucket tem `prevent_destroy` e, no dia a dia, deve ficar (histórico do state). Só apague o bootstrap depois, removendo o `prevent_destroy` num passo explícito — ver [bootstrap/README.md](bootstrap/README.md).

## Validação do cluster (com AWS, depois do apply)

Acesso kubectl e checks read-only: [docs/VALIDATION.md](docs/VALIDATION.md).
O output `configure_kubectl` tem o comando com `--alias sre-day`.

## Validação local (sem AWS)

```bash
# bootstrap (backend local; init baixa providers, não cria o bucket)
cd bootstrap && terraform init && terraform validate && cd ..
# eks-demo: -backend=false enquanto o bucket ainda não existe
terraform init -backend=false
terraform fmt -recursive
terraform validate
```

## Apêndice

Slack / OpenClaw: [`appendix/slack-kagent.md`](appendix/slack-kagent.md). No kagent 1.0 o `AgentHarness` saiu; o caminho é A2A ou um Harness `byo`.

## Roteiro da talk

O passo a passo das personas, o desenho A2A/MCP e o mini eval estão em [DEMO.md](DEMO.md).
