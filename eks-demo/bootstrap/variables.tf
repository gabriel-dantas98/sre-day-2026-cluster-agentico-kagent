variable "region" {
  description = "Region for the Terraform state bucket. Keep in sync with eks-demo (us-east-1)."
  type        = string
  default     = "us-east-1"
}

variable "aws_profile" {
  description = "Optional AWS CLI profile. Empty uses the default credential chain."
  type        = string
  default     = ""
}

variable "bucket_name" {
  description = "Globally unique S3 bucket name for Terraform state. Must match eks-demo/backend.tf."
  type        = string
  default     = "sre-day-2026-tfstate-216287962757"
}

variable "noncurrent_version_expiration_days" {
  description = "Expire noncurrent object versions after this many days (state history retention)."
  type        = number
  default     = 90
}
