# EZ-VPN Setup Scripts

Bash scripts for setting up GCP service accounts and credentials for local development and deployment.

## Prerequisites

- **gcloud CLI** installed and authenticated
- **GCP Project** created with billing enabled
- **Permissions** to create service accounts and grant IAM roles in your project

### Install gcloud CLI

```bash
# macOS
brew install --cask google-cloud-sdk

# Linux
curl https://sdk.cloud.google.com | bash

# Windows
# Download from: https://cloud.google.com/sdk/docs/install

# Authenticate
gcloud auth login
gcloud auth application-default login
```

## Scripts Overview

### 1. `create-service-account.sh`

Creates the backend service account with all required IAM permissions.

**What it does:**
- Creates service account: `ez-vpn-backend@<PROJECT_ID>.iam.gserviceaccount.com`
- Enables required GCP APIs (Compute Engine, Firestore, Secret Manager, etc.)
- Grants the following IAM roles:
  - `roles/datastore.user` - Firestore read/write
  - `roles/compute.instanceAdmin.v1` - Create/delete VPN VMs
  - `roles/iam.serviceAccountUser` - Assign service accounts to VMs
  - `roles/secretmanager.admin` - Store WireGuard encryption keys
  - `roles/cloudfunctions.invoker` - Invoke cleanup function
  - `roles/logging.logWriter` - Write application logs
  - `roles/monitoring.metricWriter` - Write metrics

**Usage:**

```bash
./scripts/create-service-account.sh <PROJECT_ID>
```

**Example:**

```bash
./scripts/create-service-account.sh ez-vpn-prod-12345
```

### 2. `download-sa-key.sh`

Downloads a JSON key file for the service account to enable local development.

**What it does:**
- Downloads service account key to `backend/sa-key.json` (default)
- Sets restrictive file permissions (600 - owner read/write only)
- Provides security reminders about key management

**Usage:**

```bash
./scripts/download-sa-key.sh <PROJECT_ID> [OUTPUT_PATH]
```

**Examples:**

```bash
# Download to default location (backend/sa-key.json)
./scripts/download-sa-key.sh ez-vpn-prod-12345

# Download to custom location
./scripts/download-sa-key.sh ez-vpn-prod-12345 ./my-keys/dev-key.json
```

## Quick Start Guide

### Step 1: Create GCP Project

```bash
# Set your project ID (replace with your actual project ID)
export PROJECT_ID="ez-vpn-prod-12345"

# Create project (if needed)
gcloud projects create ${PROJECT_ID} --name="EZ-VPN Production"

# Link billing account (required for Compute Engine)
gcloud billing projects link ${PROJECT_ID} --billing-account=<BILLING_ACCOUNT_ID>
```

### Step 2: Create Service Account

```bash
# Run the service account creation script
./scripts/create-service-account.sh ${PROJECT_ID}
```

**Expected output:**
```
========================================
EZ-VPN Backend Service Account Setup
========================================

✓ APIs enabled
✓ Service account created
✓ All permissions granted

Setup Complete!
```

### Step 3: Download Service Account Key

```bash
# Download key for local development
./scripts/download-sa-key.sh ${PROJECT_ID}
```

**Expected output:**
```
========================================
EZ-VPN Service Account Key Download
========================================

✓ Service account key downloaded
✓ Set file permissions to 600

Download Complete!

Key File: ./backend/sa-key.json
```

### Step 4: Configure Backend

```bash
cd backend

# Copy environment template
cp .env.example .env

# Edit .env with your project ID
nano .env
```

Update `.env`:
```bash
GCP_PROJECT_ID=ez-vpn-prod-12345
GOOGLE_APPLICATION_CREDENTIALS=./sa-key.json
FIRESTORE_COLLECTION=vpn_instances
```

### Step 5: Verify Setup

