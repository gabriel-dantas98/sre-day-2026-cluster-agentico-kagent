# State bucket stack. Uses a *local* backend on purpose: this is the
# chicken-and-egg step that creates the S3 bucket the platform stack uses.
# Terraform 1.10+ is required for S3 native state locking (use_lockfile).
# Pins: Gabs's Mac has Terraform 1.16.0; commit .terraform.lock.hcl after init.

terraform {
  required_version = ">= 1.10.0, < 2.0.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.59"
    }
  }

  backend "local" {
    path = "terraform.tfstate"
  }
}
