# Remote state in the bucket created by ./bootstrap (local state there).
# Init of this stack needs that bucket to already exist, or use
# `terraform init -backend=false` for validate-only / first plans.
# S3 native locking (Terraform 1.10+): no DynamoDB table.
terraform {
  backend "s3" {
    bucket       = "sre-day-2026-tfstate-216287962757"
    key          = "eks-demo/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}
