# NodePool "demo": the general workload pool, pinned to m5a.large (2 vCPU / 8 GiB).
# Replaces the EKS-managed "general-purpose" pool (c6a.large, 4 GiB, up to many
# nodes) — see var.keep_builtin_general_pool in eks.tf. Uses the cluster's
# managed NodeClass "default" (do not patch it). The gVisor pool "sre-day" stays
# in manifests/nodeclass-userns.yaml (script-applied, 1x m5a.large).
#
# Two-step apply when migrating from the built-in pool (so pods have somewhere
# to land before the built-in pool disappears):
#   1) terraform apply -var keep_builtin_general_pool=true   # creates "demo"
#   2) terraform apply                                       # drops built-in pool
# Requires the cluster to exist (kubernetes_manifest reads the NodePool CRD at plan).
resource "kubernetes_manifest" "nodepool_demo" {
  count = var.enable_helm_apps ? 1 : 0

  manifest = {
    apiVersion = "karpenter.sh/v1"
    kind       = "NodePool"
    metadata = {
      name   = "demo"
      labels = { "app.kubernetes.io/part-of" = "sre-day-2026" }
    }
    spec = {
      weight = 50                             # tried before sre-day (weight 0): general pods prefer this pool for new nodes
      limits = { cpu = "4", memory = "16Gi" } # at most 2x m5a.large
      disruption = {
        consolidationPolicy = "WhenEmpty"
        consolidateAfter    = "5m"
        budgets             = [{ nodes = "1" }]
      }
      template = {
        spec = {
          nodeClassRef = {
            group = "eks.amazonaws.com"
            kind  = "NodeClass"
            name  = "default"
          }
          expireAfter            = "336h"
          terminationGracePeriod = "15m"
          requirements = [
            { key = "karpenter.sh/capacity-type", operator = "In", values = ["on-demand"] },
            { key = "eks.amazonaws.com/instance-family", operator = "In", values = ["m5a"] },
            { key = "eks.amazonaws.com/instance-size", operator = "In", values = ["large"] },
            { key = "kubernetes.io/arch", operator = "In", values = ["amd64"] },
            { key = "kubernetes.io/os", operator = "In", values = ["linux"] },
          ]
        }
      }
    }
  }

  depends_on = [module.eks]
}
