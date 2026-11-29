# Rebuild do cluster — SRE Day 2026

Passos para subir de novo o EKS `sre-day-kagent` (us-east-1) **igual estava** antes do teardown de 28/11/2026 (21:38 America/Sao_Paulo). Sem segredos neste arquivo.

Teardown feito com OK do Gabs. **119 recursos destruídos**, `terraform destroy` exit 0. Conferido depois: zero clusters EKS, zero ALB/NAT/EIP/VPC/EBS do `sre-day-kagent`. A zona Route53 delegada e o bucket de state ficaram.

## O que sobreviveu (não precisa recriar)

- Zona pública `sre-day.gdantas.com.br` (`Z03072423W1E75J969L43`) — era só *data source*. Ficaram NS + SOA. O ápice `gdantas.com.br` não entra neste stack.
- Bucket de state `sre-day-2026-tfstate-216287962757` (`eks-demo/terraform.tfstate`, locking nativo). O stack `eks-demo/bootstrap/` tem `prevent_destroy` — **não destrua**.
- SSM `/sre-day/kagent/openai` e `/sre-day/kagent/anthropic` (criados por `scripts/put-secrets.sh`, fora deste Terraform). Só rode o script se algum parâmetro sumir.
- `terraform.tfvars` no Mac: `~/sre-day-2026/eks-demo/terraform.tfvars` (gitignorado). Cópia de segurança (não commitar): `~/sre-day-2026-backup/eks-demo/terraform.tfvars` e `/workspace/sre-day-2026-backup/` no box. State pré-destroy também está nesses backups (serial 42).

## O que nasce de novo no apply

- Cluster, VPC, NAT, EIP, ACM `*.sre-day.gdantas.com.br` + CNAME de validação.
- Records ExternalDNS (`kagent` / `grafana` / `langfuse`).
- Bucket S3 do Langfuse (nome com sufixo aleatório novo; o antigo `sre-day-kagent-langfuse-4263b1cf` foi apagado).
- **SSM `/sre-day/langfuse/*`** (public-key, secret-key, user-email, user-password): o Terraform recria com chaves e senha **novas**. Login depois do apply: `aws ssm get-parameter --name /sre-day/langfuse/user-email --with-decryption` e `.../user-password` (não imprimir a senha no chat).
- Headless init do Langfuse (org `sre-day`, projeto `sre-day-kagent`) e Secrets `langfuse/langfuse-init` + `observability/langfuse-otel`.

## Onde operar

No Mac do Gabs (`73edb476`, `~/sre-day-2026`). Essa pasta **não é git repo**. O código canônico está em `main` deste repositório. Antes do apply, sincronize `eks-demo/` (e `demo/`) com o `main` — alguns scripts/README no Mac estavam atrás; os `.tf` do apply anterior estavam iguais ao repo.

`allowed_cidrs` no tfvars: `189.68.46.233/32` (casa) e `45.184.142.187/32` (fora). Se o IP público mudou, atualize **antes** do apply (e de novo se mudar no venue).

## Ordem (29/11)

```bash
# 0) sessão AWS (expira com frequência)
aws sts get-caller-identity    # conta 216287962757
# se falhar: aws login   (ou o fluxo que o Gabs já usa nesta conta)

# 1) DNS da subzona delegada (a validação do ACM falha em 10 min se isso estiver quebrado)
dig NS sre-day.gdantas.com.br +short

# 2) tfvars no lugar, CIDRs conferidos
ls ~/sre-day-2026/eks-demo/terraform.tfvars
# se faltar: cp ~/sre-day-2026-backup/eks-demo/terraform.tfvars ~/sre-day-2026/eks-demo/

cd ~/sre-day-2026/eks-demo
# use o código do main (copie do clone git ou do box /workspace/sre-day-2026)

# 3) plataforma
terraform init
# Se o provider Helm reclamar na primeira vez (cluster ainda não existe):
#   terraform apply -target=module.vpc -target=module.eks
terraform apply    # só com o OK de ligar de novo; cria recursos pagos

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

## O que o Gabs precisa fazer amanhã

1. Estar com a sessão AWS válida (`aws login` se `sts` falhar).
2. Confirmar o IP público e, se mudou, editar `allowed_cidrs` no tfvars (não commitar).
3. Autorizar/acompanhar o `terraform apply` (já pediu para ligar de novo no dia 29/11).
4. Pegar o **novo** login do Langfuse no SSM (a senha antiga morreu no destroy).

Não mexer no bootstrap / bucket de state. Teardown de novo só com OK explícito (`eks-demo/scripts/teardown.sh`).

Export do cluster pré-destroy (YAML sem Secrets): `~/sre-day-2026-backup/cluster-export/` no Mac e `cluster-export.tar.gz` no box. Os manifests canônicos já estão no repo (`demo/`, `eks-demo/demo/`, `eks-demo/argo-events/`).
