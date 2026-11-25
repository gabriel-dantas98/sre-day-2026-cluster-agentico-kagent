provider "aws" {
  region  = var.region
  profile = var.aws_profile == "" ? null : var.aws_profile

  default_tags {
    tags = local.tags
  }
}

# Helm/Kubernetes talk to the cluster after it exists. On a brand-new
# workspace the first apply may need a targeted pass (see README).
provider "helm" {
  kubernetes = {
    host                   = try(module.eks.cluster_endpoint, "")
    cluster_ca_certificate = try(base64decode(module.eks.cluster_certificate_authority_data), "")

    exec = {
      api_version = "client.authentication.k8s.io/v1beta1"
      command     = "aws"
      args = compact([
        "eks", "get-token",
        "--cluster-name", try(module.eks.cluster_name, var.cluster_name),
        "--region", var.region,
        var.aws_profile == "" ? "" : "--profile",
        var.aws_profile == "" ? "" : var.aws_profile,
      ])
    }
  }
}

provider "kubernetes" {
  host                   = try(module.eks.cluster_endpoint, "")
  cluster_ca_certificate = try(base64decode(module.eks.cluster_certificate_authority_data), "")

  exec {
    api_version = "client.authentication.k8s.io/v1beta1"
    command     = "aws"
    args = compact([
      "eks", "get-token",
      "--cluster-name", try(module.eks.cluster_name, var.cluster_name),
      "--region", var.region,
      var.aws_profile == "" ? "" : "--profile",
      var.aws_profile == "" ? "" : var.aws_profile,
    ])
  }
}
