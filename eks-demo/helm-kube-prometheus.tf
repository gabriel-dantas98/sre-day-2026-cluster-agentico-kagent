resource "helm_release" "kube_prometheus_stack" {
  count = var.enable_helm_apps ? 1 : 0

  name             = "kube-prometheus-stack"
  namespace        = local.namespaces.observability
  create_namespace = false
  repository       = "https://prometheus-community.github.io/helm-charts"
  chart            = "kube-prometheus-stack"
  version          = local.versions.kube_prometheus_stack
  timeout          = 900
  wait             = true

  values = [file("${path.module}/values/kube-prometheus-stack.yaml")]

  depends_on = [
    kubernetes_namespace_v1.apps,
    kubernetes_storage_class_v1.auto_ebs,
  ]
}

resource "helm_release" "tempo" {
  count = var.enable_helm_apps && var.enable_tempo ? 1 : 0

  name             = "tempo"
  namespace        = local.namespaces.observability
  create_namespace = false
  repository       = "https://grafana.github.io/helm-charts"
  chart            = "tempo"
  version          = local.versions.grafana_tempo
  timeout          = 600
  wait             = true

  set = [
    {
      name  = "service.type"
      value = "ClusterIP"
    }
  ]

  depends_on = [
    kubernetes_namespace_v1.apps,
    kubernetes_storage_class_v1.auto_ebs,
  ]
}
