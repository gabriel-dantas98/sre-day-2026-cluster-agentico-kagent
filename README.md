# Cluster Agêntico com kagent

Material da talk **Cluster Agêntico com kagent** (SRE Day, 2 de dezembro de 2026).

Repositório privado. **Não rode `terraform apply` nem instale nada na AWS sem o OK explícito do Gabs.**

## Conteúdo

| Caminho | O quê |
| --- | --- |
| [eks-demo/](eks-demo/) | Esqueleto Terraform/Helm da plataforma em EKS Auto Mode (ESO, ExternalDNS, ingress, Prometheus, OTel, Langfuse) e o [roteiro da demo](eks-demo/DEMO.md) (personas, A2A, eval). |
| [kind-lab/](kind-lab/) | Cluster kind local (Kubernetes 1.37) para experimentar sem gastar AWS. |
| [kagent-tabela-vendors.md](kagent-tabela-vendors.md) | Tabela de features (kagent, Solo, Cursor, Claude, Bedrock, Vertex). |
| [art/](art/) | Arte das personas da talk. |

O passo a passo do palco, a topologia dos agentes e o mini eval de 5 ações estão em [eks-demo/DEMO.md](eks-demo/DEMO.md).
