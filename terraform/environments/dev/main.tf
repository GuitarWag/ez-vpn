# EZ-VPN Development Environment
# Deploys networking infrastructure for VPN provisioning

terraform {
  required_version = ">= 1.5"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

# Configure the Google Cloud Provider
provider "google" {
  project = var.project_id
  region  = var.default_region
}

# Deploy firewall rules for default VPC (cost-optimized approach)
# Uses existing default VPC with auto-created subnets - no custom VPC/NAT needed
module "networking" {
  source = "../../modules/networking"

  project_id     = var.project_id
  project_prefix = var.project_prefix
}

# Deploy load balancer VM with Caddy + CrowdSec
# Manual setup required: SSH into VM and run setup.sh after deployment
module "load_balancer" {
  source = "../../modules/load-balancer"

  project_id     = var.project_id
  project_prefix = var.project_prefix
  domain         = var.load_balancer_domain
  region         = var.load_balancer_region
  zone           = var.load_balancer_zone
}

# Deploy cleanup Cloud Function
# Runs hourly to delete expired VPN instances
module "cleanup_function" {
  source = "../../modules/cleanup-function"

  project_id           = var.project_id
  project_prefix       = var.project_prefix
  region               = var.default_region
  environment          = "production"
  firestore_database   = "wagnersilva-eu"
  firestore_collection = "vpn_instances"
  cleanup_schedule     = "0 * * * *" # Every hour
}
