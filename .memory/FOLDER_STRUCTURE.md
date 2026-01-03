# EZ-VPN Folder Structure

This document defines the complete project structure for EZ-VPN. **Follow this organization precisely** to maintain consistency and enable AI agents to navigate the codebase efficiently.

---

## Project Root Structure

```
ez-vpn/
├── backend/                    # Python FastAPI backend
├── frontend/                   # React Vite frontend
├── terraform/                  # Infrastructure as code
├── docs/                       # Project documentation
├── .github/                    # GitHub Actions workflows
├── .memory/                    # Development knowledge base
├── .serena/                    # Serena MCP memories
├── PRD.md                      # Product requirements
├── CLAUDE.md                   # Claude Code guidance
├── README.md                   # Project overview
├── .gitignore                  # Git ignore rules
└── docker-compose.yml          # Local dev environment (optional)
```

---

## Backend Structure (`backend/`)

Complete Python FastAPI backend with Clean Architecture principles.

```
backend/
├── app/
│   ├── __init__.py             # Package marker
│   ├── main.py                 # FastAPI app entry point, lifespan events
│   ├── config.py               # Environment configuration, settings
│   │
│   ├── api/                    # API layer (routes/controllers)
│   │   ├── __init__.py
│   │   ├── deps.py             # Dependency injection (rate limiter, clients)
│   │   ├── v1/                 # API version 1
│   │   │   ├── __init__.py
│   │   │   ├── provision.py   # POST /api/v1/vpn/provision
│   │   │   ├── status.py      # GET /api/v1/vpn/status/{instance_id}
│   │   │   ├── regions.py     # GET /api/v1/vpn/regions
│   │   │   └── delete.py      # DELETE /api/v1/vpn/{instance_id}
│   │
│   ├── services/               # Business logic layer
│   │   ├── __init__.py
│   │   ├── provisioning.py    # GCP Compute Engine provisioning logic
│   │   ├── wireguard.py       # WireGuard key generation, config generation
│   │   ├── firestore.py       # Firestore database operations
│   │   ├── secret_manager.py  # GCP Secret Manager operations
│   │   └── rate_limiter.py    # Rate limiting logic
│   │
│   ├── models/                 # Pydantic models (request/response)
│   │   ├── __init__.py
│   │   ├── request.py         # API request models (ProvisionRequest)
│   │   ├── response.py        # API response models (ProvisionResponse)
│   │   └── firestore.py       # Firestore document models
│   │
│   ├── core/                   # Core/shared modules
│   │   ├── __init__.py
│   │   ├── constants.py       # Region mapping, config constants
│   │   ├── errors.py          # Custom exception classes
│   │   └── logging.py         # Structured logging setup
│   │
│   └── utils/                  # Utility functions
│       ├── __init__.py
│       └── validators.py      # WireGuard key validation, country validation
│
├── tests/                      # Test suite
│   ├── __init__.py
│   ├── conftest.py            # pytest fixtures (mock GCP clients)
│   ├── unit/                  # Unit tests (test individual functions)
│   │   ├── __init__.py
│   │   ├── test_wireguard.py # Test key generation, config generation
│   │   ├── test_validators.py# Test validation logic
│   │   └── test_rate_limiter.py
│   └── integration/           # Integration tests (test API endpoints)
│       ├── __init__.py
│       ├── test_provision_api.py
│       └── test_status_api.py
│
├── scripts/                   # Helper scripts
│   ├── cleanup_test_instances.py  # Manual cleanup for dev/test
│   └── local_setup.sh         # Local environment setup
│
├── Dockerfile                 # Production Docker image
├── Dockerfile.dev             # Development Docker image (with hot reload)
├── requirements.txt           # Production dependencies
├── requirements-dev.txt       # Development dependencies
├── .env.example               # Environment variables template
├── pytest.ini                 # pytest configuration
├── ruff.toml                  # Ruff linter configuration
└── README.md                  # Backend-specific documentation
```

### Backend File Responsibilities

