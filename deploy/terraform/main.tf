# Installs the ECK operator on an existing EKS cluster and stores the Fleet
# enrollment secret used by the Elastic Agent DaemonSet.
terraform {
  required_providers {
    helm       = { source = "hashicorp/helm",       version = "~> 2.15" }
    kubernetes = { source = "hashicorp/kubernetes", version = "~> 2.32" }
  }
}

variable "kubeconfig_path" { type = string }
variable "fleet_url"       { type = string }
variable "fleet_enrollment_token" {
  type      = string
  sensitive = true
}

provider "kubernetes" { config_path = var.kubeconfig_path }
provider "helm" {
  kubernetes { config_path = var.kubeconfig_path }
}

resource "kubernetes_namespace" "observability" {
  metadata { name = "observability" }
}

resource "helm_release" "eck_operator" {
  name             = "elastic-operator"
  repository       = "https://helm.elastic.co"
  chart            = "eck-operator"
  namespace        = "elastic-system"
  create_namespace = true
}

resource "kubernetes_secret" "fleet_enrollment" {
  metadata {
    name      = "fleet-enrollment"
    namespace = kubernetes_namespace.observability.metadata[0].name
  }
  data = {
    url   = var.fleet_url
    token = var.fleet_enrollment_token
  }
}
