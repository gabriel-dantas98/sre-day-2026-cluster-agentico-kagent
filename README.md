<p align="center">
  <img src="demo/brand/logo-stack.png" alt="SREday" width="160">
</p>

<h1 align="center">Cluster Agêntico com kagent</h1>

<p align="center">
  Demo da talk no SRE Day Campinas · 2 de dezembro de 2026 · Gabriel Dantas
</p>

<p align="center">
  <a href="https://kagent.dev"><img alt="kagent" src="https://img.shields.io/badge/kagent-1.0-111111"></a>
  <a href="https://aws.amazon.com/eks/"><img alt="EKS" src="https://img.shields.io/badge/Amazon_EKS-Auto_Mode-FF9900"></a>
  <a href="https://www.terraform.io"><img alt="Terraform" src="https://img.shields.io/badge/Terraform-%3E%3D1.10-7B42BC"></a>
  <a href="https://opentelemetry.io"><img alt="OpenTelemetry" src="https://img.shields.io/badge/OpenTelemetry-collector-F5A800"></a>
  <a href="https://langfuse.com"><img alt="Langfuse" src="https://img.shields.io/badge/Langfuse-v4-F97316"></a>
</p>

<p align="center">
  <a href="https://gdantas.com.br/talks/sre-day-2026">
    <img src="docs/assets/slide-01.png" alt="Primeiro slide da talk Cluster Agêntico com kagent, no SRE Day Campinas 2026" width="800">
  </a>
</p>

<p align="center">
  <a href="demo/video/full-demo.mp4"><strong>Vídeo da demo</strong></a>
  ·
  <a href="https://gdantas.com.br/talks/sre-day-2026"><strong>Talk</strong></a>
  ·
  <a href="https://sreday.com/2026-campinas-q4/"><strong>SRE Day Campinas 2026</strong></a>
</p>

