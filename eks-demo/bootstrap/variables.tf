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
  description = "Globally unique S3 bucket name for Terraform state. Must match the bucket in eks-demo/backend.hcl. Example: sre-day-2026-tfstate-123456789012."
  type        = string
  default     = "sre-day-2026-tfstate-123456789012"
}

variable "expected_account_id" {
  description = "If set, plan fails when the caller is a different account. 12 digits. Example: 123456789012. Empty skips the check."
  type        = string
  default     = ""

  validation {
    condition     = var.expected_account_id == "" || can(regex("^[0-9]{12}$", var.expected_account_id))
    error_message = "expected_account_id must be 12 digits or empty."
  }
}

variable "noncurrent_version_expiration_days" {
  description = "Expire noncurrent object versions after this many days (state history retention)."
  type        = number
  default     = 90
}
