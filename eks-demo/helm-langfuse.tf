resource "random_password" "langfuse_salt" {
  length  = 32
  special = false
}

resource "random_password" "langfuse_nextauth" {
  length  = 32
  special = false
}

resource "random_password" "langfuse_postgres" {
  length  = 24
  special = false
}

resource "random_password" "langfuse_redis" {
  length  = 24
  special = false
}

resource "random_password" "langfuse_clickhouse" {
  length  = 24
  special = false
}

# Passwords live in Terraform state only (gitignored). They are not written
# to source files or to chat. Rotate by tainting the random_password resources.
resource "helm_release" "langfuse" {
  count = var.enable_helm_apps ? 1 : 0

  name             = "langfuse"
  namespace        = local.namespaces.langfuse
  create_namespace = false
  chart            = "oci://ghcr.io/langfuse/langfuse-k8s/charts/langfuse"
  version          = local.versions.langfuse
  timeout          = 1200
  wait             = false # web/worker restart while ClickHouse comes up

  values = [
    templatefile("${path.module}/values/langfuse.yaml.tftpl", {
      nextauth_url = local.enable_dns ? "https://${local.hosts.langfuse}" : "http://langfuse-web.${local.namespaces.langfuse}.svc.cluster.local:3000"
      s3_bucket    = aws_s3_bucket.langfuse.bucket
      s3_region    = var.region
      s3_endpoint  = "https://s3.${var.region}.amazonaws.com"
    })
  ]

  set_sensitive = [
    {
      name  = "langfuse.salt.value"
      value = random_password.langfuse_salt.result
    },
    {
      name  = "langfuse.nextauth.secret.value"
      value = random_password.langfuse_nextauth.result
    },
    {
      name  = "postgresql.auth.password"
      value = random_password.langfuse_postgres.result
    },
    {
      name  = "redis.auth.password"
      value = random_password.langfuse_redis.result
    },
    {
      name  = "clickhouse.auth.password"
      value = random_password.langfuse_clickhouse.result
    },
  ]

  depends_on = [
    time_sleep.wait_clickhouse_crds,
    kubernetes_namespace_v1.apps,
    kubernetes_secret_v1.langfuse_init,
    module.langfuse_pod_identity,
    aws_s3_bucket.langfuse,
    kubernetes_storage_class_v1.auto_ebs,
  ]
}
