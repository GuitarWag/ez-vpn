# EZ-VPN Technology Stack

This document defines the exact technologies, libraries, and versions used in the EZ-VPN project. **Follow this stack precisely** to ensure compatibility and avoid dependency conflicts.

---

## Project Type
**VPN-as-a-Service Platform** - Provisions temporary WireGuard VPN servers across 11 GCP regions with 24-hour auto-cleanup.

---

## Frontend Technologies

### Core Framework
- **React 18.2+** - Modern UI library with hooks and concurrent features
  - Why: Industry standard, excellent mobile support, large ecosystem
  - Concurrent rendering for smooth UX during provisioning waits

### Build Tool
- **Vite 5.0+** - Next-generation frontend build tool
  - Why: 10-100x faster than Create React App
  - Hot Module Replacement (HMR) for instant dev feedback
  - Optimized production builds with code splitting

### Styling
- **Tailwind CSS 3.4+** - Utility-first CSS framework
  - Why: Rapid mobile-first development
  - Built-in responsive design
  - Minimal CSS bundle size with tree-shaking
  - Dark mode support (future feature)

### State Management
- **React Context API** - Built-in state management
  - Why: Simple needs (provisioning state, timer), no Redux overhead
  - Use Zustand 4.4+ if complexity grows in Phase 2+

### QR Code Generation
- **qrcode.react 3.1+** - React component for QR codes
  - Why: WireGuard mobile apps scan QR codes for configuration
  - SVG output for crisp display on any screen
  - Configurable error correction (level H for damaged scans)

### HTTP Client
- **Axios 1.6+** - Promise-based HTTP client
  - Why: Better error handling than fetch
  - Request/response interceptors for auth (future)
  - Automatic JSON transformation

### Client-Side Crypto
- **Web Crypto API** (browser built-in) - For WireGuard key generation
  - Why: Native, secure, no external dependencies
  - Alternative: `wireguard-tools` npm package if needed

### Testing
- **Vitest 1.0+** - Vite-native unit test framework
  - Why: Same config as Vite, faster than Jest
  - **@testing-library/react 14+** - Component testing
  - **Playwright 1.40+** - E2E testing (QR code scanning, mobile views)

### TypeScript
- **TypeScript 5.3+** - Static typing
  - Why: Catch errors at compile time, better IDE support
  - Strict mode enabled
  - Type-safe API client

---

## Backend Technologies

### Runtime & Framework
- **Python 3.11+** - Modern Python with performance improvements
  - Why: Excellent GCP SDK support, FastAPI compatibility
  - Type hints for code quality
  - 10-60% faster than Python 3.10

- **FastAPI 0.108+** - Modern async web framework
  - Why: Automatic OpenAPI docs, async/await support
  - Pydantic validation (type-safe requests)
  - 20-50x faster than Flask

### Async Runtime
- **Uvicorn 0.25+** - ASGI server
  - Why: Production-ready async server for FastAPI
  - With `uvloop` for 2-4x performance boost

### GCP SDKs
- **google-cloud-compute 1.15+** - Compute Engine API
  - Why: Provision/delete VPN instances
  - List instances for quota checks

- **google-cloud-firestore 2.14+** - Cloud Firestore client
  - Why: Store instance metadata (ID, region, expiration)
  - Query expired instances for cleanup

- **google-cloud-secret-manager 2.17+** - Secret Manager API
  - Why: Store WireGuard server private keys securely
  - Auto-delete secrets with instances

### WireGuard
- **WireGuard Tools** (system binary: `wg`)
  - Why: Generate server key pairs via subprocess
  - Standard tool, no Python library needed
  - Install: `apt-get install wireguard-tools`

### Rate Limiting
- **slowapi 0.1.9** - Rate limiting for FastAPI
  - Why: Simple decorator-based rate limiting
  - Based on Flask-Limiter (battle-tested)
  - In-memory storage (upgrade to Redis in Phase 2+ if needed)

### Validation & Serialization
- **Pydantic 2.5+** - Data validation (built into FastAPI)
  - Why: Type-safe request/response models
  - Automatic JSON serialization
  - Custom validators for WireGuard keys

### Testing
- **pytest 7.4+** - Testing framework
  - **pytest-asyncio 0.21+** - Async test support
  - **pytest-cov 4.1+** - Coverage reporting
  - **pytest-mock 3.12+** - Mocking GCP APIs