```bash
# Test Firestore connection
cd backend
python -c "from google.cloud import firestore; db = firestore.Client(); print('✓ Firestore connection successful!')"

# Test Compute Engine API
python -c "from google.cloud import compute_v1; client = compute_v1.InstancesClient(); print('✓ Compute Engine API accessible!')"

# Test Secret Manager
python -c "from google.cloud import secretmanager; client = secretmanager.SecretManagerServiceClient(); print('✓ Secret Manager accessible!')"
```

## Security Best Practices

### ⚠️ Service Account Keys

**DO:**
- ✅ Keep `sa-key.json` local only (never commit to Git)
- ✅ Set file permissions to 600 (owner read/write only)
- ✅ Rotate keys every 90 days
- ✅ Delete unused keys regularly
- ✅ Use Workload Identity for production (Cloud Run, GKE)

**DON'T:**
- ❌ Commit `sa-key.json` to version control
- ❌ Share keys via email, Slack, or chat
- ❌ Store keys in public cloud storage
- ❌ Use development keys in production

### Key Rotation

List existing keys:
```bash
gcloud iam service-accounts keys list \
  --iam-account=ez-vpn-backend@${PROJECT_ID}.iam.gserviceaccount.com
```

Delete old key:
```bash
gcloud iam service-accounts keys delete <KEY_ID> \
  --iam-account=ez-vpn-backend@${PROJECT_ID}.iam.gserviceaccount.com
```

Create new key:
```bash
./scripts/download-sa-key.sh ${PROJECT_ID}
```

### Production Deployment

**For Cloud Run (recommended):**
```bash
# Deploy with service account (no key file needed)
gcloud run deploy ez-vpn-backend \
  --source=./backend \
  --service-account=ez-vpn-backend@${PROJECT_ID}.iam.gserviceaccount.com \
  --region=us-east1
```

**For Compute Engine VMs:**
```bash
# Create VM with service account attached
gcloud compute instances create ez-vpn-api \
  --service-account=ez-vpn-backend@${PROJECT_ID}.iam.gserviceaccount.com \
  --scopes=cloud-platform
```

## Troubleshooting

### Error: "Permission denied"

**Solution:** Ensure you're authenticated and have owner/editor role:
```bash
gcloud auth login
gcloud config set project ${PROJECT_ID}

# Check current account
gcloud config list account
```

### Error: "API not enabled"

**Solution:** The script enables APIs automatically, but you can manually enable:
```bash
gcloud services enable compute.googleapis.com
gcloud services enable firestore.googleapis.com
gcloud services enable secretmanager.googleapis.com
```

### Error: "Quota exceeded"

**Solution:** Check your project quotas:
```bash
gcloud compute project-info describe --project=${PROJECT_ID}
```

Request quota increase: https://cloud.google.com/compute/quotas

### Error: "Service account already exists"

**Solution:** The script will ask if you want to update permissions. Choose `y` to continue.

## GCP Cost Estimates

**Service Account & IAM:** Free
**APIs enabled:** No charge for enabling

**Actual usage costs:**
- Firestore: ~$0.18/GB/month + operations
- Compute Engine: ~$6.11/month per e2-micro VM
- Secret Manager: ~$0.06 per secret per month
- Cloud Functions: ~$0.40 per million invocations

See: [GCP Pricing Calculator](https://cloud.google.com/products/calculator)

## Additional Resources

- [GCP Service Accounts Best Practices](https://cloud.google.com/iam/docs/best-practices-service-accounts)
- [IAM Roles Documentation](https://cloud.google.com/iam/docs/understanding-roles)
- [Workload Identity for GKE](https://cloud.google.com/kubernetes-engine/docs/how-to/workload-identity)
- [Cloud Run Service Identity](https://cloud.google.com/run/docs/securing/service-identity)

## Support

For issues with these scripts, please check:
1. GCP project billing is enabled
2. You have owner/editor permissions
3. gcloud CLI is up to date: `gcloud components update`

---

**Last Updated:** December 29, 2024