#### `main.py` - Application Entry Point
```python
from fastapi import FastAPI
from app.api.v1 import provision, status, regions, delete

app = FastAPI(title="EZ-VPN API", version="1.0.0")

# Include routers
app.include_router(provision.router, prefix="/api/v1/vpn", tags=["VPN"])
app.include_router(status.router, prefix="/api/v1/vpn", tags=["VPN"])
app.include_router(regions.router, prefix="/api/v1/vpn", tags=["VPN"])
app.include_router(delete.router, prefix="/api/v1/vpn", tags=["VPN"])

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

#### `services/provisioning.py` - Core Provisioning Logic
- Validate country and check rate limits
- Map country to GCP region
- Generate WireGuard server keys
- Provision Compute Engine instance
- Store keys in Secret Manager
- Save metadata to Firestore
- Return provisioning result

#### `services/wireguard.py` - WireGuard Operations
- `generate_server_keypair()` - Create server keys via subprocess
- `generate_client_config()` - Build WireGuard .conf file
- `validate_public_key()` - Verify key format (base64, 44 chars)

---

## Frontend Structure (`frontend/`)

React TypeScript application with Vite.

```
frontend/
├── public/                    # Static assets
│   ├── favicon.ico
│   └── robots.txt
│
├── src/
│   ├── main.tsx              # React app entry point
│   ├── App.tsx               # Root component, routing
│   ├── index.css             # Global styles (Tailwind imports)
│   │
│   ├── components/           # React components
│   │   ├── layout/           # Layout components
│   │   │   ├── Header.tsx
│   │   │   ├── Footer.tsx
│   │   │   └── Layout.tsx
│   │   ├── vpn/             # VPN-specific components
│   │   │   ├── CountrySelector.tsx   # Dropdown with 11 countries
│   │   │   ├── ProvisionButton.tsx   # Provision VPN button
│   │   │   ├── QRCodeDisplay.tsx     # QR code for mobile
│   │   │   ├── ConfigDownload.tsx    # Download .conf button
│   │   │   ├── ExpirationTimer.tsx   # Countdown timer (24h)
│   │   │   └── StatusIndicator.tsx   # Loading/success/error states
│   │   └── common/          # Reusable components
│   │       ├── ErrorMessage.tsx
│   │       ├── LoadingSpinner.tsx
│   │       └── CopyToClipboard.tsx
│   │
│   ├── pages/               # Page components
│   │   ├── HomePage.tsx     # Landing page
│   │   ├── ProvisionPage.tsx # VPN provisioning page
│   │   ├── ConfigPage.tsx   # Display config after provisioning
│   │   ├── PrivacyPage.tsx  # Privacy policy
│   │   └── FAQPage.tsx      # FAQ
│   │
│   ├── hooks/               # Custom React hooks
│   │   ├── useProvision.ts  # Hook for provisioning API call
│   │   ├── useStatus.ts     # Hook for polling instance status
│   │   └── useTimer.ts      # Hook for expiration countdown
│   │
│   ├── services/            # API client services
│   │   └── api.ts           # Axios client, API functions
│   │
│   ├── utils/               # Utility functions
│   │   ├── wireguard.ts     # Client-side WireGuard key generation
│   │   ├── qrcode.ts        # QR code generation helpers
│   │   └── format.ts        # Date/time formatting
│   │
│   ├── types/               # TypeScript type definitions
│   │   ├── api.ts           # API request/response types
│   │   └── vpn.ts           # VPN-related types
│   │
│   └── assets/              # Images, icons
│       ├── logo.svg
│       └── country-flags/   # Flag icons for countries
│
├── tests/                   # Test files
│   ├── setup.ts             # Vitest setup
│   ├── components/          # Component tests
│   └── e2e/                 # Playwright E2E tests
│
├── Dockerfile              # Production build
├── package.json            # Dependencies
├── package-lock.json       # Dependency lock file
├── tsconfig.json           # TypeScript configuration
├── vite.config.ts          # Vite configuration
├── tailwind.config.js      # Tailwind CSS configuration
├── postcss.config.js       # PostCSS configuration
├── .env.example            # Environment variables template
└── README.md               # Frontend-specific documentation
```

### Frontend File Responsibilities

#### `services/api.ts` - API Client
```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080/api/v1',
  timeout: 180000, // 3 minutes for provisioning
});

