# Load Balancer Module Variables

variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "project_prefix" {
  description = "Prefix for resource names"
  type        = string
  default     = "ez-vpn"
}

variable "domain" {
  description = "Domain name for the load balancer (e.g., vpn.wagnersilva.eu)"
  type        = string
}

variable "region" {
  description = "GCP region for the load balancer (should be close to most users)"
  type        = string
  default     = "europe-north1"
}

variable "zone" {
  description = "GCP zone for the load balancer"
  type        = string
  default     = "europe-north1-a"
}

variable "machine_type" {
  description = "Machine type for load balancer VM"
  type        = string
  default     = "e2-micro"  # Cost-effective for load balancer
}

variable "disk_size_gb" {
  description = "Boot disk size in GB"
  type        = number
  default     = 10
}

variable "network_tags" {
  description = "Network tags for the load balancer instance"
  type        = list(string)
  default     = ["load-balancer", "http-server", "https-server"]
}
