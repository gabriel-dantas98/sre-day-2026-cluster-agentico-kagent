resource "aws_acm_certificate" "demo" {
  count = local.enable_dns ? 1 : 0

  domain_name               = var.domain_name
  subject_alternative_names = ["*.${var.domain_name}"]
  validation_method         = "DNS"

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_route53_record" "acm_validation" {
  for_each = local.enable_dns ? {
    for dvo in aws_acm_certificate.demo[0].domain_validation_options : dvo.domain_name => {
      name   = dvo.resource_record_name
      record = dvo.resource_record_value
      type   = dvo.resource_record_type
    }
  } : {}

  allow_overwrite = true
  zone_id         = data.aws_route53_zone.this[0].zone_id
  name            = each.value.name
  type            = each.value.type
  ttl             = 60
  records         = [each.value.record]
}

resource "aws_acm_certificate_validation" "demo" {
  count = local.enable_dns ? 1 : 0

  certificate_arn         = aws_acm_certificate.demo[0].arn
  validation_record_fqdns = [for r in aws_route53_record.acm_validation : r.fqdn]

  # Fail fast if the subzone is not delegated yet (default provider timeout is 75m).
  timeouts {
    create = "10m"
  }
}
