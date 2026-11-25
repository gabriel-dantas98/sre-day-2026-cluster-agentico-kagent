#!/usr/bin/env bash
# Destroy order that avoids leftover ALBs/ENIs blocking VPC delete.
# THIS DELETES AWS RESOURCES AND STOPS BILLING. Run only with Gabs's OK.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "This will terraform destroy the EKS demo and stop most hourly charges."
echo "It does NOT destroy the bootstrap state bucket (prevent_destroy). Destroy eks-demo first."
echo "Type 'destroy' to continue."
read -r ans
[ "$ans" = "destroy" ] || { echo "aborted"; exit 1; }

if kubectl get ingress -A >/dev/null 2>&1; then
  echo "deleting Ingress objects so Auto Mode can drop the ALB first..."
  kubectl delete ingress -A -l app.kubernetes.io/managed-by=Helm --wait=false || true
  kubectl delete ingress kagent grafana langfuse -n kagent --ignore-not-found || true
  kubectl delete ingress kagent grafana langfuse -n observability --ignore-not-found || true
  kubectl delete ingress kagent grafana langfuse -n langfuse --ignore-not-found || true
  echo "waiting ~2 minutes for the ALB to go away..."
  sleep 120
fi

# kagent CLI install is outside Terraform; drop it so the namespace/finalizers
# do not hang the cluster delete.
if command -v helm >/dev/null; then
  helm uninstall kagent -n kagent --ignore-not-found || true
  helm uninstall substrate -n ate-system --ignore-not-found || true
  helm uninstall substrate-atelet -n ate-system --ignore-not-found || true
  helm uninstall substrate-podcert -n podcertificate-controller-system --ignore-not-found || true
  helm uninstall kagent-crds -n kagent --ignore-not-found || true
  helm uninstall substrate-crds -n ate-system --ignore-not-found || true
fi

terraform destroy -auto-approve

echo "spot-check leftovers in the region (cluster name from tfvars, default sre-day-kagent):"
echo "  aws eks list-clusters --region us-east-1"
echo "  aws elbv2 describe-load-balancers --region us-east-1"
echo "  aws ec2 describe-nat-gateways --filter Name=state,Values=available,pending,deleting --region us-east-1"
echo "  aws s3 ls | grep sre-day-kagent-langfuse || true"
echo "SSM parameters ${SSM_PREFIX:-/sre-day/kagent}/* are NOT deleted (you created them with put-secrets.sh)."
echo "State bucket sre-day-2026-tfstate-216287962757 (bootstrap/) is NOT deleted. Keep it unless you explicitly remove prevent_destroy and destroy that stack last."
