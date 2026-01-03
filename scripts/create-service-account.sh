#!/bin/bash

###############################################################################
# EZ-VPN Backend Service Account Creation Script
#
# This script creates a service account for the EZ-VPN backend with all
# required IAM permissions for Firestore, Compute Engine, and Secret Manager.
#
# Usage:
#   ./scripts/create-service-account.sh <PROJECT_ID>
#
# Example:
#   ./scripts/create-service-account.sh my-gcp-project
#
###############################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if project ID is provided
if [ -z "$1" ]; then
  echo -e "${RED}Error: GCP Project ID is required${NC}"
  echo "Usage: $0 <PROJECT_ID>"
  echo "Example: $0 my-gcp-project"
  exit 1
fi

PROJECT_ID="$1"
SA_NAME="ez-vpn-backend"
SA_DISPLAY_NAME="EZ-VPN Backend Service Account"
SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}EZ-VPN Backend Service Account Setup${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Project ID: ${PROJECT_ID}"
echo "Service Account: ${SA_EMAIL}"
echo ""

# Set the active project
echo -e "${YELLOW}Setting active GCP project...${NC}"
gcloud config set project "${PROJECT_ID}"
echo ""

# Enable required APIs
echo -e "${YELLOW}Enabling required GCP APIs...${NC}"
gcloud services enable \
  compute.googleapis.com \
  firestore.googleapis.com \
  secretmanager.googleapis.com \
  cloudscheduler.googleapis.com \
  cloudfunctions.googleapis.com \
  cloudbuild.googleapis.com \
  --project="${PROJECT_ID}"

echo -e "${GREEN}✓ APIs enabled${NC}"
echo ""

# Check if service account already exists
if gcloud iam service-accounts describe "${SA_EMAIL}" --project="${PROJECT_ID}" &>/dev/null; then
  echo -e "${YELLOW}Service account ${SA_EMAIL} already exists${NC}"
  read -p "Do you want to update its permissions? (y/n) " -n 1 -r
  echo
  if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Exiting without changes"
    exit 0
  fi
else
  # Create service account
  echo -e "${YELLOW}Creating service account...${NC}"
  gcloud iam service-accounts create "${SA_NAME}" \
    --display-name="${SA_DISPLAY_NAME}" \
    --project="${PROJECT_ID}"

  echo -e "${GREEN}✓ Service account created: ${SA_EMAIL}${NC}"
  echo ""
fi

# Grant IAM roles
echo -e "${YELLOW}Granting IAM permissions...${NC}"

# Firestore permissions (read/write VPN instance data)
echo "  - Firestore User (read/write database)"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/datastore.user" \
  --condition=None \
  --quiet

# Compute Engine permissions (create/delete VM instances)
echo "  - Compute Instance Admin (manage VPN VMs)"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/compute.instanceAdmin.v1" \
  --condition=None \
  --quiet

# Compute Engine service account user (required to create instances)
echo "  - Compute Service Account User"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/iam.serviceAccountUser" \
  --condition=None \
  --quiet

# Secret Manager permissions (store/retrieve WireGuard keys)
echo "  - Secret Manager Admin (manage encryption keys)"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/secretmanager.admin" \
  --condition=None \
  --quiet

# Cloud Functions invoker (if using Cloud Functions)
echo "  - Cloud Functions Invoker"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/cloudfunctions.invoker" \
  --condition=None \
  --quiet

# Logging permissions (write structured logs)
echo "  - Logging Writer (application logs)"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/logging.logWriter" \
  --condition=None \
  --quiet

# Monitoring permissions (write metrics)
echo "  - Monitoring Metric Writer (application metrics)"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:${SA_EMAIL}" \
  --role="roles/monitoring.metricWriter" \
  --condition=None \
  --quiet

echo -e "${GREEN}✓ All permissions granted${NC}"
echo ""

# Summary
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Service Account: ${SA_EMAIL}"
echo ""
echo "Granted Roles:"
echo "  ✓ roles/datastore.user              (Firestore read/write)"
echo "  ✓ roles/compute.instanceAdmin.v1    (Create/delete VMs)"
echo "  ✓ roles/iam.serviceAccountUser      (Assign SA to VMs)"
echo "  ✓ roles/secretmanager.admin         (Manage secrets)"
echo "  ✓ roles/cloudfunctions.invoker      (Invoke functions)"
echo "  ✓ roles/logging.logWriter           (Write logs)"
echo "  ✓ roles/monitoring.metricWriter     (Write metrics)"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo "  1. Download the service account key for local development:"
echo "     ${GREEN}./scripts/download-sa-key.sh ${PROJECT_ID}${NC}"
echo ""
echo "  2. Update backend/.env with:"
echo "     ${GREEN}GCP_PROJECT_ID=${PROJECT_ID}${NC}"
echo "     ${GREEN}GOOGLE_APPLICATION_CREDENTIALS=./sa-key.json${NC}"
echo ""
