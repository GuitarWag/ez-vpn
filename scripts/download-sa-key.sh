#!/bin/bash

###############################################################################
# EZ-VPN Service Account Key Download Script
#
# This script downloads a JSON key for the EZ-VPN backend service account
# for use in local development. The key is saved to backend/sa-key.json.
#
# ⚠️  SECURITY WARNING:
#   - This key grants full access to your GCP resources
#   - NEVER commit sa-key.json to version control
#   - Keep this key secure and rotate it regularly
#   - For production, use Workload Identity or VM service accounts
#
# Usage:
#   ./scripts/download-sa-key.sh <PROJECT_ID> [OUTPUT_PATH]
#
# Example:
#   ./scripts/download-sa-key.sh my-gcp-project
#   ./scripts/download-sa-key.sh my-gcp-project ./custom-path/key.json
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
  echo "Usage: $0 <PROJECT_ID> [OUTPUT_PATH]"
  echo "Example: $0 my-gcp-project"
  exit 1
fi

PROJECT_ID="$1"
SA_NAME="ez-vpn-backend"
SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"

# Default output path or use provided path
if [ -z "$2" ]; then
  OUTPUT_PATH="./backend/sa-key.json"
else
  OUTPUT_PATH="$2"
fi

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}EZ-VPN Service Account Key Download${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Project ID: ${PROJECT_ID}"
echo "Service Account: ${SA_EMAIL}"
echo "Output Path: ${OUTPUT_PATH}"
echo ""

# Set the active project
echo -e "${YELLOW}Setting active GCP project...${NC}"
gcloud config set project "${PROJECT_ID}"
echo ""

# Check if service account exists
if ! gcloud iam service-accounts describe "${SA_EMAIL}" --project="${PROJECT_ID}" &>/dev/null; then
  echo -e "${RED}Error: Service account ${SA_EMAIL} does not exist${NC}"
  echo ""
  echo "Please create it first:"
  echo "  ${GREEN}./scripts/create-service-account.sh ${PROJECT_ID}${NC}"
  exit 1
fi

# Check if key file already exists
if [ -f "${OUTPUT_PATH}" ]; then
  echo -e "${YELLOW}Warning: Key file already exists at ${OUTPUT_PATH}${NC}"
  read -p "Do you want to overwrite it? (y/n) " -n 1 -r
  echo
  if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Exiting without downloading new key"
    exit 0
  fi

  # Delete the old key file
  rm "${OUTPUT_PATH}"
  echo -e "${YELLOW}Removed existing key file${NC}"
  echo ""
fi

# Create output directory if it doesn't exist
OUTPUT_DIR=$(dirname "${OUTPUT_PATH}")
mkdir -p "${OUTPUT_DIR}"

# Download the service account key
echo -e "${YELLOW}Downloading service account key...${NC}"
gcloud iam service-accounts keys create "${OUTPUT_PATH}" \
  --iam-account="${SA_EMAIL}" \
  --project="${PROJECT_ID}"

echo -e "${GREEN}✓ Service account key downloaded${NC}"
echo ""

# Set restrictive permissions on the key file
chmod 600 "${OUTPUT_PATH}"
echo -e "${GREEN}✓ Set file permissions to 600 (owner read/write only)${NC}"
echo ""

# Summary
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Download Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "Key File: ${OUTPUT_PATH}"
echo ""
echo -e "${RED}⚠️  SECURITY REMINDERS:${NC}"
echo "  • This key grants full access to GCP resources"
echo "  • NEVER commit this file to Git (already in .gitignore)"
echo "  • Keep this file secure on your local machine"
echo "  • Rotate this key regularly (every 90 days recommended)"
echo "  • For production, use Workload Identity instead"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo "  1. Verify the key file exists:"
echo "     ${GREEN}ls -lh ${OUTPUT_PATH}${NC}"
echo ""
echo "  2. Update backend/.env with:"
echo "     ${GREEN}GCP_PROJECT_ID=${PROJECT_ID}${NC}"
echo "     ${GREEN}GOOGLE_APPLICATION_CREDENTIALS=./sa-key.json${NC}"
echo ""
echo "  3. Test backend authentication:"
echo "     ${GREEN}cd backend && python -c 'from google.cloud import firestore; print(\"✓ Auth works!\"); db = firestore.Client()'${NC}"
echo ""
echo -e "${YELLOW}List all keys for this service account:${NC}"
echo "  ${GREEN}gcloud iam service-accounts keys list --iam-account=${SA_EMAIL}${NC}"
echo ""
echo -e "${YELLOW}To delete this key later (for security):${NC}"
echo "  ${GREEN}gcloud iam service-accounts keys delete <KEY_ID> --iam-account=${SA_EMAIL}${NC}"
echo ""