Cluster EKS Auto Mode com [kagent](https://kagent.dev) 1.0. Os agentes rodam no cluster. O trace sai do kagent, passa pelo OpenTelemetry Collector e chega no Langfuse. Prometheus alimenta o Grafana. A talk mostrou o agente publicando a página da palestra num ALB público, separado do ALB da plataforma.

Vídeo: [`demo/video/full-demo.mp4`](demo/video/full-demo.mp4) (1920×1080, 3 min 01 s, sem áudio).

## Arquitetura

Dois ALBs. O da plataforma (`IngressClass` `alb`, grupo `sre-day`) só aceita os CIDRs de `allowed_cidrs` e publica kagent, Grafana e Langfuse. O da página da palestra (`alb-public`, grupo `sre-day-palestra`) é `0.0.0.0/0` e não serve essas três UIs.

```mermaid
flowchart TB
  user[Quem assiste]
  user --> albPub[ALB público<br/>página da palestra]
  user --> albAllow[ALB com allowlist<br/>kagent · Grafana · Langfuse]

  subgraph eks [EKS Auto Mode]
    kagent[kagent]
    otc[OpenTelemetry Collector]
    prom[Prometheus]
    graf[Grafana]
    lf[Langfuse]
    tempo[Tempo]
  end

  albAllow --> kagent
  albAllow --> graf
  albAllow --> lf
  kagent --> otc
  otc --> lf
  otc -.-> tempo
  prom --> graf
```

Chaves de modelo não estão no git. O External Secrets Operator lê SSM SecureString em `/sre-day/kagent/*`. O Terraform grava org, projeto e senha inicial do Langfuse em `/sre-day/langfuse/*`. Tempo é opcional (`enable_tempo`, desligado na talk).

Mapa componente por arquivo: [`docs/onde-esta-cada-coisa.md`](docs/onde-esta-cada-coisa.md). Personas e eval: [`eks-demo/DEMO.md`](eks-demo/DEMO.md). Plataforma, versões e custo hora a hora: [`eks-demo/README.md`](eks-demo/README.md).

## Pré-requisitos

- AWS CLI com permissão para EKS, VPC, IAM, S3, ACM, Route 53 e SSM
- Terraform `>= 1.10` e `< 2`, kubectl, Helm, CLI do kagent
- Zona pública delegada, se quiser DNS e TLS. Na talk foi `sre-day.gdantas.com.br`. Sem zona, as UIs ficam no port-forward (`make urls`)
- Chaves de modelo só no Parameter Store, gravadas com `eks-demo/scripts/put-secrets.sh`. O script não imprime o valor

## Subir

`terraform apply` cria recurso pago. A stack ociosa da talk ficou em torno de **US$ 0,50–0,55/h**. Destrua quando acabar.

```bash
cd eks-demo/bootstrap
cp terraform.tfvars.example terraform.tfvars   # bucket_name único; o exemplo usa 123456789012
terraform init
terraform apply

cd ..
cp terraform.tfvars.example terraform.tfvars
cp backend.hcl.example backend.hcl             # o mesmo bucket
# allowed_cidrs e endpoint_public_access_cidrs: seu IP/32
# exemplo de documentação: 203.0.113.10/32
# domain_name + route53_zone_id se for usar DNS
terraform init -backend-config=backend.hcl
terraform apply

aws eks update-kubeconfig --region us-east-1 --name sre-day-kagent --alias sre-day
./scripts/put-secrets.sh          # /sre-day/kagent/openai (anthropic é opcional)
./scripts/install-kagent.sh
```

Se o bucket de state já existe, `bucket_name` no tfvars do bootstrap tem que ser o nome atual. O default do código é o exemplo `sre-day-2026-tfstate-123456789012` para o repositório não carregar um account id.

Login do Langfuse, depois do apply: parâmetros `/sre-day/langfuse/user-email` e `/sre-day/langfuse/user-password` (`aws ssm get-parameter --with-decryption`). O e-mail padrão do código é `you@example.com`. Sobrescreva com `langfuse_init_user_email` no tfvars.

O ALB da página da palestra usa o ARN do ACM em [`demo/talk-demo/04-resto.yaml`](demo/talk-demo/04-resto.yaml). Troque o exemplo pelo `terraform output -raw acm_certificate_arn`.

Demo curta: [`demo/talk-demo/README.md`](demo/talk-demo/README.md). Cluster local, sem AWS: [`kind-lab/`](kind-lab/).

## Destruir

```bash
cd eks-demo
./scripts/teardown.sh    # pede para digitar destroy
```

O script remove Ingress, PVCs, o kagent instalado pela CLI e roda `terraform destroy` do eks-demo. Deixa os parâmetros `/sre-day/kagent/*` e o bucket de state (`prevent_destroy` no bootstrap). Ordem e checagem de sobra: [`eks-demo/README.md`](eks-demo/README.md), [`REBUILD.md`](REBUILD.md).

## Estrutura

| Caminho | O quê |
| --- | --- |
| [`eks-demo/`](eks-demo/) | Terraform e Helm da plataforma (EKS, ESO, ingress, Prometheus, OpenTelemetry, Langfuse) |
| [`demo/`](demo/) | Roteiro, vídeo, marca do SRE Day, YAMLs da página pública |
| [`kind-lab/`](kind-lab/) | Cluster kind local |
| [`slides/`](slides/) | Deck em markdown |
| [`runbook-ui/`](runbook-ui/) | Notebook de shell da talk |
| [`art/`](art/) | Personas |
| [`docs/`](docs/) | Mapa do cluster e postmortems |
| [`kagent-tabela-vendors.md`](kagent-tabela-vendors.md) | Comparativo de runtimes de agente |

## Custos e avisos

Medido na talk (us-east-1, on-demand, novembro de 2026), stack ociosa depois do right-size: 3× `m5a.large` mais control plane, NAT e ALB, cerca de **US$ 0,50–0,55/h**. Um dia esquecido passa de US$ 10. OpenAI é à parte, por token. A tabela anterior, com nós maiores, está em [`eks-demo/README.md`](eks-demo/README.md).

- `allowed_cidrs` vazio deixa o ALB da plataforma aberto na internet. Use o seu IP `/32` e o do venue.
- `endpoint_public_access_cidrs` nasce `0.0.0.0/0`. Aperte para o IP de quem roda o Terraform.
- Ficam fora do git: `terraform.tfvars`, `backend.hcl`, `*.tfstate`, kubeconfig, `.env` e qualquer valor de chave. O account id de exemplo nos arquivos é `123456789012`.

## Licença

[MIT](LICENSE). Copyright 2026 Gabriel Dantas.
