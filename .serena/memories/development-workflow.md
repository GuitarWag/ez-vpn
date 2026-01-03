# EZ-VPN Development Workflow

## Project Structure (To Be Created)

```
ez-vpn/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── config.py            # Environment configuration
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── provision.py     # POST /api/vpn/provision
│   │   │   ├── status.py        # GET /api/vpn/status/{id}
│   │   │   └── regions.py       # GET /api/vpn/regions
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── provisioning.py  # GCP Compute Engine provisioning logic
│   │   │   ├── wireguard.py     # WireGuard key generation and config
│   │   │   ├── firestore.py     # Database operations
│   │   │   └── rate_limiter.py  # Rate limiting logic
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── request.py       # Pydantic request models
│   │   │   └── response.py      # Pydantic response models
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── validators.py    # Input validation helpers
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── conftest.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # Main React app
│   │   ├── main.tsx             # Entry point
│   │   ├── components/
│   │   │   ├── CountrySelector.tsx
│   │   │   ├── QRCodeDisplay.tsx
│   │   │   ├── ConfigDownload.tsx
│   │   │   ├── Timer.tsx        # Expiration countdown
│   │   │   └── ErrorMessage.tsx
│   │   ├── hooks/
│   │   │   ├── useProvision.ts
│   │   │   └── useStatus.ts
│   │   ├── utils/
│   │   │   ├── api.ts           # Axios client
│   │   │   ├── wireguard.ts     # Client-side key generation
│   │   │   └── qrcode.ts        # QR code generation helpers
│   │   └── types/
│   │       └── api.ts           # TypeScript types
│   ├── tests/
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
│
├── terraform/
│   ├── modules/
│   │   ├── load-balancer/
│   │   │   ├── main.tf
│   │   │   ├── variables.tf
│   │   │   ├── outputs.tf
│   │   │   └── startup-scripts/
│   │   │       ├── caddy-setup.sh
│   │   │       └── crowdsec-setup.sh
│   │   ├── cloud-run/
│   │   │   ├── main.tf          # Frontend and backend services
│   │   │   ├── variables.tf
│   │   │   └── outputs.tf
│   │   ├── vpn-instance-template/
│   │   │   ├── main.tf
│   │   │   ├── variables.tf
│   │   │   └── wireguard-startup.sh
│   │   ├── firestore/
│   │   │   ├── main.tf
│   │   │   └── variables.tf
│   │   ├── cleanup-function/
│   │   │   ├── main.tf
│   │   │   ├── function.py      # Cloud Function cleanup code
│   │   │   └── requirements.txt
│   │   └── monitoring/
│   │       ├── main.tf          # Alerts, dashboards
│   │       └── variables.tf
│   ├── environments/
│   │   ├── dev/
│   │   │   ├── main.tf
│   │   │   ├── terraform.tfvars
│   │   │   └── backend.tf
│   │   └── prod/
│   │       ├── main.tf
│   │       ├── terraform.tfvars
│   │       └── backend.tf
│   └── scripts/
│       ├── init-terraform.sh
│       └── deploy.sh
│
├── docs/
│   ├── API.md                   # API documentation
│   ├── SETUP.md                 # Setup instructions
│   ├── SECURITY.md              # Security documentation
│   └── TROUBLESHOOTING.md
│
├── .github/
│   └── workflows/
│       ├── backend-deploy.yml
│       ├── frontend-deploy.yml
│       └── terraform-apply.yml
│
├── PRD.md                       # Product requirements (existing)
├── CLAUDE.md                    # Claude Code guidance (existing)
├── README.md                    # Project README
└── .gitignore
```

## Development Commands

### Backend Development
```bash
# Setup virtual environment
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run locally
uvicorn app.main:app --reload --port 8080

# Run tests
pytest tests/ -v --cov=app

# Type checking
mypy app/

# Linting
ruff check app/
black app/

# Build Docker image
docker build -t ez-vpn-backend .

# Run in Docker
docker run -p 8080:8080 --env-file .env ez-vpn-backend
```

