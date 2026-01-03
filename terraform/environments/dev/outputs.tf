# Development Environment Outputs

output "network_name" {
  description = "Default VPC network name"
  value       = module.networking.network_name
}

output "network_id" {
  description = "Default VPC network ID"
  value       = module.networking.network_id
}

# Load Balancer Outputs
output "load_balancer_ip" {
  description = "Load balancer external IP address"
  value       = module.load_balancer.external_ip
}

output "load_balancer_domain" {
  description = "Load balancer domain name"
  value       = var.load_balancer_domain
}

output "load_balancer_dns_record" {
  description = "DNS A record to configure"
  value       = module.load_balancer.dns_a_record
}

output "load_balancer_ssh_command" {
  description = "Command to SSH into load balancer"
  value       = module.load_balancer.ssh_command
}

# Note: Default VPC has auto-created subnets in all regions
# No subnet outputs needed - they're automatically available
