# Load Balancer Module Outputs

output "external_ip" {
  description = "Static external IP address of load balancer"
  value       = google_compute_address.lb_ip.address
}

output "instance_name" {
  description = "Load balancer instance name"
  value       = google_compute_instance.load_balancer.name
}

output "instance_id" {
  description = "Load balancer instance ID"
  value       = google_compute_instance.load_balancer.instance_id
}

output "instance_self_link" {
  description = "Load balancer instance self-link"
  value       = google_compute_instance.load_balancer.self_link
}

output "zone" {
  description = "Zone where load balancer is deployed"
  value       = var.zone
}

output "dns_a_record" {
  description = "DNS A record to configure (points to external IP)"
  value       = "${var.domain} -> ${google_compute_address.lb_ip.address}"
}

output "ssh_command" {
  description = "Command to SSH into load balancer via IAP"
  value       = "gcloud compute ssh ${google_compute_instance.load_balancer.name} --zone=${var.zone} --tunnel-through-iap --project=${var.project_id}"
}
