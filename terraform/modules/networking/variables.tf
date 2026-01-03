# Networking Module Variables

variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "project_prefix" {
  description = "Prefix for resource names (used for firewall rules)"
  type        = string
  default     = "ez-vpn"
}

# Note: regions variable no longer needed
# Default VPC has auto-created subnets in all GCP regions
# No custom CIDR ranges required
