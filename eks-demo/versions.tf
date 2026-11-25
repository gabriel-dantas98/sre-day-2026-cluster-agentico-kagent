# Versions pinned on 2026-11-24 (America/Sao_Paulo), updated 2026-11-25 for remote state.
# Sources: Terraform Registry, Artifact Hub, kagent.dev, langfuse-k8s README, AWS docs.
# required_version floor is 1.10 (S3 use_lockfile). Gabs's Mac: Terraform 1.16.0.
# Provider versions are further pinned by .terraform.lock.hcl — commit it; only
# run `terraform init -upgrade` on purpose.

terraform {
  required_version = ">= 1.10.0, < 2.0.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.59"
    }
    helm = {
      source  = "hashicorp/helm"
      version = "~> 3.3"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 3.5"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.7"
    }
    time = {
      source  = "hashicorp/time"
      version = "~> 0.13"
    }
  }
}
