/**
 * Cleanup Function Module Variables
 */

variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "project_prefix" {
  description = "Prefix for resource names"
  type        = string
  default     = "ez-vpn"
}

variable "region" {
  description = "GCP region for Cloud Function deployment"
  type        = string
  default     = "us-east1"
}

variable "environment" {
  description = "Environment name (dev, staging, production)"
  type        = string
  default     = "production"
}

variable "firestore_database" {
  description = "Firestore database name"
  type        = string
  default     = "(default)"
}

variable "firestore_collection" {
  description = "Firestore collection name for VPN instances"
  type        = string
  default     = "vpn_instances"
}

variable "cleanup_schedule" {
  description = "Cron schedule for cleanup job (hourly by default)"
  type        = string
  default     = "0 * * * *" # Every hour at minute 0
}
