# Pattern based on the official terraform-aws-modules EKS Auto Mode example
# and the AWS "Set up Amazon EKS cluster ... using Terraform" auto-mode walkthrough:
# https://docs.aws.amazon.com/eks/latest/userguide/ml-cluster-setup-tf.html
# https://registry.terraform.io/modules/terraform-aws-modules/eks/aws/21.30.2/examples/eks-auto-mode

module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "21.30.2"

  name               = var.cluster_name
  kubernetes_version = var.kubernetes_version

  endpoint_public_access                   = true
  endpoint_public_access_cidrs             = var.endpoint_public_access_cidrs
  enable_cluster_creator_admin_permissions = var.enable_cluster_creator_admin_permissions
  access_entries                           = var.access_entries

  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets

  compute_config = {
    enabled    = true
    # The managed "general-purpose" pool stacks c6a.large (4 GiB) nodes; it is
    # replaced by our own pool "demo" (nodepools.tf, m5a.large). Flip
    # keep_builtin_general_pool to true to bring it back (rollback).
    node_pools = var.keep_builtin_general_pool ? ["system", "general-purpose"] : ["system"]
  }

  # Auto Mode Bottlerocket sets user.max_user_namespaces=0. kagent gVisor
  # needs it > 0 (otherwise runsc fails with ENOSPC). The module does not
  # expose NodeClass advancedCompute; scripts/enable-userns.sh patches the
  # default NodeClass after the cluster is up. See install-kagent.sh.

  # Auto Mode already ships the Pod Identity agent, networking, storage and
  # load balancing — do not install the eks-pod-identity-agent add-on.
  # https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html

  tags = local.tags
}
