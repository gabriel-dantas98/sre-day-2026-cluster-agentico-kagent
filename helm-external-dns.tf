resource "helm_release" "external_dns" {
  count = var.enable_helm_apps && local.enable_dns ? 1 : 0

  name             = "external-dns"
  namespace        = local.namespaces.external_dns
  create_namespace = false
  repository       = "https://kubernetes-sigs.github.io/external-dns/"
  chart            = "external-dns"
  version          = local.versions.external_dns
  timeout          = 600
  wait             = true

  values = [
    templatefile("${path.module}/values/external-dns.yaml.tftpl", {
      domain    = var.domain_name
      txt_owner = var.cluster_name
      region    = var.region
      zone_id   = data.aws_route53_zone.this[0].zone_id
    })
  ]

  depends_on = [
    kubernetes_namespace_v1.apps,
    module.external_dns_pod_identity,
  ]
}
