#!/usr/bin/env bash
# Constrói e publica a imagem do MCP de runbooks (São Jerônimo) no ECR e aponta
# o Deployment para ela. Sem isso o deploy.yaml usa `sao-jeronimo-rag:demo`
# (imagem local que o EKS não consegue puxar) e o RemoteMCPServer
# `sao-jeronimo-runbooks` fica Accepted=False, com 0 tools (issue #6).
#
# Uso (precisa de docker + aws CLI + kubectl logados no cluster certo):
#   AWS_REGION=us-east-1 ./scripts/build-sao-jeronimo.sh
# O ID da conta vem do `aws sts get-caller-identity` em tempo de execução;
# nada de conta/registry fica gravado no repo.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REGION="${AWS_REGION:-us-east-1}"
REPO="${ECR_REPOSITORY:-sre-day-kagent/sao-jeronimo-rag}"
NS="${SAO_JERONIMO_NAMESPACE:-demo-sre}"
PLATFORM="${DOCKER_PLATFORM:-linux/amd64}"

ACCOUNT="$(aws sts get-caller-identity --query Account --output text)"
REGISTRY="${ACCOUNT}.dkr.ecr.${REGION}.amazonaws.com"

aws ecr describe-repositories --region "$REGION" --repository-names "$REPO" >/dev/null 2>&1 \
  || aws ecr create-repository --region "$REGION" --repository-name "$REPO" >/dev/null

aws ecr get-login-password --region "$REGION" | docker login --username AWS --password-stdin "$REGISTRY" >/dev/null

TAG="${IMAGE_TAG:-$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || date +%Y%m%d%H%M)}"
docker buildx build --platform "$PLATFORM" --push \
  -t "${REGISTRY}/${REPO}:${TAG}" "$ROOT/demo/08-sao-jeronimo/mcp-server"

DIGEST="$(aws ecr describe-images --region "$REGION" --repository-name "$REPO" \
  --image-ids imageTag="$TAG" --query 'imageDetails[0].imageDigest' --output text)"
IMAGE="${REGISTRY}/${REPO}@${DIGEST}"

kubectl -n "$NS" set image deploy/sao-jeronimo-rag mcp="$IMAGE"
kubectl -n "$NS" rollout status deploy/sao-jeronimo-rag --timeout=120s
echo "ok: sao-jeronimo-rag usando ${REPO}@${DIGEST}"
echo "confira: kubectl -n kagent get remotemcpserver sao-jeronimo-runbooks"
