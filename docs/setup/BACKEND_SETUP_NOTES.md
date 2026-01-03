# Backend Setup Notes

## ✅ Successfully Completed

The EZ-VPN backend is now **fully operational** with all services connected:

### Verified Components

- ✅ **Python Environment**: Python 3.13 with `uv` package manager
- ✅ **Dependencies**: All packages installed via `requirements.txt`
- ✅ **GCP Service Account**: Created with proper IAM permissions
- ✅ **Firestore Database**: Connected and operational
- ✅ **Compute Engine API**: Available and responsive
- ✅ **Secret Manager API**: Available and responsive
- ✅ **FastAPI Backend**: Running on http://localhost:8000

### API Endpoints Tested

1. **Health Check**: `GET /api/v1/health`
   ```json
   {
     "status": "healthy",
     "checks": {
       "firestore": "connected",
       "compute_api": "available",
       "secret_manager": "available"
     },
     "version": "1.0.0"
   }
   ```

2. **Available Regions**: `GET /api/v1/vpn/regions`
   - Returns all 11 configured regions worldwide
   - Each region includes country, city, GCP region, and availability status

## 🔧 Issues Encountered & Solutions

### 1. Python Version Compatibility
**Issue**: Python 3.14 incompatible with pydantic-core
```
Error: PyO3's maximum supported version (3.13)
```

**Solution**:
```bash
uv venv --python 3.13
```

### 2. Firestore Database Configuration
**Issue**: Created "ez-vpn" database had MongoDB compatibility mode enabled
```
error=400 Firestore API data access is disabled
```

**Root Cause**:
```bash
$ gcloud firestore databases describe --database=ez-vpn
"firestoreDataAccessMode": "DATA_ACCESS_MODE_DISABLED"
"mongodbCompatibleDataAccessMode": "DATA_ACCESS_MODE_ENABLED"
```

**Solution**: Switched to "wagnersilva-eu" database with Firestore API enabled
```env
FIRESTORE_DATABASE=wagnersilva-eu
```

### 3. Pydantic Settings List Parsing
**Issue**: Environment variables for lists weren't parsing correctly

**Solution**: Use JSON array format in `.env`
```env
ALLOWED_ORIGINS=["http://localhost:5173","http://localhost:3000"]
WIREGUARD_DNS=["1.1.1.1","1.0.0.1"]
```

### 4. Missing Configuration Field
**Issue**: `google_application_credentials` not in Settings class

**Solution**: Added to `app/config.py`
```python
google_application_credentials: str = "./sa-key.json"
```

### 5. Firestore Health Check Bug
**Issue**: Using incorrect API method
```
Client.collections() got an unexpected keyword argument 'max_results'
```

**Solution**: Fixed in `app/services/firestore.py`
```python
# Before
list(self.db.collections(max_results=1))

# After
_ = self.collection.limit(1).get()
```

## 📊 Current Configuration

### Environment Variables (`.env`)
```env
GCP_PROJECT_ID=wagnersilva-eu
GCP_REGION=europe-north1
FIRESTORE_DATABASE=wagnersilva-eu
FIRESTORE_COLLECTION=vpn_instances
GOOGLE_APPLICATION_CREDENTIALS=./sa-key.json
```

### Firestore Databases
```
NAME                                              TYPE              LOCATION
wagnersilva-eu  FIRESTORE_NATIVE  europe-north2  ✅ IN USE (API enabled)
ez-vpn          FIRESTORE_NATIVE  europe-north2  ❌ MongoDB mode only
```

## 🚀 Quick Start

### Start Backend Server
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

### Test Endpoints
```bash
curl http://localhost:8000/api/v1/health | jq
curl http://localhost:8000/api/v1/vpn/regions | jq
```

## ⚠️ Important Notes

### Firestore Database Mode
When creating databases, ensure Firestore Native Mode (not MongoDB compatibility):
```bash
gcloud firestore databases create \
  --location=europe-north1 \
  --type=firestore-native \
  --project=wagnersilva-eu
```

### Environment File Changes
Changes to `.env` require server restart (loaded once at startup)

## 📚 Documentation
- Service Account Setup: `scripts/README.md`
- API Docs: http://localhost:8000/docs