### Frontend Development
```bash
# Setup
cd frontend
npm install

# Run dev server
npm run dev

# Run tests
npm run test
npm run test:ui  # Vitest UI

# Type checking
npm run type-check

# Linting
npm run lint

# Build for production
npm run build

# Preview production build
npm run preview

# Build Docker image
docker build -t ez-vpn-frontend .
```

### Terraform Development
```bash
# Initialize
cd terraform/environments/dev
terraform init

# Plan changes
terraform plan

# Apply changes
terraform apply

# Destroy resources
terraform destroy

# Format code
terraform fmt -recursive

# Validate configuration
terraform validate
```

## Testing Strategy

### Backend Testing
1. **Unit Tests**: Test individual functions (provisioning logic, config generation)
   - Mock GCP APIs using `unittest.mock`
   - Test rate limiting edge cases
   - Validate WireGuard key generation

2. **Integration Tests**: Test API endpoints with test GCP project
   - Use pytest fixtures for test data
   - Test provisioning flow end-to-end
   - Verify Firestore operations

3. **Load Tests**: Use locust or artillery
   - Test 10 concurrent provisioning requests
   - Verify rate limiting under load
   - Test cleanup function performance

### Frontend Testing
1. **Component Tests**: Vitest for React components
   - Test country selector
   - Test QR code display
   - Test config download

2. **E2E Tests**: Playwright or Cypress
   - Test full provisioning flow
   - Test mobile responsiveness
   - Test error handling

3. **Accessibility Tests**: axe-core
   - WCAG AA compliance
   - Screen reader compatibility

### Infrastructure Testing
1. **Terraform Validation**: `terraform validate` and `tflint`
2. **Security Scanning**: `tfsec` for security issues
3. **Cost Estimation**: `infracost` for cost analysis

## CI/CD Pipeline

### Backend Deployment (Cloud Build)
```yaml
# .github/workflows/backend-deploy.yml
steps:
  - Checkout code
  - Run tests
  - Build Docker image
  - Push to Artifact Registry
  - Deploy to Cloud Run
  - Run smoke tests
```

### Frontend Deployment (Cloud Build)
```yaml
# .github/workflows/frontend-deploy.yml
steps:
  - Checkout code
  - Run tests
  - Build Docker image
  - Push to Artifact Registry
  - Deploy to Cloud Run
  - Update Caddy routing
```

### Infrastructure Deployment
```yaml
# .github/workflows/terraform-apply.yml
steps:
  - Checkout code
  - Terraform init
  - Terraform plan
  - Manual approval (production)
  - Terraform apply
```

## Environment Variables

### Backend (.env)
```
GCP_PROJECT_ID=your-project-id
GCP_REGION=us-central1
FIRESTORE_DATABASE=(default)
SECRET_MANAGER_PREFIX=vpn-
RATE_LIMIT_REQUESTS=5
RATE_LIMIT_WINDOW_HOURS=1
LOG_LEVEL=INFO
```

### Frontend (.env)
```
VITE_API_BASE_URL=https://vpn.yourdomain.com/api
VITE_ENVIRONMENT=production
```

## Git Workflow

1. **Branch Naming**: 
   - `feature/description` (new features)
   - `fix/description` (bug fixes)
   - `infra/description` (infrastructure changes)

2. **Commit Messages**: Conventional Commits format
   - `feat: add WireGuard key generation`
   - `fix: resolve rate limiting bypass`
   - `infra: add Cloud Scheduler for cleanup`

3. **Pull Requests**: 
   - Must pass all tests
   - Require code review
   - Squash and merge to main

## Security Checklist

Before merging any code:
- [ ] No hardcoded secrets or API keys
- [ ] Input validation on all endpoints
- [ ] Rate limiting tested
- [ ] HTTPS enforced
- [ ] CORS configured correctly
- [ ] Security headers present
- [ ] Dependencies up to date (no known vulnerabilities)
- [ ] Secrets in Secret Manager only
