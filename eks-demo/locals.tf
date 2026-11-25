locals {
  tags = merge(
    {
      Project   = "sre-day-2026"
      Talk      = "kagent"
      ManagedBy = "terraform"
      Cluster   = var.cluster_name
    },
    var.tags,
  )

  azs = slice(data.aws_availability_zones.available.names, 0, 3)

  enable_dns = var.domain_name != ""

  hosts = local.enable_dns ? {
    kagent   = "kagent.${var.domain_name}"
    grafana  = "grafana.${var.domain_name}"
    langfuse = "langfuse.${var.domain_name}"
  } : {}

  # Chart / module pins verified 2026-11-24.
  versions = {
    vpc_module            = "6.8.0"
    eks_module            = "21.30.2"
    pod_identity_module   = "2.11.0"
    cert_manager          = "v1.21.3"
    clickhouse_operator   = "0.0.8" # pin from langfuse-k8s README
    external_secrets      = "2.15.0"
    external_dns          = "1.24.0"
    kube_prometheus_stack = "93.10.0"
    otel_operator         = "0.129.2"
    otel_collector        = "0.183.2"
    langfuse              = "2.2.6"
    grafana_tempo         = "3.2.1"
  }

  namespaces = {
    cert_manager     = "cert-manager"
    clickhouse       = "clickhouse-operator"
    external_secrets = "external-secrets"
    external_dns     = "external-dns"
    observability    = "observability"
    langfuse         = "langfuse"
    kagent           = "kagent"
  }

  otel_endpoint = "http://otel-collector.${local.namespaces.observability}.svc.cluster.local:4317"

  # Official kagent OpenAI secret contract.
  kagent_openai_secret_name = "kagent-openai"
  kagent_openai_secret_key  = "OPENAI_API_KEY"
}

data "aws_availability_zones" "available" {
  filter {
    name   = "opt-in-status"
    values = ["opt-in-not-required"]
  }
}

data "aws_caller_identity" "current" {}

data "aws_route53_zone" "this" {
  count   = local.enable_dns ? 1 : 0
  zone_id = var.route53_zone_id != "" ? var.route53_zone_id : null
  name    = var.route53_zone_id == "" ? var.domain_name : null
}