export const provisionVPN = async (country: string, clientPublicKey: string) => {
  const response = await api.post('/vpn/provision', { country, client_public_key: clientPublicKey });
  return response.data;
};
```

#### `hooks/useProvision.ts` - Provisioning Hook
```typescript
import { useState } from 'react';
import { provisionVPN } from '../services/api';

export const useProvision = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const provision = async (country: string, clientPublicKey: string) => {
    setLoading(true);
    setError(null);
    try {
      const result = await provisionVPN(country, clientPublicKey);
      return result;
    } catch (err: any) {
      setError(err.response?.data?.message || 'Provisioning failed');
      throw err;
    } finally {
      setLoading(false);
    }
  };

  return { provision, loading, error };
};
```

---

## Terraform Structure (`terraform/`)

Infrastructure as Code organization.

```
terraform/
├── modules/                   # Reusable Terraform modules
│   ├── load-balancer/        # Load balancer e2-micro with Caddy/CrowdSec
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   └── startup-scripts/
│   │       ├── caddy-setup.sh     # Install and configure Caddy
│   │       └── crowdsec-setup.sh  # Install and configure CrowdSec
│   │
│   ├── cloud-run/            # Cloud Run services (frontend + backend)
│   │   ├── main.tf           # Define Cloud Run services
│   │   ├── variables.tf
│   │   └── outputs.tf
│   │
│   ├── vpn-instance-template/# VPN instance template (not provisioned by Terraform)
│   │   ├── main.tf           # Template for backend to use
│   │   ├── variables.tf
│   │   └── startup-scripts/
│   │       └── wireguard-install.sh  # Install and configure WireGuard
│   │
│   ├── firestore/            # Firestore database setup
│   │   ├── main.tf
│   │   └── variables.tf
│   │
│   ├── cleanup-function/     # Cloud Function for cleanup
│   │   ├── main.tf           # Cloud Function + Cloud Scheduler
│   │   ├── variables.tf
│   │   ├── function/         # Python Cloud Function code
│   │   │   ├── main.py
│   │   │   └── requirements.txt
│   │   └── outputs.tf
│   │
│   ├── monitoring/           # Monitoring dashboards and alerts
│   │   ├── main.tf           # Cloud Monitoring setup
│   │   ├── dashboards.tf     # Dashboard definitions
│   │   ├── alerts.tf         # Alert policies
│   │   └── variables.tf
│   │
│   └── networking/           # VPC and firewall rules
│       ├── main.tf           # VPC, subnets, firewall
│       ├── variables.tf
│       └── outputs.tf
│
├── environments/             # Environment-specific configurations
│   ├── dev/
│   │   ├── main.tf           # Call modules with dev params
│   │   ├── terraform.tfvars  # Dev-specific variable values
│   │   ├── backend.tf        # GCS state backend for dev
│   │   └── providers.tf      # GCP provider configuration
│   │
│   └── prod/
│       ├── main.tf           # Call modules with prod params
│       ├── terraform.tfvars  # Prod-specific variable values
│       ├── backend.tf        # GCS state backend for prod
│       └── providers.tf      # GCP provider configuration
│
├── scripts/                  # Helper scripts
│   ├── init-terraform.sh     # Initialize Terraform state bucket
│   ├── deploy-dev.sh         # Deploy to dev environment
│   └── deploy-prod.sh        # Deploy to prod environment
│
└── README.md                 # Terraform-specific documentation
```

---

## Documentation Structure (`docs/`)

```
docs/
├── API.md                    # API documentation (endpoints, examples)
├── SETUP.md                  # Development setup instructions
├── DEPLOYMENT.md             # Production deployment guide
├── SECURITY.md               # Security documentation and audit results
├── TROUBLESHOOTING.md        # Common issues and solutions
├── ARCHITECTURE.md           # System architecture diagrams
└── COST_ANALYSIS.md          # Detailed cost breakdown
```

---

## GitHub Actions Structure (`.github/`)

```
.github/
└── workflows/
    ├── backend-test.yml      # Run backend tests on PR
    ├── backend-deploy.yml    # Deploy backend to Cloud Run
    ├── frontend-test.yml     # Run frontend tests on PR
    ├── frontend-deploy.yml   # Deploy frontend to Cloud Run
    ├── terraform-plan.yml    # Terraform plan on PR
    └── terraform-apply.yml   # Terraform apply on merge to main
