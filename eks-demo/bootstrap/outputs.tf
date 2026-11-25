output "state_bucket_name" {
  description = "S3 bucket for the eks-demo remote state. Must match ../backend.tf."
  value       = aws_s3_bucket.tfstate.bucket
}

output "state_bucket_region" {
  description = "Region of the state bucket."
  value       = var.region
}

output "eks_demo_backend" {
  description = "Backend settings already written in ../backend.tf."
  value = {
    bucket       = aws_s3_bucket.tfstate.bucket
    key          = "eks-demo/terraform.tfstate"
    region       = var.region
    encrypt      = true
    use_lockfile = true
  }
}

output "next_steps" {
  value = "After this apply (only with Gabs's OK): cd .. && terraform init  # migrates/uses s3://.../eks-demo/terraform.tfstate with use_lockfile. Do not terraform destroy this stack while eks-demo still exists. The bucket has prevent_destroy."
}
