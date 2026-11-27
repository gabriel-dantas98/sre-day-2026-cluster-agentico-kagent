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

variable "allowed_cidrs" {
  description = "CIDRs allowed to reach the internet-facing ALB (IngressClassParams inboundCIDRs). Empty means no restriction (0.0.0.0/0). Set this to your public IP/32 (and the venue) before exposing Ingress."
  type        = list(string)
  default     = []
}

variable "endpoint_public_access_cidrs" {
  description = "CIDRs allowed to reach the EKS public API endpoint. Include the IP of whoever runs terraform/helm. Default is open; tighten to your IP/32 for the talk."
  type        = list(string)
  default     = ["0.0.0.0/0"]
}

variable "ssm_kms_key_arn" {
  description = "Optional exact KMS key ARN used by SSM SecureString (alias/aws/ssm). Leave empty to allow Decrypt on all keys in this account/region — looking up alias/aws/ssm with a data source fails the plan if no SecureString has ever been created there. After ./scripts/put-secrets.sh you can pin this with: aws kms describe-key --key-id alias/aws/ssm --query KeyMetadata.Arn --output text"
  type        = string
  default     = ""
}

variable "enable_cluster_creator_admin_permissions" {
  description = "Add an EKS access entry granting cluster-admin to the IAM principal that runs terraform apply, so kubectl works with the same credentials after update-kubeconfig. Leave true for the demo."
  type        = bool
  default     = true
}

variable "access_entries" {
  description = "Extra EKS access entries (for IAM principals that are not the cluster creator). Same shape as terraform-aws-modules/eks access_entries. Example: a role you use later for kubectl."
  type = map(object({
    kubernetes_groups = optional(list(string))
    principal_arn     = string
    type              = optional(string, "STANDARD")
    user_name         = optional(string)
    tags              = optional(map(string), {})
    policy_associations = optional(map(object({
      policy_arn = string
      access_scope = object({
        namespaces = optional(list(string))
        type       = string
      })
    })), {})
  }))
  default = {}
}

variable "tags" {
  description = "Extra tags merged into every AWS resource."
  type        = map(string)
  default     = {}
}

variable "keep_builtin_general_pool" {
  description = "Keep the EKS Auto Mode built-in general-purpose NodePool (c6a/m/r, many nodes). Default false: workloads run on our nodepool demo (m5a.large x2, nodepools.tf) plus the gVisor pool sre-day. Set true to roll back."
  type        = bool
  default     = false
}
