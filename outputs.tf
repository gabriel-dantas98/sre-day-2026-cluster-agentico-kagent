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
  description = "Command to point kubectl at this cluster."
  value       = "aws eks update-kubeconfig --name ${module.eks.cluster_name} --region ${var.region}${var.aws_profile == "" ? "" : " --profile ${var.aws_profile}"}"
}

output "langfuse_s3_bucket" {
  value = aws_s3_bucket.langfuse.bucket
}

output "openai_secretsmanager_secret_name" {
  description = "Create this secret (JSON key OPENAI_API_KEY) in Secrets Manager before kagent will start."
  value       = var.openai_secretsmanager_secret_name
}

output "hosts" {
  value = local.enable_dns ? local.hosts : tomap({ alb = "no domain configured; use the ALB hostname from the Ingress status" })
}

output "acm_certificate_arn" {
  value = try(aws_acm_certificate.demo[0].arn, null)
}

output "next_steps" {
  value = <<-EOT
    1. aws eks update-kubeconfig --name ${module.eks.cluster_name} --region ${var.region}
    2. Create Secrets Manager secret ${var.openai_secretsmanager_secret_name} as JSON {"OPENAI_API_KEY":"..."} if it does not exist.
    3. ./scripts/install-kagent.sh
    4. After first Langfuse login, ./scripts/configure-langfuse-otel.sh
    5. When the talk is done, ./scripts/teardown.sh
  EOT
}
