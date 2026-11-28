# Langfuse headless initialization (as code, sem passo manual na UI).
# https://langfuse.com/self-hosting/administration/headless-initialization
# Gera org/projeto/chaves/usuário inicial, grava no SSM (SecureString) e num Secret k8s
# usado pelo helm (additionalEnvFrom) e pelo otel-collector (Secret langfuse-otel).
# Os valores vivem só no state (gitignored/S3 criptografado), no SSM e no cluster.

locals {
  langfuse_ssm_prefix = "${trimsuffix(var.ssm_parameter_prefix, "/")}/langfuse"
  langfuse_init = {
    org_id       = "sre-day"
    org_name     = "SRE Day"
    project_id   = "sre-day-kagent"
    project_name = "kagent"
    user_name    = "SRE Day"
  }
}

variable "langfuse_init_user_email" {
  description = "E-mail do usuário inicial (admin) do Langfuse, criado pelo headless init."
  type        = string
  default     = "sre-day@gdantas.com.br"
}

resource "random_uuid" "langfuse_public_key" {}
resource "random_uuid" "langfuse_secret_key" {}

resource "random_password" "langfuse_init_user" {
  length  = 24
  special = false
}

locals {
  langfuse_public_key = "pk-lf-${random_uuid.langfuse_public_key.result}"
  langfuse_secret_key = "sk-lf-${random_uuid.langfuse_secret_key.result}"
}

resource "aws_ssm_parameter" "langfuse" {
  for_each = {
    "public-key"    = local.langfuse_public_key
    "secret-key"    = local.langfuse_secret_key
    "user-email"    = var.langfuse_init_user_email
    "user-password" = random_password.langfuse_init_user.result
  }

  name  = "${local.langfuse_ssm_prefix}/${each.key}"
  type  = "SecureString"
  value = each.value
  tags  = { project = "sre-day-2026" }
}

resource "kubernetes_secret_v1" "langfuse_init" {
  count = var.enable_helm_apps ? 1 : 0

  metadata {
    name      = "langfuse-init"
    namespace = local.namespaces.langfuse
  }

  data = {
    LANGFUSE_INIT_ORG_ID             = local.langfuse_init.org_id
    LANGFUSE_INIT_ORG_NAME           = local.langfuse_init.org_name
    LANGFUSE_INIT_PROJECT_ID         = local.langfuse_init.project_id
    LANGFUSE_INIT_PROJECT_NAME       = local.langfuse_init.project_name
    LANGFUSE_INIT_PROJECT_PUBLIC_KEY = local.langfuse_public_key
    LANGFUSE_INIT_PROJECT_SECRET_KEY = local.langfuse_secret_key
    LANGFUSE_INIT_USER_EMAIL         = var.langfuse_init_user_email
    LANGFUSE_INIT_USER_NAME          = local.langfuse_init.user_name
    LANGFUSE_INIT_USER_PASSWORD      = random_password.langfuse_init_user.result
  }

  depends_on = [kubernetes_namespace_v1.apps]
}

# Header Basic do otel-collector (extraEnvsFrom em values/otel-collector.yaml.tftpl).
# Antes era um Secret vazio no chart platform-extras + scripts/configure-langfuse-otel.sh.
resource "kubernetes_secret_v1" "langfuse_otel" {
  count = var.enable_helm_apps ? 1 : 0

  metadata {
    name      = "langfuse-otel"
    namespace = local.namespaces.observability
  }

  data = {
    LANGFUSE_OTEL_BASIC = base64encode("${local.langfuse_public_key}:${local.langfuse_secret_key}")
  }

  depends_on = [kubernetes_namespace_v1.apps]
}
