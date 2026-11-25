resource "kubernetes_namespace_v1" "apps" {
  for_each = var.enable_helm_apps ? local.namespaces : {}

  metadata {
    name = each.value
    labels = merge(
      {
        "app.kubernetes.io/part-of" = "sre-day-2026"
      },
      each.key == "kagent" ? { "ate.dev/api-access" = "true" } : {},
    )
  }

  depends_on = [module.eks]
}
