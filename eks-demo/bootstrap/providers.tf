provider "aws" {
  region  = var.region
  profile = var.aws_profile == "" ? null : var.aws_profile

  default_tags {
    tags = {
      Project   = "sre-day-2026"
      Talk      = "kagent"
      ManagedBy = "terraform"
      Purpose   = "terraform-state"
    }
  }
}

data "aws_caller_identity" "current" {}

check "expected_account" {
  assert {
    condition     = var.expected_account_id == "" || data.aws_caller_identity.current.account_id == var.expected_account_id
    error_message = "Caller account does not match expected_account_id. Set it in terraform.tfvars (example: 123456789012) or leave it empty to skip."
  }
}