### Linting & Formatting
- **Ruff 0.1+** - Fast Python linter (replaces flake8, isort, black)
  - Why: 10-100x faster than existing tools
  - All-in-one (linting + formatting)
- **mypy 1.7+** - Static type checker

---

## Infrastructure Technologies

### Infrastructure as Code
- **Terraform 1.6+** - Infrastructure provisioning
  - Why: Industry standard, GCP provider maturity
  - State management via GCS backend
  - Modules for reusable components

- **Terraform GCP Provider 5.0+**
  - Why: Full GCP resource support
  - VPC, Compute Engine, Cloud Run, Firestore

### Load Balancer
- **e2-micro VM** - Always-on entry point
  - Why: Cheapest ($6.11/month), sufficient for reverse proxy
  - 2 vCPUs, 1GB RAM

- **Caddy 2.7+** - Reverse proxy and web server
  - Why: Automatic HTTPS (Let's Encrypt)
  - Simple configuration (Caddyfile)
  - HTTP/3 support (QUIC)
  - Better than nginx for small projects (less config)

- **CrowdSec 1.5+** - IDS/IPS for DDoS protection
  - Why: Community-driven threat intelligence
  - Automatic ban of malicious IPs
  - Caddy integration via bouncer plugin

### VPN Instances
- **e2-micro VMs** - On-demand VPN servers
  - Why: Cost-efficient ($0.00633/hour)
  - Sufficient for WireGuard (lightweight)

- **WireGuard** - VPN protocol
  - Why: Modern, fast, simple (~4K lines of code vs 70K+ for OpenVPN)
  - Better mobile battery life
  - Native apps for iOS/Android
  - Crypto: ChaCha20, Curve25519, BLAKE2s

### GCP Services
- **Cloud Run** - Serverless containers
  - Why: Auto-scaling, pay-per-use
  - No server management
  - Deploy frontend and backend separately

- **Cloud Firestore** - NoSQL database
  - Why: Serverless, auto-scaling
  - Strong consistency
  - Free tier: 1GB, 50K reads/day, 20K writes/day

- **Secret Manager** - Secure secret storage
  - Why: Encrypted at rest and in transit
  - IAM-controlled access
  - Automatic secret versioning

- **Cloud Scheduler** - Cron jobs
  - Why: Managed cron service
  - Trigger cleanup function hourly

- **Cloud Functions** - Serverless functions
  - Why: Run cleanup logic without managing servers
  - Python 3.11 runtime

- **Cloud Build** - CI/CD
  - Why: Native GCP integration
  - Docker image building
  - Deploy to Cloud Run

- **Artifact Registry** - Docker image storage
  - Why: Private Docker registry
  - Vulnerability scanning
  - Geo-replication

### Monitoring & Observability
- **Cloud Monitoring** - Metrics and dashboards
  - Why: Native GCP integration
  - Pre-built GCE/Cloud Run dashboards
  - Custom metrics for cost tracking

- **Cloud Logging** - Centralized logging
  - Why: Automatic log collection from all GCP services
  - Structured logging with JSON
  - 7-day retention (free tier)

---

## Development Tools

### Version Control
- **Git 2.40+** - Version control
- **GitHub** - Repository hosting
  - Why: Industry standard, excellent Actions for CI/CD
  - Private repos for secrets

### Containerization
- **Docker 24.0+** - Container runtime
  - Why: Local development parity with production
  - Multi-stage builds for small images

- **Docker Compose 2.23+** - Local orchestration
  - Why: Simple multi-container setup for dev
  - Define frontend + backend + emulators

### Local Development
- **GCP Emulators** (optional for offline dev)
  - Firestore Emulator: `gcloud emulators firestore start`
  - Why: Test without real GCP costs

### Code Editors
- **VS Code** (recommended) - IDE
  - Extensions: Python, TypeScript, Terraform, Docker
- **PyCharm / WebStorm** (alternatives)

### Package Managers
- **npm 10+** or **pnpm 8+** - Frontend package management
  - Why: pnpm is faster and saves disk space
- **pip 23+** - Python package management
- **Poetry 1.7+** (alternative to pip+venv)
  - Why: Better dependency resolution, lock file

---

## Production Environment

### Container Images
- **Frontend Base Image**: `node:20-alpine`
  - Why: Minimal size (~100MB vs ~1GB for node:20)
  - Production build served via nginx

- **Backend Base Image**: `python:3.11-slim`
  - Why: Smaller than full python:3.11 (~150MB vs ~1GB)
  - Includes only essential system packages

### OS for Compute Engine
- **Debian 12 (Bookworm)** or **Ubuntu 22.04 LTS**
  - Why: WireGuard in mainline kernel (5.6+)
  - Shielded VM support
  - Long-term support

---

## Security Stack

### TLS/SSL
- **Let's Encrypt** - Free SSL certificates
  - Why: Automatic renewal via Caddy
  - Trusted by all browsers

- **TLS 1.3** - Latest TLS protocol
  - Why: Faster handshake, better security
  - Enforced by Caddy

### Encryption
- **WireGuard Crypto**:
  - ChaCha20 - Symmetric encryption
  - Curve25519 - ECDH key exchange
  - BLAKE2s - Hashing
  - Poly1305 - Authentication

### Secrets Management
- **GCP Secret Manager** - Secure storage
- **Environment Variables** - Runtime config
  - Never commit `.env` to git
  - Use `.env.example` as template

### Security Scanning
- **Snyk** or **Trivy** - Container vulnerability scanning
  - Why: Detect CVEs in base images and dependencies

---

## Multi-Region Support

### Supported GCP Regions (11 total)
| Country | Region | City | Egress Cost |
|---------|--------|------|-------------|
| Brazil | southamerica-east1 | São Paulo | $0.15/GB |
| USA (East) | us-east1 | South Carolina | $0.12/GB |
| USA (West) | us-west1 | Oregon | $0.12/GB |
| Canada | northamerica-northeast1 | Montreal | $0.12/GB |
| UK | europe-west2 | London | $0.12/GB |
| Germany | europe-west3 | Frankfurt | $0.12/GB |
| France | europe-west9 | Paris | $0.12/GB |
| India | asia-south1 | Mumbai | $0.12/GB |
| Singapore | asia-southeast1 | Singapore | $0.12/GB |
| Japan | asia-northeast1 | Tokyo | $0.14/GB |
| Australia | australia-southeast1 | Sydney | $0.19/GB |

---

## Dependencies Lock Files

### Frontend (package.json + package-lock.json)
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "qrcode.react": "^3.1.0",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.0",
    "vite": "^5.0.0",
    "typescript": "^5.3.0",
    "@types/react": "^18.2.0",
    "tailwindcss": "^3.4.0",
    "vitest": "^1.0.0",
    "playwright": "^1.40.0"
  }
}
```

### Backend (requirements.txt)
```txt
fastapi==0.108.0
uvicorn[standard]==0.25.0
google-cloud-compute==1.15.0
google-cloud-firestore==2.14.0
google-cloud-secret-manager==2.17.0
pydantic==2.5.0
slowapi==0.1.9
python-dotenv==1.0.0

