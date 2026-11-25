# Bootstrap — bucket de state do Terraform

Cria o bucket S3 do state remoto da plataforma (`eks-demo/`). O state **deste**
módulo fica **local** (`terraform.tfstate` nesta pasta, gitignorado): é o
passo ovo-e-galinha, antes de o bucket existir.

Não use DynamoDB. O locking nativo do Terraform 1.10+ (`use_lockfile = true`
em `../backend.tf`) grava um arquivo `.tflock` no próprio bucket.

## O que o bucket tem

- Nome padrão: `sre-day-2026-tfstate-216287962757` (conta `216287962757`, região `us-east-1`)
- Versionamento
- SSE-S3 (AES256)
- Block Public Access (os quatro)
- Object Ownership `BucketOwnerEnforced`
- Bucket policy só TLS (`aws:SecureTransport`)
- Lifecycle: apaga versões não-correntes em 90 dias e multipart incompleto em 7
- `lifecycle.prevent_destroy = true` no bucket — um `terraform destroy` deste
  stack **falha de propósito**. O bucket deve sobreviver ao teardown da demo.

## Ordem (só com OK do Gabs)

```bash
# 1) este stack (state local)
cd bootstrap
terraform init
terraform plan
terraform apply    # só com OK — cria o bucket
cd ..

# 2) plataforma (state no bucket, locking nativo)
terraform init     # agora usa ../backend.tf
terraform plan
terraform apply    # só com OK
```

Teardown: **primeiro** destrua o eks-demo (`../scripts/teardown.sh`), **depois**
decida se o bucket fica (recomendado: fica, é barato e guarda o histórico).
Para apagar o bucket, remova o `prevent_destroy` num commit explícito, faça
`terraform apply` dessa mudança e só então `terraform destroy` aqui. Esvaziar
o bucket à mão também exige apagar as versões.

## Validação (sem apply)

```bash
terraform init
terraform fmt
terraform validate
terraform plan     # na máquina com credenciais; não aplica
```
