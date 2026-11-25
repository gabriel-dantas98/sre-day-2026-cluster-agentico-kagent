resource "helm_release" "cert_manager" {
  count = var.enable_helm_apps ? 1 : 0

  name             = "cert-manager"
  namespace        = local.namespaces.cert_manager
  create_namespace = false
  repository       = "https://charts.jetstack.io"
  chart            = "cert-manager"
  version          = local.versions.cert_manager
  timeout          = 600
  wait             = true

  set = [
    {
      name  = "crds.enabled"
      value = "true"
    }
  ]

  depends_on = [kubernetes_namespace_v1.apps]
}

resource "time_sleep" "wait_cert_manager_crds" {
  count = var.enable_helm_apps ? 1 : 0

  create_duration = "30s"

  depends_on = [helm_release.cert_manager]
}
