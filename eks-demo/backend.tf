# Remote state in the bucket created by ./bootstrap (local state there).
# The bucket name carries the account id, so it stays out of git:
#   cp backend.hcl.example backend.hcl
#   terraform init -backend-config=backend.hcl
# `terraform init -backend=false` is enough for validate-only / first plans.
# S3 native locking (Terraform 1.10+): no DynamoDB table.
terraform {
  backend "s3" {
    key          = "eks-demo/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}
