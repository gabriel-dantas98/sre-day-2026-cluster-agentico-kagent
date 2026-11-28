#!/usr/bin/env bash
# After the first Langfuse login, create a project, copy the public and secret
# API keys, and pass them here. This writes a Kubernetes Secret used by the
# OTel collector. Keys are not printed.
# Fallback manual. O caminho preferido agora é o init headless em
# eks-demo/langfuse-init.tf (chaves no SSM, Secret do otel gerado pelo Terraform).
# Use este script só se precisar rotacionar as chaves do collector sem apply.

set -euo pipefail

NS="${OBSERVABILITY_NS:-observability}"

if [ -z "${LANGFUSE_PUBLIC_KEY:-}" ] || [ -z "${LANGFUSE_SECRET_KEY:-}" ]; then
  echo "usage: LANGFUSE_PUBLIC_KEY=pk-... LANGFUSE_SECRET_KEY=sk-... $0" >&2
  echo "do not paste the keys into terraform files or into chat." >&2
  exit 1
fi

BASIC="$(printf '%s:%s' "$LANGFUSE_PUBLIC_KEY" "$LANGFUSE_SECRET_KEY" | base64 -w0 2>/dev/null || printf '%s:%s' "$LANGFUSE_PUBLIC_KEY" "$LANGFUSE_SECRET_KEY" | base64 | tr -d '\n')"

kubectl create secret generic langfuse-otel -n "$NS" \
  --from-literal=LANGFUSE_OTEL_BASIC="$BASIC" \
  --dry-run=client -o yaml | kubectl apply -f -

kubectl rollout restart deployment/otel-collector -n "$NS" || true
echo "updated ${NS}/langfuse-otel and restarted the collector (value not printed)."
