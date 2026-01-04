/**
 * Cleanup Cloud Function Module
 *
 * Deploys a Cloud Function that runs hourly to clean up expired VPN instances.
 * Triggered by Cloud Scheduler.
 */

terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.4"
    }
  }
}

# Create GCS bucket for Cloud Function source code
resource "google_storage_bucket" "function_bucket" {
  name                        = "${var.project_id}-cleanup-function"
  location                    = var.region
  project                     = var.project_id
  uniform_bucket_level_access = true
  force_destroy               = true

  lifecycle_rule {
    condition {
      age = 7 # Delete old versions after 7 days
    }
    action {
      type = "Delete"
    }
  }
}

# Create ZIP archive of function code
data "archive_file" "function_source" {
  type        = "zip"
  source_dir  = "${path.module}/function"
  output_path = "${path.module}/function.zip"
}

# Upload function code to GCS
resource "google_storage_bucket_object" "function_archive" {
  name   = "cleanup-function-${data.archive_file.function_source.output_md5}.zip"
  bucket = google_storage_bucket.function_bucket.name
  source = data.archive_file.function_source.output_path
}

# Service account for Cloud Function
resource "google_service_account" "cleanup_function" {
  account_id   = "${var.project_prefix}-cleanup-sa"
  display_name = "VPN Cleanup Cloud Function Service Account"
  project      = var.project_id
}

# IAM: Firestore access
resource "google_project_iam_member" "cleanup_firestore" {
  project = var.project_id
  role    = "roles/datastore.user"
  member  = "serviceAccount:${google_service_account.cleanup_function.email}"
}

# IAM: Compute Engine instance deletion
resource "google_project_iam_member" "cleanup_compute" {
  project = var.project_id
  role    = "roles/compute.instanceAdmin.v1"
  member  = "serviceAccount:${google_service_account.cleanup_function.email}"
}

# IAM: Secret Manager deletion
resource "google_project_iam_member" "cleanup_secrets" {
  project = var.project_id
  role    = "roles/secretmanager.admin"
  member  = "serviceAccount:${google_service_account.cleanup_function.email}"
}

# IAM: Cloud Functions invoker (for Cloud Scheduler)
resource "google_service_account" "scheduler" {
  account_id   = "${var.project_prefix}-scheduler-sa"
  display_name = "Cloud Scheduler Service Account"
  project      = var.project_id
}

resource "google_cloudfunctions2_function_iam_member" "scheduler_invoker" {
  project        = var.project_id
  location       = var.region
  cloud_function = google_cloudfunctions2_function.cleanup.name
  role           = "roles/cloudfunctions.invoker"
  member         = "serviceAccount:${google_service_account.scheduler.email}"
}

# Cloud Function (Gen 2)
resource "google_cloudfunctions2_function" "cleanup" {
  name     = "${var.project_prefix}-cleanup-function"
  location = var.region
  project  = var.project_id

  build_config {
    runtime     = "python311"
    entry_point = "cleanup_expired_instances"

    source {
      storage_source {
        bucket = google_storage_bucket.function_bucket.name
        object = google_storage_bucket_object.function_archive.name
      }
    }
  }

  service_config {
    max_instance_count    = 1
    min_instance_count    = 0
    available_memory      = "256M"
    timeout_seconds       = 540 # 9 minutes
    service_account_email = google_service_account.cleanup_function.email

    environment_variables = {
      GCP_PROJECT_ID       = var.project_id
      FIRESTORE_DATABASE   = var.firestore_database
      FIRESTORE_COLLECTION = var.firestore_collection
    }
  }

  labels = {
    purpose = "vpn-cleanup"
    env     = var.environment
  }
}

# Cloud Scheduler job (hourly trigger)
resource "google_cloud_scheduler_job" "cleanup_trigger" {
  name             = "${var.project_prefix}-cleanup-schedule"
  description      = "Trigger VPN cleanup function hourly"
  schedule         = var.cleanup_schedule
  time_zone        = "UTC"
  project          = var.project_id
  region           = var.region
  attempt_deadline = "600s" # 10 minutes

  http_target {
    http_method = "POST"
    uri         = google_cloudfunctions2_function.cleanup.service_config[0].uri

    oidc_token {
      service_account_email = google_service_account.scheduler.email
    }
  }

  retry_config {
    retry_count = 3
    max_backoff_duration = "3600s"
    min_backoff_duration = "5s"
  }
}
