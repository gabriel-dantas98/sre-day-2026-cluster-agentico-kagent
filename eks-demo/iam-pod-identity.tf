# EKS Pod Identity (not IRSA) for add-ons.
# https://registry.terraform.io/modules/terraform-aws-modules/eks-pod-identity/aws/2.11.0
# External Secrets + Pod Identity: omit the auth block on ClusterSecretStore.
# https://external-secrets.io/v2.15.0/provider/aws-access/


module "external_secrets_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.11.0"

  name = "${var.cluster_name}-external-secrets"

  attach_external_secrets_policy = true
  # Fetch only /sre-day/kagent/* (ARN omits the leading slash after "parameter").
  external_secrets_ssm_parameter_arns = [
    "arn:aws:ssm:${var.region}:${data.aws_caller_identity.current.account_id}:parameter${trimsuffix(var.ssm_parameter_prefix, "/")}/kagent/*"
  ]
  # Avoid data.aws_kms_alias.ssm: the alias is created only after the first
  # SecureString in the account/region, so a first plan would fail with NotFound.
  # Default: Decrypt on keys in this account/region. Pin var.ssm_kms_key_arn after put-secrets.sh.
  external_secrets_kms_key_arns = local.ssm_kms_key_arns

  associations = {
    this = {
      cluster_name    = module.eks.cluster_name
      namespace       = local.namespaces.external_secrets
      service_account = "external-secrets"
    }
  }

  tags = local.tags
}

module "external_dns_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.11.0"

  count = local.enable_dns ? 1 : 0

  name = "${var.cluster_name}-external-dns"

  attach_external_dns_policy    = true
  external_dns_hosted_zone_arns = [data.aws_route53_zone.this[0].arn]

  associations = {
    this = {
      cluster_name    = module.eks.cluster_name
      namespace       = local.namespaces.external_dns
      service_account = "external-dns"
    }
  }

  tags = local.tags
}

module "langfuse_pod_identity" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "2.11.0"

  name = "${var.cluster_name}-langfuse"

  attach_custom_policy = true
  policy_statements = [
    {
      sid = "LangfuseS3"
      actions = [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject",
        "s3:ListBucket",
        "s3:AbortMultipartUpload",
        "s3:ListBucketMultipartUploads",
      ]
      resources = [
        aws_s3_bucket.langfuse.arn,
        "${aws_s3_bucket.langfuse.arn}/*",
      ]
    }
  ]

  associations = {
    this = {
      cluster_name    = module.eks.cluster_name
      namespace       = local.namespaces.langfuse
      service_account = "langfuse"
    }
  }

  tags = local.tags
}
