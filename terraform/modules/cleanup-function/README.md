# VPN Cleanup Cloud Function Module

Terraform module that deploys a Cloud Function (Gen 2) for automated cleanup of expired VPN instances.

## Overview

This module creates:
- **Cloud Function (Gen 2)**: Python function that deletes expired VPN instances
- **Cloud Scheduler**: Hourly cron job to trigger the function
- **GCS Bucket**: Storage for function source code
- **Service Accounts**: Separate accounts for function execution and scheduler invocation
- **IAM Bindings**: Permissions for Firestore, Compute Engine, and Secret Manager

## Cleanup Process

The Cloud Function performs the following operations for each expired instance:

1. **Query Firestore** - Find instances where `expires_at <= now` and `status != "deleted"`
2. **Delete Compute Instance** - Remove the e2-micro VM from Compute Engine
3. **Delete Secret** - Remove the WireGuard server private key from Secret Manager
4. **Update Firestore** - Set instance status to "deleted"

## Configuration

### Default Settings

- **Runtime**: Python 3.11
- **Memory**: 256MB
- **Timeout**: 540 seconds (9 minutes)
- **Schedule**: Every hour at minute 0 (`0 * * * *`)
- **Max Instances**: 1 (only one cleanup job runs at a time)

### Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `project_id` | GCP project ID | *required* |
| `project_prefix` | Prefix for resource names | `ez-vpn` |
| `region` | GCP region for deployment | `us-east1` |
| `environment` | Environment name | `production` |
| `firestore_collection` | Firestore collection name | `vpn_instances` |
| `cleanup_schedule` | Cron schedule | `0 * * * *` (hourly) |

### Custom Schedule Examples

```hcl
# Every 30 minutes
cleanup_schedule = "*/30 * * * *"

# Every 2 hours
cleanup_schedule = "0 */2 * * *"

# Daily at 2 AM UTC
cleanup_schedule = "0 2 * * *"

# Every 6 hours
cleanup_schedule = "0 */6 * * *"
```

## Usage

```hcl
module "cleanup_function" {
  source = "./modules/cleanup-function"

  project_id            = var.project_id
  project_prefix        = "ez-vpn"
  region                = "us-east1"
  environment           = "production"
  firestore_collection  = "vpn_instances"
  cleanup_schedule      = "0 * * * *"
}
```

## Outputs

- `function_name` - Name of the cleanup Cloud Function
- `function_uri` - HTTP URI for manual invocation
- `scheduler_job_name` - Cloud Scheduler job name
- `scheduler_schedule` - Configured cron schedule
- `service_account_email` - Function service account email
- `storage_bucket` - GCS bucket for source code

## IAM Permissions

The function service account requires:
- `roles/datastore.user` - Read/write Firestore
- `roles/compute.instanceAdmin.v1` - Delete Compute instances
- `roles/secretmanager.admin` - Delete secrets

The scheduler service account requires:
- `roles/cloudfunctions.invoker` - Trigger the function

## Monitoring

### Cloud Logging

View function logs:
```bash
gcloud functions logs read ez-vpn-cleanup-function \
  --region=us-east1 \
  --limit=50
```

### Manual Invocation

Trigger cleanup manually:
```bash
gcloud functions call ez-vpn-cleanup-function \
  --region=us-east1
```

### Metrics

Monitor via Cloud Monitoring:
- Function execution count
- Success/failure rate
- Execution duration
- Number of instances cleaned up

## Error Handling

The function uses partial success logic:
- Returns **200** if at least one instance cleaned up successfully
- Returns **500** only if ALL cleanups failed
- Individual cleanup failures are logged but don't stop the job
- Cloud Scheduler retries failed executions (max 3 attempts)

## Local Testing

Test the function locally:

```bash
cd terraform/modules/cleanup-function/function

# Set environment variables
export GCP_PROJECT_ID=your-project-id
export FIRESTORE_COLLECTION=vpn_instances

# Install dependencies
pip install -r requirements.txt

# Run function
python main.py
```

## Cost Considerations

- **Cloud Function**: ~$0.20/month (256MB, 1M invocations/month)
- **Cloud Scheduler**: ~$0.10/month (720 jobs/month)
- **GCS Storage**: ~$0.02/month (function code storage)

Total: **~$0.32/month**

## Dependencies

- Terraform >= 1.0
- GCP APIs enabled:
  - Cloud Functions API
  - Cloud Scheduler API
  - Cloud Build API
  - Firestore API
  - Compute Engine API
  - Secret Manager API

## Notes

- Function is deployed in the same region as specified (default: us-east1)
- Only one function instance runs at a time to prevent race conditions
- Old function versions are automatically cleaned up after 7 days
- Scheduler uses OIDC authentication for secure invocation
