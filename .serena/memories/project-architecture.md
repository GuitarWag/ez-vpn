# EZ-VPN Project Architecture

## System Overview
VPN-as-a-Service platform that provisions temporary WireGuard VPN servers across 11 GCP regions. Privacy-focused (zero-log), mobile-friendly (QR code configs), with 24-hour auto-cleanup.

## Core Components

### 1. Frontend Layer (React + Cloud Run)
- **Technology**: React 18, Vite, Tailwind CSS, qrcode.react
- **Responsibilities**: Country selection, QR code display, config download
- **Deployment**: Cloud Run container, serverless auto-scaling
- **Key Files**: Will be in `frontend/src/` directory
- **Mobile-First**: Responsive design, QR code scanning on iOS/Android

### 2. Backend API (FastAPI + Cloud Run)
- **Technology**: Python 3.11, FastAPI, google-cloud-compute SDK
- **Responsibilities**: Instance provisioning, WireGuard config generation, rate limiting
- **Deployment**: Cloud Run container
- **Key Files**: Will be in `backend/app/` directory
- **Async Operations**: Provisioning is async, returns immediately with status

### 3. Infrastructure Layer (Terraform)
- **Load Balancer**: e2-micro VM with Caddy (reverse proxy) + CrowdSec (DDoS protection)
- **VPN Instances**: On-demand e2-micro VMs with WireGuard, auto-destroy after 24h
- **Networking**: Isolated VPC per instance, firewall rules (UDP 51820 only)
- **Key Files**: Will be in `terraform/modules/` directory

### 4. Data Layer
- **Firestore**: Instance metadata (ID, region, IP, keys, expiration)
- **Secret Manager**: Temporary storage of WireGuard server private keys
- **Cloud Storage**: Static assets (optional)

### 5. Automation Layer
- **Cloud Scheduler**: Hourly cleanup trigger
- **Cloud Functions**: Cleanup logic (delete expired instances)
- **Cloud Build**: CI/CD for frontend, backend, infrastructure

## Multi-Region Architecture
Supports 11 GCP regions with country-to-region mapping:
- South America: Brazil (southamerica-east1)
- North America: USA East (us-east1), USA West (us-west1), Canada (northamerica-northeast1)
- Europe: UK (europe-west2), Germany (europe-west3), France (europe-west9)
- Asia: India (asia-south1), Singapore (asia-southeast1), Japan (asia-northeast1)
- Oceania: Australia (australia-southeast1)

## Data Flow

### Provisioning Flow
1. User selects country → Frontend generates WireGuard key pair (client-side)
2. Frontend calls `POST /api/vpn/provision` with country + client public key
3. Backend validates, checks rate limits, maps country to GCP region
4. Backend provisions Compute Engine instance with WireGuard startup script
5. Backend stores server private key in Secret Manager
6. Backend creates Firestore record with metadata and 24h expiration
7. Backend returns server public key + external IP + full config
8. Frontend displays QR code and downloadable .conf file

### Cleanup Flow
1. Cloud Scheduler triggers hourly
2. Cloud Function queries Firestore for `expires_at < now()`
3. Deletes Compute Engine instances
4. Deletes Secret Manager secrets
5. Updates Firestore status to "deleted"

## Security Architecture

### Defense in Depth
1. **Edge**: CrowdSec + Cloud Armor (DDoS protection, rate limiting)
2. **Network**: VPC firewalls, UDP 51820 only, no public SSH
3. **Application**: Input validation, HTTPS only, CORS restrictions
4. **Data**: Zero-log policy, minimal metadata, auto-deletion
5. **Encryption**: WireGuard (ChaCha20), TLS 1.3 for HTTPS

### Key Security Principles
- **Zero-Knowledge**: No user accounts, no tracking, no logging
- **Client-Side Keys**: Private keys never transmitted
- **Isolation**: Each VPN instance in separate subnet
- **Immutability**: Instances never updated, only replaced
- **Least Privilege**: Minimal IAM permissions, Shielded VMs

## Performance Targets
- Provisioning: <3 minutes (95th percentile)
- API response: <500ms (excluding provisioning wait)
- Frontend load: <2 seconds
- Cleanup success: 100%
- Provisioning success: >95%

## Cost Constraints
- Fixed monthly: ~$15-25 (load balancer + static IP)
- Per session: ~$0.24 (24h instance + network egress)
- Hard cap: 100 concurrent instances globally
- Alerts: $50 and $100 thresholds
