# Local chart: IngressClass (EKS Auto Mode ALB), Ingresses, ClusterSecretStore
# (SSM Parameter Store) and ExternalSecrets for the kagent keys (names only, no values).
resource "helm_release" "platform_extras" {
  count = var.enable_helm_apps ? 1 : 0

  name             = "platform-extras"
  namespace        = local.namespaces.observability
  create_namespace = false
  chart            = "${path.module}/charts/platform-extras"
  timeout          = 300
  wait             = false

  values = [
    yamlencode({
      domain             = var.domain_name
      enableDNS          = local.enable_dns
      acmCertificateArn  = try(aws_acm_certificate_validation.demo[0].certificate_arn, "")
      allowedCidrs       = var.allowed_cidrs
      region             = var.region
      openaiParameter    = var.openai_ssm_parameter
      anthropicParameter = var.anthropic_ssm_parameter
      kagent = {
        namespace   = local.namespaces.kagent
        secretName  = local.kagent_openai_secret_name
        secretKey   = local.kagent_openai_secret_key
        serviceName = "kagent-ui"
        servicePort = 8080
        host        = try(local.hosts.kagent, "")
      }
      grafana = {
        namespace   = local.namespaces.observability
        serviceName = "kube-prometheus-stack-grafana"
        servicePort = 80
        host        = try(local.hosts.grafana, "")
      }
      langfuse = {
        namespace   = local.namespaces.langfuse
        serviceName = "langfuse-web"
        servicePort = 3000
        host        = try(local.hosts.langfuse, "")
      }
    })
  ]

  depends_on = [
    time_sleep.wait_eso_crds,
    helm_release.kube_prometheus_stack,
    helm_release.external_dns,
    kubernetes_namespace_v1.apps,
  ]
}
