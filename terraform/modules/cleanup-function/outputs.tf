/**
 * Cleanup Function Module Outputs
 */

output "function_name" {
  description = "Name of the cleanup Cloud Function"
  value       = google_cloudfunctions2_function.cleanup.name
}

output "function_uri" {
  description = "HTTP URI of the cleanup Cloud Function"
  value       = google_cloudfunctions2_function.cleanup.service_config[0].uri
}

output "scheduler_job_name" {
  description = "Name of the Cloud Scheduler job"
  value       = google_cloud_scheduler_job.cleanup_trigger.name
}

output "scheduler_schedule" {
  description = "Cron schedule for cleanup job"
  value       = google_cloud_scheduler_job.cleanup_trigger.schedule
}

output "service_account_email" {
  description = "Email of the cleanup function service account"
  value       = google_service_account.cleanup_function.email
}

output "storage_bucket" {
  description = "GCS bucket for function source code"
  value       = google_storage_bucket.function_bucket.name
}
