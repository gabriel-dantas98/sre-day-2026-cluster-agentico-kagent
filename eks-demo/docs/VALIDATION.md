# Validar o cluster pela CLI

Depois do apply (só com OK do Gabs) e do `./scripts/install-kagent.sh`, use o
mesmo principal IAM que rodou o Terraform: `enable_cluster_creator_admin_permissions`
cria um access entry de admin para esse caller. Se for usar outro usuário/role,
preencha `access_entries` no `terraform.tfvars`.

## Pré-requisitos (Mac)

Versões de referência na máquina do Gabs (25/11/2026): AWS CLI 2.42.3,
Terraform 1.16.0. `kubectl` deve ficar a no máximo uma versão menor/maior que
o cluster (1.37). `dig` já vem no macOS.

```bash
brew install awscli kubernetes-cli helm
# se ainda não tiver Terraform 1.10+:
brew install hashicorp/tap/terraform
```

Confira:

```bash
export PATH="/opt/homebrew/bin:$PATH"
aws --version          # aws-cli/2.x
kubectl version --client
helm version
terraform version      # >= 1.10.0, < 2.0.0
```

## Acesso kubectl

O output `configure_kubectl` (e o passo 1 de `next_steps`) imprime o comando
exato, com o alias fixo `sre-day` que o teardown e este script usam:

```bash
aws eks update-kubeconfig --region us-east-1 --name sre-day-kagent --alias sre-day
kubectl --context sre-day get nodes
```

O endpoint público do EKS precisa incluir o seu IP em `endpoint_public_access_cidrs`.

## Checks read-only

```bash
cd eks-demo
./scripts/validate-cluster.sh
```

O script **não altera** AWS nem o cluster (só port-forward temporário). Usa
sempre `--context sre-day`. Sai com código ≠ 0 se algum check obrigatório
falhar, e imprime uma tabela resumo.

| Check | O que olha |
| --- | --- |
| nodes Ready | todos os nodes com condição Ready=True |
| pods Running/Completed | todos os pods em Running (containers Ready) ou Succeeded, por namespace |
| PVCs Bound | nenhum PVC Pending/Lost (depende da StorageClass `auto-ebs-sc`) |
| StorageClass default | default = `ebs.csi.eks.amazonaws.com` |
| ingress ALB address | cada Ingress tem hostname/IP no status (SKIP se não houver Ingress) |
| ExternalDNS dig | `dig` nos hosts dos Ingress (SKIP se não houver host) |
| ESO ClusterSecretStore | `aws-parameter-store` Ready |
| ESO ExternalSecrets | todos Synced/Ready |
| Prometheus targets | port-forward + `/api/v1/targets` (todos `up`) |
| Grafana `/api/health` | port-forward no serviço do chart |
| Langfuse health | `/api/public/health` (fallback `/api/health`) |
| OTel collector | pods `otel-collector` Running/Ready |
| kagent agents Ready | CRs `Agent` com Ready (ou revision de sucesso) |

Para a demo (`demo/` aplicados), os agentes precisam existir; se o passo do
kagent ainda não rodou, esse check falha de propósito.