# Dev dependencies
pytest==7.4.0
pytest-asyncio==0.21.0
pytest-cov==4.1.0
pytest-mock==3.12.0
ruff==0.1.0
mypy==1.7.0
```

---

## Version Constraints

**Critical**: Always use version ranges in package files:
- `^` (caret): Minor updates allowed (e.g., `^1.6.0` → 1.6.x, 1.7.x OK, 2.x NOT OK)
- `~` (tilde): Patch updates only (e.g., `~1.6.0` → 1.6.x OK, 1.7.x NOT OK)

**Lock files** (package-lock.json, requirements.txt with `==`):
- Pin exact versions for reproducible builds
- Update intentionally with `npm update` or `pip install -U`

---

## Upgrade Strategy

**When to upgrade**:
- Security vulnerabilities (immediate)
- Major new features needed
- After phase completion (not mid-phase)

**How to upgrade**:
1. Update one dependency at a time
2. Run full test suite
3. Test locally in Docker
4. Deploy to staging first
5. Monitor for 24 hours before prod

---

## Technology Rationale Summary

| Choice | Why Not Alternative? |
|--------|---------------------|
| FastAPI | Flask too slow, Django too heavy |
| React | Vue/Angular less job market demand |
| Vite | CRA slow, Webpack complex config |
| WireGuard | OpenVPN complex, slower, bigger |
| Caddy | nginx harder to configure HTTPS |
| Terraform | CloudFormation vendor lock-in |
| Cloud Run | GKE overkill for this scale |
| Firestore | PostgreSQL requires server management |
| Tailwind | Bootstrap dated, CSS-in-JS slower |

---

**Last Updated**: 2024-12-28
**Project Phase**: Pre-implementation
**Review**: Every major phase completion
