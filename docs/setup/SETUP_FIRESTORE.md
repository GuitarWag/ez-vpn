# Firestore Database Setup

## Quick Setup

Create the Firestore database for your project:

```bash
# Open Firestore setup page
open "https://console.cloud.google.com/datastore/setup?project=wagnersilva-eu"
```

OR use gcloud CLI:

```bash
# Create Firestore in Native mode (recommended)
gcloud firestore databases create \
  --location=europe-north1 \
  --type=firestore-native \
  --project=wagnersilva-eu
```

## Manual Setup Steps

1. Go to: https://console.cloud.google.com/datastore/setup?project=wagnersilva-eu

2. Click **"Select Firestore Native Mode"**

3. Choose location: **europe-north1** (matches your backend region)

4. Click **"Create Database"**

5. Wait 1-2 minutes for provisioning

6. Verify with:
   ```bash
   gcloud firestore databases list --project=wagnersilva-eu
   ```

## Why Firestore Native Mode?

- ✅ Better for new applications
- ✅ Full document database features
- ✅ Real-time sync capabilities
- ✅ Automatic scaling
- ✅ Better query performance

## After Creation

Run the verification script again:

```bash
cd backend
source .venv/bin/activate
python verify_gcp.py
```

Expected output:
```
✅ PASS     Firestore
Result: 5/5 tests passed
🎉 All checks passed! Backend is ready to run.
```

Then start the backend:
```bash
uvicorn app.main:app --reload --port 8000
```
