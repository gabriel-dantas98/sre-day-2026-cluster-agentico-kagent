resource "helm_release" "external_secrets" {
  count = var.enable_helm_apps ? 1 : 0

  name             = "external-secrets"
  namespace        = local.namespaces.external_secrets
  create_namespace = false
  repository       = "https://charts.external-secrets.io"
  chart            = "external-secrets"
  version          = local.versions.external_secrets
  timeout          = 600
  wait             = true

  values = [file("${path.module}/values/external-secrets.yaml")]

  depends_on = [
    kubernetes_namespace_v1.apps,
    module.external_secrets_pod_identity,
  ]
}

resource "time_sleep" "wait_eso_crds" {
  count = var.enable_helm_apps ? 1 : 0

  create_duration = "30s"

  depends_on = [helm_release.external_secrets]
}
