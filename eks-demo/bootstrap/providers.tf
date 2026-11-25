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
    condition     = data.aws_caller_identity.current.account_id == "216287962757"
    error_message = "backend.tf and the default bucket name assume account 216287962757. Update both if this is a different account."
  }
}
