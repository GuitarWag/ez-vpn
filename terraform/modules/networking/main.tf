# VPC Network and Firewall Rules Module
# Uses GCP default VPC with auto-created subnets (cost-optimized)

terraform {
  required_version = ">= 1.5"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

# Use existing default VPC (no creation needed)
# The default VPC already has auto-created subnets in all regions
data "google_compute_network" "default" {
  name    = "default"
  project = var.project_id
}

# Firewall rule: Allow WireGuard (UDP 51820) for VPN instances
resource "google_compute_firewall" "allow_wireguard" {
  name    = "${var.project_prefix}-allow-wireguard"
  network = data.google_compute_network.default.name
  project = var.project_id

  allow {
    protocol = "udp"
    ports    = ["51820"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["vpn-server"]

  description = "Allow WireGuard VPN connections on UDP 51820"
}

# Firewall rule: Allow IAP for SSH management
resource "google_compute_firewall" "allow_iap_ssh" {
  name    = "${var.project_prefix}-allow-iap-ssh"
  network = data.google_compute_network.default.name
  project = var.project_id

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }

  # IAP IP range for SSH tunneling
  source_ranges = ["35.235.240.0/20"]
  target_tags   = ["vpn-server"]

  description = "Allow SSH via Identity-Aware Proxy for management"
}

# Note: No Cloud NAT needed!
# VPN instances get external IPs directly via default VPC's auto-created subnets.
# This saves ~$130/month (11 NAT gateways × $12/month each).
