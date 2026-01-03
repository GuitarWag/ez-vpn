# Networking Module Outputs

output "network_id" {
  description = "Default VPC network ID"
  value       = data.google_compute_network.default.id
}

output "network_name" {
  description = "Default VPC network name"
  value       = data.google_compute_network.default.name
}

output "network_self_link" {
  description = "Default VPC network self-link"
  value       = data.google_compute_network.default.self_link
}

# Note: Default VPC has auto-created subnets in all regions
# No need to output subnet details since they're automatically available
