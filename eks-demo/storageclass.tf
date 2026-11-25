# EKS Auto Mode does not create a default StorageClass. PVCs (Prometheus,
# Langfuse Postgres/ClickHouse/Valkey) stay Pending without one.
# https://docs.aws.amazon.com/eks/latest/userguide/create-storage-class.html
resource "kubernetes_storage_class_v1" "auto_ebs" {
  count = var.enable_helm_apps ? 1 : 0

  metadata {
    name = "auto-ebs-sc"
    annotations = {
      "storageclass.kubernetes.io/is-default-class" = "true"
    }
  }

  storage_provisioner = "ebs.csi.eks.amazonaws.com"
  volume_binding_mode = "WaitForFirstConsumer"
  reclaim_policy      = "Delete"
  parameters = {
    type      = "gp3"
    encrypted = "true"
  }

  depends_on = [module.eks]
}
