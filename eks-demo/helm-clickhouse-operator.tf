# Version 0.0.8 is the pin published in the langfuse-k8s README (chart v2.x).
# https://github.com/langfuse/langfuse-k8s
resource "helm_release" "clickhouse_operator" {
  count = var.enable_helm_apps ? 1 : 0

  name             = "clickhouse-operator"
  namespace        = local.namespaces.clickhouse
  create_namespace = false
  chart            = "oci://ghcr.io/clickhouse/clickhouse-operator-helm"
  version          = local.versions.clickhouse_operator
  timeout          = 600
  wait             = true

  depends_on = [
    time_sleep.wait_cert_manager_crds,
    kubernetes_namespace_v1.apps,
    kubernetes_storage_class_v1.auto_ebs,
  ]
}

resource "time_sleep" "wait_clickhouse_crds" {
  count = var.enable_helm_apps ? 1 : 0

  create_duration = "30s"

  depends_on = [helm_release.clickhouse_operator]
}
