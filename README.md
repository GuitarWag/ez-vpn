# EZ-VPN - Instant WireGuard VPN Service

A proof-of-concept VPN-as-a-Service platform that provisions temporary WireGuard VPN servers on-demand across 11 countries. Built with FastAPI, React, and Google Cloud Platform.

## 🌟 Features

- **Instant Provisioning**: Get a VPN server in 30-60 seconds
- **11 Countries**: US, UK, Germany, France, Netherlands, Singapore, Japan, India, Brazil, Australia, Canada
- **No Registration**: No email, no account required
- **24-Hour Access**: Auto-expiring VPN connections for cost control
- **Mobile + Desktop**: QR code for mobile, config file for desktop
- **WireGuard Protocol**: Modern, fast, and secure VPN technology

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Frontend  │────▶│   Load Balancer  │────▶│  Backend API    │
│  (React)    │     │   (Caddy/Nginx)  │     │   (FastAPI)     │
└─────────────┘     └──────────────────┘     └─────────────────┘
                                                      │
                    ┌─────────────────────────────────┼─────────────┐
                    │                                 │             │
            ┌───────▼───────┐          ┌──────────▼────────┐  ┌───▼──────┐
            │   Firestore   │          │  Compute Engine   │  │  Secret  │
            │   (Database)  │          │  (VPN Instances)  │  │  Manager │
            └───────────────┘          └───────────────────┘  └──────────┘
                    │
            ┌───────▼────────┐
            │ Cloud Function │
            │   (Cleanup)    │
            └────────────────┘
```

## 📁 Project Structure

```
ez-vpn/
├── backend/              # FastAPI backend application
│   ├── app/
│   │   ├── api/v1/      # API endpoints (provision, status, health, regions)
│   │   ├── services/    # GCP service integrations (Firestore, Compute, Secrets)
│   │   └── utils/       # WireGuard key generation and config
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/            # React + TypeScript frontend
│   ├── src/
│   │   ├── components/  # React components (CountrySelector, VpnConfiguration)
│   │   ├── services/    # API client
│   │   └── types/       # TypeScript definitions
│   ├── package.json
│   └── vite.config.ts
│
├── terraform/           # Infrastructure as Code
│   ├── modules/
│   │   ├── networking/         # VPC, subnets, firewall rules
│   │   ├── load-balancer/      # Reverse proxy + DDoS protection
│   │   └── cleanup-function/   # Automated resource cleanup
│   └── environments/    # Dev/staging/prod configs
│
├── scripts/             # Setup and deployment scripts
│   ├── create-service-account.sh
│   ├── download-sa-key.sh
│   └── README.md
│
└── docs/                # Documentation
    └── IMPLEMENTATION_STATUS.md
```

## 🚀 Quick Start

### Prerequisites

- **Node.js 18+** and npm
- **Python 3.11+** and pip
- **gcloud CLI** ([install guide](https://cloud.google.com/sdk/docs/install))
- **GCP Project** with billing enabled

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/ez-vpn.git
cd ez-vpn
```

### 2. Setup GCP Service Account

```bash
# Set your project ID
export PROJECT_ID="your-gcp-project-id"

# Create service account with all required permissions
./scripts/create-service-account.sh ${PROJECT_ID}

# Download service account key for local development
./scripts/download-sa-key.sh ${PROJECT_ID}
```

See [scripts/README.md](scripts/README.md) for detailed setup instructions.

### 3. Configure Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
nano .env  # Update with your PROJECT_ID
```

Update `backend/.env`:
```bash
GCP_PROJECT_ID=your-gcp-project-id
GOOGLE_APPLICATION_CREDENTIALS=./sa-key.json
FIRESTORE_COLLECTION=vpn_instances
WIREGUARD_PORT=51820
VPN_LIFETIME_HOURS=24
MAX_INSTANCES_PER_REGION=10
MAX_INSTANCES_GLOBAL=100
```

### 4. Run Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Backend will be available at http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/api/v1/health

### 5. Run Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at http://localhost:3000

## 📚 API Documentation

### Endpoints

**GET /api/v1/health**
```json
{
  "status": "healthy",
  "timestamp": "2024-12-29T12:00:00Z",
  "uptime_seconds": 3600,
  "services": {
    "firestore": true,
    "compute": true,
    "secrets": true
  }
}
```

**GET /api/v1/vpn/regions**
```json
[
  {
    "country": "United States",
    "region": "us-east1",
    "city": "South Carolina",
    "flag": "🇺🇸"
  },
  ...
]
```

**POST /api/v1/vpn/provision**
```json
{
  "country": "United States"
}
```

Response:
```json
{
  "instance_id": "vpn-us-abc123",
  "region": "us-east1",
  "country": "United States",
  "external_ip": "34.73.123.45",
  "wireguard_port": 51820,
  "client_config": "[Interface]\n...",
  "qr_code": "base64-encoded-png...",
  "expires_at": "2024-12-30T12:00:00Z",
  "time_remaining_hours": 24
}
```

**GET /api/v1/vpn/status/{instance_id}**
```json
{
  "instance_id": "vpn-us-abc123",
  "status": "active",
  "region": "us-east1",
  "country": "United States",
  "external_ip": "34.73.123.45",
  "created_at": "2024-12-29T12:00:00Z",
  "expires_at": "2024-12-30T12:00:00Z",
  "time_remaining_seconds": 86400
}
```

Full API documentation: http://localhost:8000/docs (when backend is running)

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest
pytest --cov=app  # With coverage
```

