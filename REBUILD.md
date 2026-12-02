# Rebuild do cluster — SRE Day 2026

Passos para subir de novo o EKS `sre-day-kagent` (us-east-1) **igual estava** antes do teardown de 28/11/2026 (21:38 America/Sao_Paulo). Sem segredos neste arquivo.

Teardown feito com OK do Gabs. **119 recursos destruídos**, `terraform destroy` exit 0. Conferido depois: zero clusters EKS, zero ALB/NAT/EIP/VPC/EBS do `sre-day-kagent`. A zona Route53 delegada e o bucket de state ficaram.

## O que sobreviveu (não precisa recriar)

- Zona pública delegada (na talk, `sre-day.gdantas.com.br`) — era só *data source*. Ficaram NS + SOA. O ápice não entra neste stack. O zone id: `aws route53 list-hosted-zones-by-name`.
- Bucket de state, nome em `backend.hcl` e em `bootstrap/terraform.tfvars` (exemplo `sre-day-2026-tfstate-123456789012`, chave `eks-demo/terraform.tfstate`, locking nativo). O stack `eks-demo/bootstrap/` tem `prevent_destroy`. Se o bucket já existe, o `bucket_name` do tfvars tem que ser o nome atual: o default do código agora é o exemplo, de propósito.
- SSM `/sre-day/kagent/openai` e `/sre-day/kagent/anthropic` (criados por `scripts/put-secrets.sh`, fora deste Terraform). Só rode o script se algum parâmetro sumir.
- `terraform.tfvars`, `backend.hcl` e o state local do bootstrap ficam fora do git. Guarde a sua cópia. Não commite.

## O que nasce de novo no apply

- Cluster, VPC, NAT, EIP, ACM `*.sre-day.gdantas.com.br` + CNAME de validação.
- Records ExternalDNS (`kagent` / `grafana` / `langfuse`).
- Bucket S3 do Langfuse (nome com sufixo aleatório novo; o antigo `sre-day-kagent-langfuse-4263b1cf` foi apagado).
- **SSM `/sre-day/langfuse/*`** (public-key, secret-key, user-email, user-password): o Terraform recria com chaves e senha **novas**. Login depois do apply: `aws ssm get-parameter --name /sre-day/langfuse/user-email --with-decryption` e `.../user-password` (não imprimir a senha no chat).
- Headless init do Langfuse (org `sre-day`, projeto `sre-day-kagent`) e Secrets `langfuse/langfuse-init` + `observability/langfuse-otel`.

## Onde operar

O código canônico é o `main` deste repositório.

`allowed_cidrs` no tfvars: o seu IP público `/32` (casa e venue). Exemplo de documentação: `203.0.113.10/32`. Se o IP mudar, atualize antes do apply.

## Ordem (29/11)

```bash
# 0) sessão AWS (expira com frequência)
aws sts get-caller-identity    # a conta de backend.hcl / expected_account_id
# se falhar: aws login   (ou o fluxo que o Gabs já usa nesta conta)

# 1) DNS da subzona delegada (a validação do ACM falha em 10 min se isso estiver quebrado)
dig NS sre-day.gdantas.com.br +short

# 2) tfvars e backend.hcl no lugar (gitignored), CIDRs conferidos
cd eks-demo
test -f terraform.tfvars && test -f backend.hcl

# 3) plataforma
terraform init -backend-config=backend.hcl
# Se o provider Helm reclamar na primeira vez (cluster ainda não existe):
#   terraform apply -target=module.vpc -target=module.eks
terraform apply    # cria recursos pagos

aws eks update-kubeconfig --region us-east-1 --name sre-day-kagent --alias sre-day
./scripts/validate-cluster.sh   # read-only

# 4) chaves dos modelos (só se os params SSM /sre-day/kagent/* não existirem)
# ./scripts/put-secrets.sh

# 5) kagent 1.0 + substrate (fora do state; o script também roda enable-userns.sh)
./scripts/install-kagent.sh

# 6) Argo CD + demo-nginx (opcional, mas estava no cluster)
./scripts/install-argocd.sh

# 7) Argo Events + EventSource/Sensor da talk (vigia-a2a → plantonista)
helm repo add argo https://argoproj.github.io/argo-helm
helm upgrade --install argo-events argo/argo-events --version 2.4.28 \
  -n argo-events --create-namespace --wait
kubectl apply -f argo-events/     # a partir de eks-demo/

# 8) agentes da plataforma (bug-developer, plantonista, sre, sao-jeronimo, …)
kubectl apply -f demo/02-modelconfigs/ -f demo/00-harness/ \
  -f demo/03-bug-developer/ -f demo/04-plantonista/ \
  -f demo/05-sre-observability/ -f demo/06-specialists-as-tools/ \
  -f demo/08-sao-jeronimo/

# 9) dashboard de custos do Langfuse (chaves do Secret, nada impresso)
./scripts/langfuse-dashboards.sh

# 10) demo do vídeo / ensaio: primeiro-agente + demo-agente + argo-ui (sensor vigia-ui)
# a partir da raiz do repo (não de eks-demo/)
#   ./demo/full-demo.sh          # ou INTERACTIVE=1 ./demo/full-demo.sh
#   ./demo/argo-ui/deploy.sh     # se rodar os passos na mão
```

Hosts, quando o ExternalDNS e o ACM terminarem: `https://kagent.sre-day.gdantas.com.br`, `https://grafana.sre-day.gdantas.com.br`, `https://langfuse.sre-day.gdantas.com.br`.

Se o ALB recusar o IP: conferir `allowed_cidrs` / `IngressClassParams` `inboundCIDRs`. Fallback: `kubectl port-forward -n kagent svc/kagent-ui 8082:8080`.

## Antes do apply

1. Sessão AWS válida (`aws login` se `sts` falhar).
2. IP público atual em `allowed_cidrs` no tfvars (não commitar).
3. `terraform apply` só se a conta e o custo estiverem certos.
4. Login novo do Langfuse no SSM (a senha anterior morreu no destroy de 28/11).

Deixe o bucket de state. Teardown: `eks-demo/scripts/teardown.sh`.

Os manifests canônicos estão no repo (`demo/`, `eks-demo/demo/`, `eks-demo/argo-events/`).
