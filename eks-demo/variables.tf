variable "region" {
  description = "AWS region for the demo cluster."
  type        = string
  default     = "us-east-1"
}

variable "aws_profile" {
  description = "Optional AWS CLI profile (e.g. gabsdevops). Empty uses the default credential chain."
  type        = string
  default     = ""
}

variable "cluster_name" {
  description = "EKS cluster name. Also used as a name prefix."
  type        = string
  default     = "sre-day-kagent"
}

variable "kubernetes_version" {
  description = "EKS Kubernetes version. kagent 1.0 requires 1.37+ (PodCertificateRequest and ClusterTrustBundle)."
  type        = string
  default     = "1.37"
}

variable "vpc_cidr" {
  description = "VPC CIDR."
  type        = string
  default     = "10.42.0.0/16"
}

variable "domain_name" {
  description = "Base DNS name in a Route53 public hosted zone (intended: sre-day.gdantas.com.br, a delegated subzone). Leave empty to skip ACM, ExternalDNS and host-based Ingress."
  type        = string
  default     = ""
}

variable "route53_zone_id" {
  description = "Route53 hosted zone ID that serves domain_name. Required when domain_name is set."
  type        = string
  default     = ""
}

variable "ssm_parameter_prefix" {
  description = "SSM Parameter Store path prefix. ESO and Pod Identity are scoped to this prefix (SecureString, default AWS KMS key). Must start with /."
  type        = string
  default     = "/sre-day"

  validation {
    condition     = startswith(var.ssm_parameter_prefix, "/")
    error_message = "ssm_parameter_prefix must start with / (example: /sre-day)."
  }
}

variable "openai_ssm_parameter" {
  description = "SSM parameter name for the OpenAI API key. Value is the raw key (not JSON). Created by scripts/put-secrets.sh."
  type        = string
  default     = "/sre-day/kagent/openai"
}

variable "anthropic_ssm_parameter" {
  description = "SSM parameter name for the Anthropic API key. Value is the raw key (not JSON). Optional; created by scripts/put-secrets.sh."
  type        = string
  default     = "/sre-day/kagent/anthropic"
}

variable "enable_tempo" {
  description = "Install Grafana Tempo and fan out kagent traces to it in addition to Langfuse."
  type        = bool
  default     = false
}

variable "enable_helm_apps" {
  description = "Install Helm add-ons in this apply. Set false for a first targeted infra-only apply."
  type        = bool
  default     = true
}

variable "kagent_chart_version" {
  description = "kagent and kagent-crds Helm chart version (OCI)."
  type        = string
  default     = "1.0.1"
}

variable "kagent_openai_model" {
  description = "Default OpenAI model for the chart-generated ModelConfig."
  type        = string
  default     = "gpt-4.1-mini"
}

variable "tags" {
  description = "Extra tags merged into every AWS resource."
  type        = map(string)
  default     = {}
}
