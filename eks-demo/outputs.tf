output "cluster_name" {
  value = module.eks.cluster_name
}

output "cluster_endpoint" {
  value = module.eks.cluster_endpoint
}

output "region" {
  value = var.region
}

output "configure_kubectl" {
  description = "Command to point kubectl at this cluster (alias sre-day). Same identity that applied Terraform is an admin via enable_cluster_creator_admin_permissions."
  value       = "aws eks update-kubeconfig --region ${var.region} --name ${module.eks.cluster_name} --alias sre-day${var.aws_profile == "" ? "" : " --profile ${var.aws_profile}"}"
}

output "langfuse_s3_bucket" {
  value = aws_s3_bucket.langfuse.bucket
}

output "openai_ssm_parameter" {
  description = "Create this SecureString with scripts/put-secrets.sh before kagent will start."
  value       = var.openai_ssm_parameter
}

output "anthropic_ssm_parameter" {
  description = "Optional Anthropic SecureString, also created by scripts/put-secrets.sh."
  value       = var.anthropic_ssm_parameter
}

output "hosts" {
  value = local.enable_dns ? local.hosts : tomap({ alb = "no domain configured; use the ALB hostname from the Ingress status" })
}

output "acm_certificate_arn" {
  value = try(aws_acm_certificate.demo[0].arn, null)
}

output "next_steps" {
  value = <<-EOT
    1. aws eks update-kubeconfig --region ${var.region} --name ${module.eks.cluster_name} --alias sre-day
    2. ./scripts/put-secrets.sh  # SSM SecureString /sre-day/kagent/openai (Anthropic optional)
    3. ./scripts/install-kagent.sh
    4. Langfuse: headless init no apply; login em SSM ${local.langfuse_ssm_prefix}/user-email e /user-password
    5. ./scripts/validate-cluster.sh  # read-only; see docs/VALIDATION.md
    6. When the talk is done, ./scripts/teardown.sh
  EOT
}