### Frontend Tests

```bash
cd frontend
npm test
npm run test:coverage
```

### End-to-End Test

```bash
# Start both servers
cd backend && uvicorn app.main:app --reload &
cd frontend && npm run dev &

# Open browser to http://localhost:3000
# 1. Select a country
# 2. Click "Provision VPN Server"
# 3. Wait 30-60 seconds
# 4. Scan QR code or download config
# 5. Test connection with WireGuard
```

## 🚢 Deployment

### Option 1: Cloud Run (Recommended)

```bash
# Deploy backend
gcloud run deploy ez-vpn-backend \
  --source=./backend \
  --service-account=ez-vpn-backend@${PROJECT_ID}.iam.gserviceaccount.com \
  --region=us-east1 \
  --allow-unauthenticated

# Deploy frontend
cd frontend
npm run build
gcloud run deploy ez-vpn-frontend \
  --source=. \
  --region=us-east1 \
  --allow-unauthenticated
```

### Option 2: Terraform (Full Infrastructure)

```bash
cd terraform/environments/production

# Initialize Terraform
terraform init

# Plan deployment
terraform plan -var="project_id=${PROJECT_ID}"

# Apply infrastructure
terraform apply -var="project_id=${PROJECT_ID}"
```

## 💰 Cost Estimates

**Development (Local):** $0/month
**Production (Light Usage):**
- Firestore: ~$0.50/month
- Compute Engine (10 VPNs): ~$61/month
- Secret Manager: ~$0.60/month
- Cloud Functions: ~$0.32/month
- Load Balancer: ~$6/month
- **Total: ~$68/month**

See [GCP Pricing Calculator](https://cloud.google.com/products/calculator) for detailed estimates.

## 🔒 Security

- **WireGuard Keys**: Generated server-side, stored in Secret Manager
- **Rate Limiting**: 5 provisioning requests/hour per IP
- **Firewall Rules**: WireGuard port, SSH (IAP only), HTTP/HTTPS
- **DDoS Protection**: CrowdSec integration on load balancer
- **Auto-Cleanup**: Expired VPN instances deleted automatically
- **No Logs**: No persistent connection logging (proof-of-concept only)

⚠️ **Disclaimer**: This is a proof-of-concept. Do not use for production or sensitive activities without proper security hardening.

## 🛠️ Development

### Backend Stack

- **FastAPI** - Modern Python web framework
- **Pydantic** - Data validation
- **Google Cloud Libraries** - Firestore, Compute Engine, Secret Manager
- **SlowAPI** - Rate limiting
- **Structured Logging** - JSON logs for Cloud Logging

### Frontend Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Axios** - HTTP client
- **qrcode.react** - QR code generation

### Infrastructure

- **Terraform** - Infrastructure as Code
- **Google Cloud Platform** - Compute, Firestore, Secret Manager
- **WireGuard** - VPN protocol
- **Caddy** - Reverse proxy with automatic HTTPS

## 📝 Documentation

- [Backend README](backend/README.md) - FastAPI application details
- [Frontend README](frontend/README.md) - React application details
- [Scripts README](scripts/README.md) - Setup scripts guide
- [Implementation Status](IMPLEMENTATION_STATUS.md) - Development progress
- [Terraform Modules](terraform/modules/) - Infrastructure documentation

## 🤝 Contributing

This is a proof-of-concept project for educational purposes. Contributions welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- **WireGuard** - Fast, modern VPN protocol
- **FastAPI** - Excellent Python web framework
- **Google Cloud Platform** - Scalable cloud infrastructure
- **Tailwind CSS** - Beautiful utility-first CSS

## 📧 Contact

Project Lead: Wagner Silva

---

**Built with ❤️ for learning and experimentation**

⚠️ **This is a proof-of-concept service. VPN connections expire after 24 hours. Not intended for production use.**
