# Development Environment Variables
#
# IMPORTANT: Update these values for your own GCP project
# These are example values from the original deployment

variable "project_id" {
  description = "GCP project ID - Change this to your project ID"
  type        = string
  default     = "your-project-id"  # Example: "wagnersilva-eu"
}

variable "default_region" {
  description = "Default GCP region for resources"
  type        = string
  default     = "us-central1"  # Example: "southamerica-east1"
}

variable "project_prefix" {
  description = "Prefix for resource names (must match backend config)"
  type        = string
  default     = "ez-vpn"  # Example: "wagnersilva-eu"
}

# Load Balancer Configuration
variable "load_balancer_domain" {
  description = "Domain name for the load balancer - Change this to your domain"
  type        = string
  default     = "vpn.example.com"  # Example: "vpn.wagnersilva.eu"
}

variable "load_balancer_region" {
  description = "GCP region for the load balancer (choose region closest to most users)"
  type        = string
  default     = "europe-north1"  # Finland - good for European coverage
}

variable "load_balancer_zone" {
  description = "GCP zone for the load balancer"
  type        = string
  default     = "europe-north1-a"
}

# Note: regions variable removed - using default VPC with auto-created subnets
# VPN instances are created on-demand by the backend in user-selected regions
