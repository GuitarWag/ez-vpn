# Development Environment Variables

variable "project_id" {
  description = "GCP project ID"
  type        = string
  default     = "wagnersilva-eu"
}

variable "default_region" {
  description = "Default GCP region"
  type        = string
  default     = "southamerica-east1"
}

variable "project_prefix" {
  description = "Prefix for resource names (must match backend config)"
  type        = string
  default     = "wagnersilva-eu"
}

# Load Balancer Configuration
variable "load_balancer_domain" {
  description = "Domain name for the load balancer"
  type        = string
  default     = "vpn.wagnersilva.eu"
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
