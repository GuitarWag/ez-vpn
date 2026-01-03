# Load Balancer Module - e2-micro with manual setup for Caddy + CrowdSec
# Note: This module creates the VM infrastructure only
# Run setup.sh manually after provisioning to install Caddy and CrowdSec

terraform {
  required_version = ">= 1.5"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

# Use existing default VPC
data "google_compute_network" "default" {
  name    = "default"
  project = var.project_id
}

# Static external IP for load balancer
resource "google_compute_address" "lb_ip" {
  name    = "${var.project_prefix}-lb-ip"
  region  = var.region
  project = var.project_id
}

# Firewall rule: Allow HTTP traffic
resource "google_compute_firewall" "allow_http" {
  name    = "${var.project_prefix}-lb-allow-http"
  network = data.google_compute_network.default.name
  project = var.project_id

  allow {
    protocol = "tcp"
    ports    = ["80"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["load-balancer"]

  description = "Allow HTTP traffic to load balancer"
}

# Firewall rule: Allow HTTPS traffic
resource "google_compute_firewall" "allow_https" {
  name    = "${var.project_prefix}-lb-allow-https"
  network = data.google_compute_network.default.name
  project = var.project_id

  allow {
    protocol = "tcp"
    ports    = ["443"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["load-balancer"]

  description = "Allow HTTPS traffic to load balancer"
}

# Firewall rule: Allow SSH via IAP
resource "google_compute_firewall" "allow_iap_ssh_lb" {
  name    = "${var.project_prefix}-lb-allow-iap-ssh"
  network = data.google_compute_network.default.name
  project = var.project_id

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }

  # Google Cloud IAP range
  source_ranges = ["35.235.240.0/20"]
  target_tags   = ["load-balancer"]

  description = "Allow SSH via Identity-Aware Proxy to load balancer"
}

# Load balancer instance (e2-micro, always-on)
resource "google_compute_instance" "load_balancer" {
  name         = "${var.project_prefix}-load-balancer"
  machine_type = var.machine_type
  zone         = var.zone
  project      = var.project_id

  # Always-on (not preemptible) - this is our critical frontend
  scheduling {
    preemptible       = false
    automatic_restart = true
    on_host_maintenance = "MIGRATE"
  }

  # Debian 12 (Bookworm) - stable base for Caddy + Docker
  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-12"
      size  = var.disk_size_gb
      type  = "pd-standard"
    }
  }

  # Network interface using default VPC with static IP
  network_interface {
    network = data.google_compute_network.default.name
    # Default VPC has auto-created subnets - no need to specify subnetwork

    access_config {
      nat_ip = google_compute_address.lb_ip.address
    }
  }

  # Network tags for firewall rules
  tags = var.network_tags

  # Metadata for SSH access
  metadata = {
    enable-oslogin = "TRUE"
  }

  # No startup script - manual setup via setup.sh after SSH

  # Labels for organization
  labels = {
    component  = "load-balancer"
    managed-by = "terraform"
    purpose    = "caddy-crowdsec-lb"
  }

  # Allow terraform to recreate if needed
  allow_stopping_for_update = true
}
