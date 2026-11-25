resource "helm_release" "otel_operator" {
  count = var.enable_helm_apps ? 1 : 0

  name             = "opentelemetry-operator"
  namespace        = local.namespaces.observability
  create_namespace = false
  repository       = "https://open-telemetry.github.io/opentelemetry-helm-charts"
  chart            = "opentelemetry-operator"
  version          = local.versions.otel_operator
  timeout          = 600
  wait             = true

  set = [
    {
      # cert-manager is already installed for ClickHouse; let the operator use it.
      name  = "admissionWebhooks.certManager.enabled"
      value = "true"
    }
  ]

  depends_on = [
    time_sleep.wait_cert_manager_crds,
    kubernetes_namespace_v1.apps,
  ]
}

# Demo collector is the official chart (deployment mode) so Terraform does not
# need to plan OpenTelemetryCollector CRs before the operator CRDs exist.
# The operator is still installed so we can show CRs on the talk if useful.
resource "helm_release" "otel_collector" {
  count = var.enable_helm_apps ? 1 : 0

  name             = "otel-collector"
  namespace        = local.namespaces.observability
  create_namespace = false
  repository       = "https://open-telemetry.github.io/opentelemetry-helm-charts"
  chart            = "opentelemetry-collector"
  version          = local.versions.otel_collector
  timeout          = 600
  wait             = true

  values = [
    templatefile("${path.module}/values/otel-collector.yaml.tftpl", {
      enable_tempo   = var.enable_tempo
      tempo_endpoint = "tempo.${local.namespaces.observability}.svc.cluster.local:4317"
      langfuse_otlp  = "http://langfuse-web.${local.namespaces.langfuse}.svc.cluster.local:3000"
    })
  ]

  depends_on = [
    helm_release.otel_operator,
    helm_release.kube_prometheus_stack,
  ]
}
