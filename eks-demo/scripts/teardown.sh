#!/usr/bin/env bash
# Destroy order that avoids leftover ALBs/ENIs/EBS blocking VPC delete.
# THIS DELETES AWS RESOURCES AND STOPS BILLING. Run only with Gabs's OK.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

CLUSTER="${CLUSTER_NAME:-sre-day-kagent}"
REGION="${AWS_REGION:-${AWS_DEFAULT_REGION:-us-east-1}}"
CONTEXT="${KUBE_CONTEXT_ALIAS:-sre-day}"

echo "This will terraform destroy the EKS demo and stop most hourly charges."
echo "It does NOT destroy the bootstrap state bucket (prevent_destroy). Destroy eks-demo first."
echo "Cluster: $CLUSTER  region: $REGION  kube context alias: $CONTEXT"
echo "Type 'destroy' to continue."
read -r ans
[ "$ans" = "destroy" ] || { echo "aborted"; exit 1; }

KUBECTL=(kubectl --context "$CONTEXT")
HELM_CTX=(--kube-context "$CONTEXT")

if aws eks update-kubeconfig --name "$CLUSTER" --region "$REGION" --alias "$CONTEXT"; then
  echo "deleting Ingress objects so Auto Mode can drop the ALB first..."
  "${KUBECTL[@]}" delete ingress -A -l app.kubernetes.io/managed-by=Helm --wait=false || true
  "${KUBECTL[@]}" delete ingress kagent grafana langfuse -n kagent --ignore-not-found || true
  "${KUBECTL[@]}" delete ingress kagent grafana langfuse -n observability --ignore-not-found || true
  "${KUBECTL[@]}" delete ingress kagent grafana langfuse -n langfuse --ignore-not-found || true

  echo "deleting PVCs so Auto Mode/EBS volumes are released..."
  "${KUBECTL[@]}" delete pvc -A --all --wait=true --timeout=300s || true

  echo "waiting for k8s-* ALBs to go away (up to ~10 minutes)..."
  for i in $(seq 1 40); do
    n=$(aws elbv2 describe-load-balancers --region "$REGION" \
      --query "length(LoadBalancers[?contains(LoadBalancerName, 'k8s-')])" \
      --output text 2>/dev/null || echo "0")
    if [ "$n" = "0" ] || [ "$n" = "None" ]; then
      echo "no k8s-* ALBs left"
      break
    fi
    echo "  still $n load balancer(s), retry $i/40"
    sleep 15
  done

  # kagent CLI install is outside Terraform; drop it so the namespace/finalizers
  # do not hang the cluster delete.
  if command -v helm >/dev/null; then
    helm uninstall kagent -n kagent "${HELM_CTX[@]}" --ignore-not-found || true
    helm uninstall substrate -n ate-system "${HELM_CTX[@]}" --ignore-not-found || true
    helm uninstall substrate-atelet -n ate-system "${HELM_CTX[@]}" --ignore-not-found || true
    helm uninstall substrate-podcert -n podcertificate-controller-system "${HELM_CTX[@]}" --ignore-not-found || true
    helm uninstall kagent-crds -n kagent "${HELM_CTX[@]}" --ignore-not-found || true
    helm uninstall substrate-crds -n ate-system "${HELM_CTX[@]}" --ignore-not-found || true
  fi
else
  echo "could not set kube context $CONTEXT for $CLUSTER (cluster already gone?). Skipping kubectl/helm; continuing to terraform destroy."
fi

terraform destroy -auto-approve

echo "spot-check leftovers in the region ($CLUSTER / $REGION):"
echo "  aws eks list-clusters --region $REGION"
echo "  aws elbv2 describe-load-balancers --region $REGION"
echo "  aws ec2 describe-nat-gateways --filter Name=state,Values=available,pending,deleting --region $REGION"
echo "  aws ec2 describe-volumes --region $REGION --filters Name=tag:eks:eks-cluster-name,Values=$CLUSTER"
echo "  aws s3 ls | grep ${CLUSTER}-langfuse || true"
echo "SSM parameters ${SSM_PREFIX:-/sre-day/kagent}/* are NOT deleted (you created them with put-secrets.sh)."
echo "State bucket sre-day-2026-tfstate-216287962757 (bootstrap/) is NOT deleted. Keep it unless you explicitly remove prevent_destroy and destroy that stack last."
