# Bootstrap — bucket de state do Terraform

Cria o bucket S3 do state remoto da plataforma (`eks-demo/`). O state **deste**
módulo fica **local** (`terraform.tfstate` nesta pasta, gitignorado): é o
passo ovo-e-galinha, antes de o bucket existir.

Não use DynamoDB. O locking nativo do Terraform 1.10+ (`use_lockfile = true`
em `../backend.tf`) grava um arquivo `.tflock` no próprio bucket.

## O que o bucket tem

- Nome: o `bucket_name` do tfvars. O exemplo é `sre-day-2026-tfstate-123456789012` (conta de exemplo `123456789012`, região `us-east-1`). Se o bucket já existe, use o nome atual no tfvars. O `expected_account_id` vazio não trava o plan; preencha para recusar outra conta.
- Versionamento
- SSE-S3 (AES256)
- Block Public Access (os quatro)
- Object Ownership `BucketOwnerEnforced`
- Bucket policy só TLS (`aws:SecureTransport`)
- Lifecycle: apaga versões não-correntes em 90 dias e multipart incompleto em 7
- `lifecycle.prevent_destroy = true` no bucket — um `terraform destroy` deste
  stack **falha de propósito**. O bucket deve sobreviver ao teardown da demo.

## Ordem

`terraform apply` cria um bucket (e, no passo 2, a plataforma inteira). É recurso pago.

```bash
# 1) este stack (state local)
cd bootstrap
cp terraform.tfvars.example terraform.tfvars   # bucket_name único
terraform init
terraform plan
terraform apply
cd ..

# 2) plataforma (state no bucket, locking nativo)
cp backend.hcl.example backend.hcl             # o mesmo bucket
terraform init -backend-config=backend.hcl
terraform plan
terraform apply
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