```

---

## Decision Guide: Where to Put New Code

### Adding a New API Endpoint
1. Create route handler in `backend/app/api/v1/new_endpoint.py`
2. Create Pydantic models in `backend/app/models/request.py` and `response.py`
3. Implement business logic in `backend/app/services/new_service.py`
4. Add tests in `backend/tests/integration/test_new_endpoint.py`
5. Include router in `backend/app/main.py`

### Adding a New React Component
1. Determine category: `layout/`, `vpn/`, or `common/`
2. Create component in `frontend/src/components/{category}/ComponentName.tsx`
3. If stateful, create custom hook in `frontend/src/hooks/useComponentName.ts`
4. Add tests in `frontend/tests/components/test_ComponentName.spec.tsx`

### Adding a New Infrastructure Component
1. Create module in `terraform/modules/new-component/`
2. Include in environment configs: `terraform/environments/dev/main.tf`
3. Document in `terraform/modules/new-component/README.md`

### Adding a Utility Function
- **Backend**: `backend/app/utils/{category}.py` (create new file if needed)
- **Frontend**: `frontend/src/utils/{category}.ts`
- **Never** create generic `utils.py` or `helpers.ts` - be specific!

---

## File Naming Conventions

### Backend (Python)
- Files: `snake_case.py` (e.g., `provisioning.py`, `rate_limiter.py`)
- Classes: `PascalCase` (e.g., `ProvisionRequest`, `VPNService`)
- Functions: `snake_case` (e.g., `provision_instance`, `generate_keypair`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `MAX_INSTANCES`, `REGION_MAPPING`)

### Frontend (TypeScript)
- Component files: `PascalCase.tsx` (e.g., `CountrySelector.tsx`)
- Non-component files: `camelCase.ts` (e.g., `api.ts`, `wireguard.ts`)
- Types/Interfaces: `PascalCase` (e.g., `ProvisionResponse`, `VPNConfig`)
- Functions: `camelCase` (e.g., `provisionVPN`, `generateQRCode`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `API_BASE_URL`)

### Terraform
- Files: `kebab-case.tf` (e.g., `load-balancer.tf`, `cloud-run.tf`)
- Resources: `snake_case` (e.g., `google_compute_instance.vpn_server`)
- Variables: `snake_case` (e.g., `project_id`, `region_name`)

---

## Code Organization Principles

1. **Single Responsibility**: Each file has one clear purpose
2. **Dependency Direction**: API → Services → Utils (never reverse)
3. **No Circular Dependencies**: If you need circular imports, refactor
4. **Small Files**: Max 200 lines per file (split if larger)
5. **Co-locate Tests**: Test files mirror source structure
6. **Explicit Exports**: Never use `from module import *`

---

## Forbidden Patterns

❌ **DO NOT CREATE**:
- `utils/` or `helpers/` folders at root (too generic)
- `common/` folders for shared code (be specific instead)
- Files named `misc.py`, `temp.py`, `test.py` at root
- Nested folders >4 levels deep

✅ **DO INSTEAD**:
- `utils/validators.py` - Specific purpose
- `core/constants.py` - Shared constants
- Flat structure with clear names

---

**Last Updated**: 2024-12-28
**Review**: When adding new major components
