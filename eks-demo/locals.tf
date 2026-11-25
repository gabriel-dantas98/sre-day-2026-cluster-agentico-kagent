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

  # Optional exact SSM KMS key, or all keys in this account/region (see var.ssm_kms_key_arn).
  ssm_kms_key_arns = var.ssm_kms_key_arn != "" ? [var.ssm_kms_key_arn] : [
    "arn:aws:kms:${var.region}:${data.aws_caller_identity.current.account_id}:key/*"
  ]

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

  lifecycle {
    postcondition {
      condition     = trimsuffix(self.name, ".") == var.domain_name && !self.private_zone
      error_message = "route53_zone_id must be the delegated public zone whose name equals domain_name (not the apex)."
    }
  }
}

check "allowed_cidrs_when_dns" {
  assert {
    condition     = length(var.allowed_cidrs) > 0 || !local.enable_dns
    error_message = "Set allowed_cidrs to your public IP/32 (and the venue) before exposing Ingress. An empty list leaves the ALB open to the internet."
  }
}
