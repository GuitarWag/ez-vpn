# Product Requirements Document: VPN-as-a-Service Platform

**Version:** 1.0  
**Date:** December 27, 2024  
**Author:** Wagner  
**Status:** Draft

---

## 1. Executive Summary

### 1.1 Product Overview
A self-service VPN provisioning platform that allows users to instantly deploy temporary VPN servers in multiple geographic regions. The service automatically provisions on-demand Compute Engine instances running WireGuard VPN, provides mobile-friendly configuration, and auto-destroys resources after 24 hours.

### 1.2 Business Objectives
- Demonstrate cloud automation and infrastructure-as-code expertise for portfolio
- Showcase GCP proficiency with multi-region architecture
- Display full-stack capabilities (React, Cloud Run, Terraform, networking)
- Provide free, privacy-focused VPN service for users
- Demonstrate security best practices in cloud environments

### 1.3 Success Metrics
- Successful provisioning rate: >95%
- Average provisioning time: <3 minutes
- Instance cleanup success rate: 100%
- Mobile configuration success rate: >90%
- Uptime for load balancer/frontend: >99.5%
- Cost per VPN session: <$0.20

---

## 2. Product Features

### 2.1 Core Features

#### F1: Multi-Region VPN Provisioning
**Description:** Users can select from 10 global regions and receive a dedicated VPN instance.

**User Story:** As a user, I want to select my preferred country/region so that I can get optimal VPN performance and access geo-restricted content.

**Acceptance Criteria:**
- Country selector displays 10+ options with flags and latency estimates
- Backend maps countries to appropriate GCP regions
- Single user can have maximum 1 active VPN at a time
- Provisioning completes within 3 minutes
- User receives clear error messages if provisioning fails

**Supported Countries → Regions:**
| Country | GCP Region | Location |
|---------|------------|----------|
| Brazil | southamerica-east1 | São Paulo |
| USA (East) | us-east1 | South Carolina |
| USA (West) | us-west1 | Oregon |
| Germany | europe-west3 | Frankfurt |
| UK | europe-west2 | London |
| France | europe-west9 | Paris |
| Singapore | asia-southeast1 | Singapore |
| Japan | asia-northeast1 | Tokyo |
| Australia | australia-southeast1 | Sydney |
| India | asia-south1 | Mumbai |
| Canada | northamerica-northeast1 | Montreal |

#### F2: Mobile-First Configuration
**Description:** Generate WireGuard configurations optimized for mobile devices with QR code support.

**User Story:** As a mobile user, I want to scan a QR code to configure my VPN so that I don't need to manually type complex configuration details.

**Acceptance Criteria:**
- QR code generated for all WireGuard configurations
- QR code contains complete WireGuard configuration
- Configuration file downloadable for desktop clients
- Configuration tested with iOS WireGuard app
- Configuration tested with Android WireGuard app
- Instructions provided for both platforms

#### F3: Automatic 24-Hour Lifecycle
**Description:** VPN instances automatically delete after 24 hours to manage costs and resources.

**User Story:** As a platform owner, I want instances to auto-delete after 24 hours so that I don't accumulate unnecessary costs.

**Acceptance Criteria:**
- Instance metadata includes expiration timestamp
- Cloud Scheduler triggers cleanup every hour
- Cleanup function deletes instances older than 24 hours
- Firestore records updated after deletion
- Users see countdown timer in UI
- Warning displayed 1 hour before expiration

#### F4: Load Balancing with Security
**Description:** Always-on load balancer with Caddy and CrowdSec for DDoS protection.

**User Story:** As a platform owner, I want protected frontend access so that the service remains available under attack.

**Acceptance Criteria:**
- Caddy configured as reverse proxy to Cloud Run
- CrowdSec installed and monitoring traffic
- Automatic HTTPS with Let's Encrypt
- Rate limiting configured
- Banned IPs automatically blocked
- Monitoring dashboard for attacks

#### F5: Zero-Log Privacy
**Description:** No logging of VPN traffic or user activity.

**User Story:** As a privacy-conscious user, I want assurance that my VPN traffic is not logged so that my browsing remains private.

**Acceptance Criteria:**
- WireGuard configured without logging
- Firestore only stores: instance ID, region, creation time, expiration time
- No user identification required
- No session replay capability
- Clear privacy policy displayed
- Optional: Canary warrant statement

### 2.2 Security Features

#### S1: Encryption in Transit
- WireGuard uses ChaCha20 for encryption
- Curve25519 for key exchange
- BLAKE2s for hashing
- All configuration transfers over HTTPS

#### S2: Network Isolation
- Each VPN instance in isolated network
- Firewall rules restrict to WireGuard port only (51820/UDP)
- No SSH access from public internet
- Management via Cloud Identity-Aware Proxy only

#### S3: Key Management
- Client private keys generated client-side (never transmitted)
- Server keys generated during provisioning
- Keys stored in Secret Manager during instance lifetime
- Keys destroyed with instance deletion
- No key reuse between sessions

#### S4: DDoS Protection
- CrowdSec on load balancer
- Cloud Armor on Cloud Run services
- Rate limiting per IP: 5 provisioning requests/hour
- Automatic ban for abusive patterns

#### S5: DNS Security
- DNS leak protection in WireGuard config
- Cloudflare DNS (1.1.1.1) as default
- DNSCrypt support optional
- DNSSEC validation enabled

#### S6: Kill Switch Configuration
- WireGuard config includes AllowedIPs = 0.0.0.0/0
- Prevents traffic outside VPN tunnel
- Persistent keepalive to maintain connection

#### S7: Perfect Forward Secrecy
- WireGuard rotates keys during session
- Compromise of server doesn't expose past sessions

#### S8: Anti-Fingerprinting
- Randomized instance naming
- No user accounts or persistent identifiers
- Browser fingerprinting countermeasures in frontend

---

## 3. Technical Architecture

### 3.1 System Architecture Diagram

```
                                    ┌─────────────────────┐
                                    │   User Browser      │
                                    │   (Mobile/Desktop)  │
                                    └──────────┬──────────┘
                                               │ HTTPS
                                               ▼
                              ┌────────────────────────────────┐
                              │  Load Balancer (e2-micro)      │
                              │  - Caddy (Reverse Proxy)       │
                              │  - CrowdSec (Security)         │
                              │  - Static External IP          │
                              └────────────┬───────────────────┘
                                           │
                    ┌──────────────────────┼──────────────────────┐
                    │                      │                      │
                    ▼                      ▼                      ▼
         ┌──────────────────┐   ┌──────────────────┐   ┌─────────────────┐
         │  Cloud Run       │   │  Cloud Run       │   │  Cloud Storage  │
         │  (Frontend)      │   │  (Backend API)   │   │  (Static Assets)│
         │  - React App     │   │  - Provisioning  │   │                 │
         │  - QR Generator  │   │  - WireGuard Gen │   │                 │
         └──────────────────┘   └────────┬─────────┘   └─────────────────┘
                                         │
                    ┌────────────────────┼────────────────────┐
                    │                    │                    │
                    ▼                    ▼                    ▼
         ┌──────────────────┐ ┌──────────────────┐ ┌─────────────────┐
         │  Compute Engine  │ │  Firestore       │ │  Secret Manager │
         │  API             │ │  - Instance meta │ │  - Server keys  │
         │  (Provisioning)  │ │  - Expirations   │ │                 │
         └──────────────────┘ └──────────────────┘ └─────────────────┘
                    │
                    ▼
         ┌──────────────────────────────────────────────┐
         │  VPN Instances (On-Demand, Multi-Region)     │
         │                                               │
         │  ┌─────────────┐  ┌─────────────┐           │
         │  │ Brazil      │  │ Germany     │  ...      │
         │  │ e2-micro    │  │ e2-micro    │           │
         │  │ WireGuard   │  │ WireGuard   │           │
         │  └─────────────┘  └─────────────┘           │
         └──────────────────────────────────────────────┘
                    ▲
                    │
         ┌──────────────────────┐
         │  Cloud Scheduler     │
         │  + Cloud Functions   │
         │  (Cleanup - Hourly)  │
         └──────────────────────┘
```

### 3.2 Technology Stack

#### Frontend Layer
| Component        | Technology                                 | Purpose                               |
|------------------|--------------------------------------------|---------------------------------------|
| UI Framework     | React 19                                   | Single-page application               |
| Build Tool       | Vite                                       | Fast development and optimized builds |
| Styling          | Tailwind CSS                               | Responsive, mobile-first design       |
| QR Code          | qrcode.react                               | Generate WireGuard QR codes           |
| HTTP Client      | Axios                                      | API communication                     |
| State Management | Zustand                                    | State without Redux overhead          |
| WireGuard Keygen | libsodium.js (or Web Crypto API)           | Client-side Curve25519 keypair generation |
| Hosting          | Cloud Run with Caddy to serve static build | Serverless container deployment       |
| Base Image       | node:24-alpine                             | Minimal container size                |

#### Backend Layer
| Component         | Technology                   | Purpose                     |
|-------------------|------------------------------|-----------------------------|
| Runtime           | Python 3.11                  | Primary backend language    |
| Framework         | FastAPI                      | Async API framework         |
| WireGuard Library | wireguard-tools (subprocess) | Key generation and config   |
| GCP SDK           | google-cloud-compute         | Instance provisioning       |
| Database          | Cloud Firestore              | NoSQL for instance metadata |
| Secrets           | Secret Manager               | Secure key storage          |
| Container         | python:3.11-slim             | Optimized runtime           |
| Hosting           | Cloud Run                    | Auto-scaling API service    |

#### Infrastructure Layer
| Component     | Technology                        | Purpose                     |
|---------------|-----------------------------------|-----------------------------|
| IaC           | Terraform 1.6+                    | Infrastructure provisioning |
| Load Balancer | e2-micro VM                       | Always-on entry point       |
| Reverse Proxy | Caddy 2.7                         | HTTPS termination, routing  |
| Security      | CrowdSec                          | IDS/IPS for DDoS protection |
| VPN Instances | e2-micro VMs                      | On-demand WireGuard servers |
| VPN Protocol  | WireGuard                         | Modern, fast VPN            |
| Cleanup       | Cloud Scheduler + Cloud Functions | Automated lifecycle         |
| Monitoring    | Cloud Monitoring                  | Metrics and alerting        |
| DNS           | Cloud DNS                         | Domain management           |

#### DevOps & CI/CD
| Component          | Technology                          | Purpose                |
|--------------------|-------------------------------------|------------------------|
| Version Control    | Git + GitHub                        | Source code management |
| CI/CD              | Cloud Build                         | Automated deployments  |
| Container Registry | Artifact Registry                   | Docker image storage   |
| Secrets in CI      | Secret Manager                      | CI/CD credentials      |
| Testing            | pytest (backend), Vitest (frontend) | Automated testing      |

### 3.3 Data Models

#### Firestore: vpn_instances Collection
```javascript
{
  "instance_id": "vpn-a7f3c2d1",
  "instance_name": "vpn-a7f3c2d1", 
  "region": "southamerica-east1",
  "zone": "southamerica-east1-a",
  "country": "Brazil",
  "external_ip": "35.198.10.45",
  "server_public_key": "base64_encoded_key",
  "created_at": "2024-12-27T10:30:00Z",
  "expires_at": "2024-12-28T10:30:00Z",
  "status": "running", // running | provisioning | failed | deleted
  "client_ip_address": "192.168.1.100", // For rate limiting
  "provisioning_duration_seconds": 145
}
```

#### Secret Manager: Naming Convention
```
projects/{project-id}/secrets/vpn-{instance-id}-server-key/versions/latest
```

#### WireGuard Server Config (on instance)
```ini
[Interface]
Address = 10.0.0.1/24
ListenPort = 51820
PrivateKey = <server_private_key>
PostUp = iptables -A FORWARD -i wg0 -j ACCEPT; iptables -t nat -A POSTROUTING -o ens4 -j MASQUERADE
PostDown = iptables -D FORWARD -i wg0 -j ACCEPT; iptables -t nat -D POSTROUTING -o ens4 -j MASQUERADE

[Peer]
PublicKey = <client_public_key>
AllowedIPs = 10.0.0.2/32
```

#### WireGuard Client Config (delivered to user)
```ini
[Interface]
PrivateKey = <client_private_key>
Address = 10.0.0.2/24
DNS = 1.1.1.1, 1.0.0.1

[Peer]
PublicKey = <server_public_key>
Endpoint = <instance_external_ip>:51820
AllowedIPs = 0.0.0.0/0, ::/0
PersistentKeepalive = 25
```

### 3.4 API Specification

#### Base URL
```
Production: https://vpn.yourdomain.com/api/v1
Development: http://localhost:8080/api/v1
```

**API Versioning Policy:**
- v1 API frozen after initial launch
- Breaking changes require new version (v2, v3, etc.)
- Deprecated versions supported for 6 months minimum
- Version specified in URL path for clarity

#### Endpoints

**GET /api/v1/health**

Health check endpoint for Cloud Run readiness/liveness probes.

Response (200 - Healthy):
```json
{
  "status": "healthy",
  "checks": {
    "firestore": "connected",
    "compute_api": "available",
    "secret_manager": "available"
  },
  "version": "1.0.0",
  "uptime_seconds": 3600
}
```

Response (503 - Unhealthy):
```json
{
  "status": "unhealthy",
  "checks": {
    "firestore": "timeout",
    "compute_api": "available",
    "secret_manager": "available"
  },
  "degraded_since": "2024-12-28T10:30:00Z"
}
```

**POST /api/v1/vpn/provision**

Request:
```json
{
  "country": "Brazil",
  "client_public_key": "base64_encoded_wireguard_public_key"
}
```

**Request Validation:**
- `client_public_key` MUST be valid Curve25519 public key
- Base64-encoded, exactly 44 characters
- Generated client-side using libsodium.js or Web Crypto API
- Private key NEVER transmitted to server

Response (Success - 201):
```json
{
  "status": "success",
  "instance_id": "vpn-a7f3c2d1",
  "config": {
    "interface": {
      "address": "10.0.0.2/24",
      "dns": ["1.1.1.1", "1.0.0.1"],
      "private_key": "<client_should_provide_this>"
    },
    "peer": {
      "public_key": "server_public_key_base64",
      "endpoint": "35.198.10.45:51820",
      "allowed_ips": ["0.0.0.0/0", "::/0"],
      "persistent_keepalive": 25
    }
  },
  "config_file": "<full_wireguard_config_as_string>",
  "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANS...",
  "expires_at": "2024-12-28T10:30:00Z",
  "region_info": {
    "country": "Brazil",
    "region": "southamerica-east1",
    "city": "São Paulo"
  }
}
```

Response (Error - 429 Rate Limited):
```json
{
  "status": "error",
  "error_code": "RATE_LIMIT_EXCEEDED",
  "message": "You can only provision 5 VPN instances per hour. Please try again in 45 minutes.",
  "retry_after": 2700
}
```

Response (Error - 400 Invalid Country):
```json
{
  "status": "error",
  "error_code": "INVALID_COUNTRY",
  "message": "Country 'Antarctica' is not supported.",
  "supported_countries": ["Brazil", "USA", "Germany", ...]
}
```

Response (Error - 503 Provisioning Failed):
```json
{
  "status": "error",
  "error_code": "PROVISIONING_FAILED",
  "message": "Failed to provision VPN instance in region southamerica-east1. Please try again or select a different region.",
  "instance_id": "vpn-failed-a7f3c2d1"
}
```

**GET /api/v1/vpn/status/{instance_id}**

Response (200):
```json
{
  "status": "running",
  "instance_id": "vpn-a7f3c2d1",
  "external_ip": "35.198.10.45",
  "created_at": "2024-12-27T10:30:00Z",
  "expires_at": "2024-12-28T10:30:00Z",
  "time_remaining_seconds": 82800,
  "region": "southamerica-east1"
}
```

**GET /api/v1/vpn/regions**

Response (200):
```json
{
  "regions": [
    {
      "country": "Brazil",
      "country_code": "BR",
      "region": "southamerica-east1",
      "city": "São Paulo",
      "estimated_latency_ms": null,
      "available": true
    },
    {
      "country": "Germany",
      "country_code": "DE",
      "region": "europe-west3",
      "city": "Frankfurt",
      "estimated_latency_ms": null,
      "available": true
    }
  ]
}
```

**DELETE /api/v1/vpn/{instance_id}** (Optional - Early termination)

Response (200):
```json
{
  "status": "deleted",
  "instance_id": "vpn-a7f3c2d1",
  "message": "VPN instance successfully deleted."
}
```

#### Rate Limiting

Limits enforced per client IP address:

| Endpoint | Limit | Window | Purpose |
|----------|-------|--------|---------|
| POST /api/v1/vpn/provision | 5 requests | 1 hour | Prevent abuse and cost overruns |
| GET /api/v1/vpn/status/{id} | 60 requests | 1 hour | Allow reasonable polling |
| GET /api/v1/vpn/regions | 100 requests | 1 hour | High limit for dropdown population |
| DELETE /api/v1/vpn/{id} | 10 requests | 1 hour | Prevent deletion abuse |
| GET /api/v1/health | Unlimited | - | Monitoring and health checks |

**Implementation:**
- Backend: In-memory rate limiter (or Cloud Memorystore for distributed)
- Edge: Cloud Armor rate limiting as secondary defense
- Response: HTTP 429 with `Retry-After` header
- Logging: All rate limit violations logged for analysis

#### Authentication
- Phase 1: No authentication (anonymous)
- Phase 2+: Optional Firebase Auth for usage tracking

### 3.5 Security Architecture

#### Defense in Depth Layers

**Layer 1: Edge Protection**
- CrowdSec on load balancer detects and blocks malicious IPs
- Cloud Armor on Cloud Run services
- Rate limiting at multiple levels

**Layer 2: Network Security**
- VPC firewall rules restrict traffic
- VPN instances only expose UDP 51820
- No SSH from public internet (IAP only)
- Each instance in isolated subnet

**Layer 3: Application Security**
- Input validation on all API endpoints
- HTTPS only (HSTS headers)
- CORS properly configured
- CSP headers to prevent XSS

**Layer 4: Data Security**
- No logging of VPN traffic
- Minimal metadata storage
- Automatic data deletion after 24h
- Secrets in Secret Manager, never in logs

**Layer 5: Encryption**
- WireGuard end-to-end encryption
- TLS 1.3 for all HTTPS
- Encrypted storage for secrets

#### Firewall Rules

**Load Balancer Instance**
```
Allow: TCP 80, 443 from 0.0.0.0/0 (HTTPS traffic)
Allow: TCP 22 from 35.235.240.0/20 (IAP for management)
Deny: All other inbound
```

**VPN Instances**
```
Allow: UDP 51820 from 0.0.0.0/0 (WireGuard)
Allow: TCP 22 from 35.235.240.0/20 (IAP for management)
Deny: All other inbound
```

**Cloud Run Services**
```
Managed by Cloud Run, protected by Cloud Armor
```

#### Additional Security Enhancements

**S9: IP Reputation Checking**
- Integrate with AbuseIPDB API
- Block provisioning from known malicious IPs
- Optional: Require CAPTCHA for suspicious IPs

**S10: Geoblocking**
- Optional: Block provisioning from high-risk countries
- Based on client IP, not selected region

**S11: Resource Quotas**
- Maximum 10 concurrent instances per region
- Global cap at 100 concurrent instances
- Prevents runaway costs

**S12: Monitoring and Alerting**
- Cloud Monitoring for instance count
- Alert if >50 instances running
- Alert on provisioning failures >10%
- Alert on cleanup failures

**S13: Secure Boot**
- Enable Shielded VM for all instances
- vTPM enabled
- Integrity monitoring enabled

**S14: Immutable Infrastructure**
- VPN instances never updated, only replaced
- Startup scripts from version-controlled repository
- No runtime configuration changes

---

## 4. Implementation Phases

### Phase 1: Foundation & Proof of Concept (Week 1-2)

**Objective:** Validate core provisioning flow with single region

**Deliverables:**
1. Terraform configuration for base infrastructure
2. Load balancer with Caddy + CrowdSec
3. Manual VPN instance provisioning script
4. WireGuard configuration generation
5. Basic cleanup Cloud Function

**Tasks:**

**Infrastructure Setup (Terraform)**
- [ ] Create GCP project and enable APIs
- [ ] Configure Terraform backend (GCS bucket for state)
- [ ] Create VPC network with subnets for each region
- [ ] Define firewall rules
- [ ] Provision load balancer e2-micro instance
- [ ] Reserve static external IP for load balancer
- [ ] Create Cloud Storage bucket for static assets
- [ ] Set up Cloud DNS zone (if using custom domain)

**Load Balancer Configuration**
- [ ] Install Caddy via startup script
- [ ] Configure Caddy as reverse proxy
- [ ] Set up Let's Encrypt automatic HTTPS
- [ ] Install and configure CrowdSec
- [ ] Configure CrowdSec scenarios for web attacks
- [ ] Test CrowdSec blocking functionality
- [ ] Set up monitoring for load balancer

**WireGuard Automation**
- [ ] Create WireGuard server startup script template
- [ ] Implement key generation (server + client)
- [ ] Create configuration file generator
- [ ] Test manual instance provisioning
- [ ] Verify VPN connectivity from test device
- [ ] Test mobile QR code configuration (iOS/Android)
- [ ] Document manual provisioning steps

**Cleanup Automation**
- [ ] Create Firestore database
- [ ] Define instance metadata schema
- [ ] Implement Cloud Function for cleanup
- [ ] Create Cloud Scheduler job (hourly)
- [ ] Test cleanup of expired instances
- [ ] Verify Firestore updates after deletion

**Testing & Validation**
- [ ] Provision test instance in southamerica-east1
- [ ] Verify WireGuard connection works
- [ ] Test mobile configuration (QR code)
- [ ] Verify instance auto-deletes after 24h
- [ ] Load test: 10 concurrent instances
- [ ] Measure provisioning time

**Success Criteria:**
- Manual provisioning completes in <3 minutes
- VPN connection established successfully
- Mobile QR code configuration works on iOS and Android
- Instance cleanup executes successfully
- All firewall rules tested and validated

**Estimated Effort:** 40-50 hours

---

### Phase 2: Backend API Development (Week 3-4)

**Objective:** Build automated provisioning API

**Deliverables:**
1. FastAPI backend service
2. Compute Engine provisioning automation
3. Multi-region support
4. Rate limiting implementation
5. Error handling and logging
6. API documentation

**Tasks:**

**FastAPI Application Setup**
- [ ] Initialize FastAPI project structure
- [ ] Set up virtual environment and dependencies
- [ ] Configure CORS for frontend
- [ ] Implement health check endpoint
- [ ] Set up structured logging
- [ ] Create Dockerfile for Cloud Run
- [ ] Configure Cloud Build for CI/CD

**Provisioning Logic**
- [ ] Implement country → region mapping
- [ ] Create Compute Engine client wrapper
- [ ] Build instance provisioning function
- [ ] Implement WireGuard key generation
- [ ] Create startup script template renderer
- [ ] Implement IP address retrieval
- [ ] Add Firestore instance tracking
- [ ] Implement Secret Manager integration

**API Endpoints**
- [ ] POST /api/vpn/provision
  - Input validation
  - Rate limiting check
  - Instance provisioning
  - Config generation
  - Response formatting
- [ ] GET /api/vpn/status/{instance_id}
  - Instance status lookup
  - Time remaining calculation
- [ ] GET /api/vpn/regions
  - Region metadata
  - Availability checking
- [ ] DELETE /api/vpn/{instance_id} (optional early termination)

**Rate Limiting**
- [ ] Implement in-memory rate limiter (or Cloud Memorystore)
- [ ] 5 requests per hour per IP
- [ ] Return 429 with retry-after header
- [ ] Log rate limit violations
- [ ] Test rate limiting under load

**Error Handling**
- [ ] Define error codes and messages
- [ ] Implement graceful failure handling
- [ ] Provisioning timeout (5 minutes)
- [ ] Rollback on provisioning failure
- [ ] Log errors to Cloud Logging
- [ ] Alert on critical errors

**Testing**
- [ ] Unit tests for provisioning logic
- [ ] Integration tests with test GCP project
- [ ] API endpoint tests (pytest)
- [ ] Load testing (10 concurrent requests)
- [ ] Failure scenario testing
- [ ] Rate limiting validation

**Deployment**
- [ ] Deploy to Cloud Run
- [ ] Configure environment variables
- [ ] Set up Secret Manager access
- [ ] Configure service account permissions
- [ ] Update load balancer Caddy config
- [ ] Test end-to-end from frontend to provisioning

**Success Criteria:**
- API provisions instances automatically
- All 10 regions supported
- Rate limiting blocks excessive requests
- Error responses are clear and actionable
- Provisioning succeeds >95% of the time
- API response time <500ms (excluding provisioning)

**Estimated Effort:** 50-60 hours

---

### Phase 3: Frontend Development (Week 5-6)

**Objective:** Build user-facing React application

**Deliverables:**
1. React application with Vite
2. Country/region selector UI
3. QR code display and download
4. Configuration file download
5. Status dashboard
6. Mobile-responsive design
7. Privacy policy page

**Tasks:**

**React Application Setup**
- [ ] Initialize Vite + React project
- [ ] Install Tailwind CSS
- [ ] Set up project structure (components, hooks, utils)
- [ ] Configure environment variables
- [ ] Set up Axios for API calls
- [ ] Create Dockerfile for Cloud Run
- [ ] Configure Cloud Build

**UI Components**
- [ ] Header with branding
- [ ] Country selector dropdown with flags
- [ ] Loading states during provisioning
- [ ] QR code display component
- [ ] Configuration download button
- [ ] Countdown timer for expiration
- [ ] Error message display
- [ ] Mobile-responsive navigation
- [ ] Footer with links

**Pages/Views**
- [ ] Home/Landing page
  - Value proposition
  - Supported countries
  - How it works section
  - Privacy highlights
- [ ] VPN Provisioning page
  - Country selector
  - Provision button
  - Loading state
- [ ] Configuration page
  - QR code display
  - Download config button
  - Mobile setup instructions
  - Desktop setup instructions
  - Expiration countdown
- [ ] Privacy Policy page
- [ ] FAQ page
- [ ] About page

**Core Functionality**
- [ ] Implement provisioning flow
  - Select country
  - Call API
  - Display loading state
  - Handle errors
  - Show configuration
- [ ] Generate QR code from config
- [ ] Download configuration file (.conf)
- [ ] Copy configuration to clipboard
- [ ] Display expiration countdown
- [ ] Check instance status (polling)

**Mobile Optimization**
- [ ] Responsive design for mobile/tablet/desktop
- [ ] Touch-friendly UI elements
- [ ] Test on iOS Safari
- [ ] Test on Android Chrome
- [ ] QR code scannable on small screens
- [ ] Optimize for slow connections

**Security & Privacy**
- [ ] Client-side WireGuard key generation
- [ ] Never send private key to server
- [ ] HTTPS only (enforce in code)
- [ ] Clear privacy policy
- [ ] No tracking/analytics (privacy-first)
- [ ] Optional: Dark mode for privacy-conscious users

**Testing**
- [ ] Component tests (Vitest)
- [ ] E2E tests for provisioning flow
- [ ] Mobile responsiveness testing
- [ ] QR code readability testing
- [ ] Cross-browser testing
- [ ] Accessibility testing (WCAG AA)

**Deployment**
- [ ] Deploy to Cloud Run
- [ ] Configure Cloud Build triggers
- [ ] Update Caddy to route to frontend
- [ ] Configure custom domain (optional)
- [ ] Test end-to-end from user perspective

**Success Criteria:**
- Mobile users can scan QR code successfully
- Desktop users can download configuration
- UI is responsive on all screen sizes
- Provisioning flow is intuitive (no documentation needed)
- Page loads in <2 seconds
- No console errors

**Estimated Effort:** 40-50 hours

---

### Phase 4: Security Hardening & Monitoring (Week 7)

**Objective:** Enhance security and observability

**Deliverables:**
1. Comprehensive monitoring dashboard
2. Alerting for critical events
3. Enhanced security features
4. Penetration testing results
5. Security documentation

**Tasks:**

**Monitoring & Observability**
- [ ] Cloud Monitoring dashboard
  - Active VPN instances count
  - Provisioning success/failure rate
  - API latency metrics
  - Load balancer traffic
  - CrowdSec blocks
- [ ] Custom metrics
  - Provisioning duration
  - Instance count per region
  - Cleanup success rate
- [ ] Log aggregation
  - Centralize logs from all services
  - Structured logging
  - Log retention policy (7 days)
- [ ] Uptime checks
  - Load balancer health
  - Frontend availability
  - Backend API health

**Alerting**
- [ ] Alert on >50 active instances (cost control)
- [ ] Alert on provisioning failure rate >10%
- [ ] Alert on cleanup failures
- [ ] Alert on load balancer downtime
- [ ] Alert on CrowdSec multiple bans (possible attack)
- [ ] Configure notification channels (email, Slack)

**Security Enhancements**
- [ ] Enable Shielded VM on all instances
- [ ] Implement IP reputation checking (AbuseIPDB)
- [ ] Add CAPTCHA for suspicious IPs (optional)
- [ ] Configure Cloud Armor WAF rules
- [ ] Implement CSP headers in frontend
- [ ] Add HSTS headers
- [ ] Security headers audit (securityheaders.com)
- [ ] Implement resource quotas (max instances per region)

**Penetration Testing**
- [ ] Test for SQL injection (API endpoints)
- [ ] Test for XSS vulnerabilities (frontend)
- [ ] Test rate limiting bypass attempts
- [ ] Test DDoS resilience (CrowdSec effectiveness)
- [ ] Test for SSRF vulnerabilities
- [ ] Test instance isolation
- [ ] Document findings and fixes

**Compliance & Documentation**
- [ ] Privacy policy finalization
- [ ] Data retention policy documentation
- [ ] Incident response plan
- [ ] Security runbook
- [ ] User documentation (setup guides)
- [ ] API documentation (OpenAPI/Swagger)

**Performance Optimization**
- [ ] Frontend bundle size optimization
- [ ] API response caching (Cloud CDN)
- [ ] Database query optimization (Firestore)
- [ ] Instance provisioning time reduction
- [ ] Load balancer configuration tuning

**Success Criteria:**
- All alerts tested and firing correctly
- Security scan passes with A+ rating
- Penetration testing finds no critical vulnerabilities
- Monitoring dashboard provides real-time visibility
- Documentation is complete and accurate
- Performance benchmarks met

**Estimated Effort:** 30-40 hours

---

### Phase 5: Polish & Launch (Week 8)

**Objective:** Final refinements and public launch

**Deliverables:**
1. Production-ready system
2. Launch announcement
3. User documentation
4. Portfolio case study
5. Post-launch monitoring

**Tasks:**

**Final Testing**
- [ ] End-to-end testing in production
- [ ] Load testing (50 concurrent users)
- [ ] Multi-region connectivity testing
- [ ] Mobile testing (iOS + Android)
- [ ] Disaster recovery testing
- [ ] Rollback procedures tested

**User Documentation**
- [ ] Getting started guide
- [ ] Mobile setup (iOS)
- [ ] Mobile setup (Android)
- [ ] Desktop setup (Windows, macOS, Linux)
- [ ] Troubleshooting guide
- [ ] FAQ updates
- [ ] Video tutorial (optional)

**Portfolio Documentation**
- [ ] Technical case study
  - Problem statement
  - Architecture decisions
  - Challenges overcome
  - Results and metrics
- [ ] Architecture diagrams (high-quality)
- [ ] Code samples (GitHub repository)
- [ ] Screenshots and demos
- [ ] Link to live demo

**Launch Preparation**
- [ ] Cost monitoring alerts configured
- [ ] Backup and disaster recovery plan
- [ ] Incident response team identified
- [ ] Support email/channel set up
- [ ] Analytics (privacy-friendly) configured
- [ ] Final security audit

**Soft Launch**
- [ ] Invite 10-20 beta testers
- [ ] Collect feedback
- [ ] Fix critical issues
- [ ] Monitor resource usage
- [ ] Tune rate limits if needed

**Public Launch**
- [ ] Announce on LinkedIn
- [ ] Announce on Twitter/X
- [ ] Share on Reddit (r/selfhosted, r/VPN)
- [ ] Add to portfolio website
- [ ] Submit to Product Hunt (optional)
- [ ] Share on Hacker News (Show HN)

**Post-Launch**
- [ ] Monitor for first 48 hours continuously
- [ ] Respond to user feedback
- [ ] Fix bugs quickly
- [ ] Track usage metrics
- [ ] Document learnings
- [ ] Plan Phase 6 features (if applicable)

**Success Criteria:**
- Zero critical bugs in first week
- >90% provisioning success rate
- Positive user feedback
- Portfolio case study published
- System handles launch traffic spike
- Cost per session within budget (<$0.20)

**Estimated Effort:** 20-30 hours

---

## 5. Non-Functional Requirements

### 5.1 Performance
- Provisioning time: <3 minutes (95th percentile)
- API response time: <500ms (excluding provisioning)
- Frontend load time: <2 seconds
- VPN throughput: Limited by e2-micro (but should saturate connection)
- QR code generation: <100ms

### 5.2 Scalability
- Support 100 concurrent VPN instances globally
- Support 1000 provisioning requests per day
- Auto-scaling for Cloud Run services
- Graceful degradation under extreme load

### 5.3 Reliability
- Load balancer uptime: 99.5%
- Cloud Run uptime: 99.9% (GCP SLA)
- Provisioning success rate: >95%
- Cleanup success rate: 100%
- Data consistency: Strong consistency for Firestore

#### Circuit Breaker Pattern for GCP API Calls

To prevent cascading failures when GCP services are degraded:

**Compute Engine API:**
- Request timeout: 60 seconds
- Circuit opens after: 5 consecutive failures
- Circuit half-open retry: After 30 seconds
- Response when circuit open: HTTP 503 "Service temporarily unavailable, GCP Compute Engine is experiencing issues"

**Firestore:**
- Request timeout: 10 seconds
- Circuit opens after: 3 consecutive failures
- Circuit half-open retry: After 15 seconds
- Fallback: Return cached data if available, otherwise 503

**Secret Manager:**
- Request timeout: 5 seconds
- Circuit opens after: 3 consecutive failures
- Circuit half-open retry: After 15 seconds
- Impact: Provisioning fails gracefully with clear error message

**Monitoring:**
- Track circuit state (closed/open/half-open) as custom metric
- Alert when circuit opens for >5 minutes
- Dashboard shows circuit breaker status for all GCP services

### 5.4 Security
- All traffic encrypted (TLS 1.3, WireGuard)
- Zero-knowledge architecture (no user data)
- No logging of VPN traffic
- Automated security patches (Shielded VM)
- Regular security audits

### 5.5 Maintainability
- Infrastructure as code (100% Terraform)
- Automated testing (>80% coverage)
- CI/CD pipeline for all components
- Comprehensive documentation
- Monitoring and alerting
- Immutable infrastructure (no manual changes)

### 5.6 Usability
- Mobile-first design
- No account required
- One-click provisioning
- QR code for instant mobile setup
- Clear error messages
- Intuitive UI (no documentation needed)

### 5.7 Cost Efficiency
- Target cost per session: <$0.20
- Monthly operational cost: <$50 (low usage)
- Automatic resource cleanup to prevent waste
- Cost alerts at $100/month

---

## 6. Cost Analysis

### 6.1 Fixed Monthly Costs

| Component | Specification | Monthly Cost |
|-----------|--------------|--------------|
| Load Balancer (e2-micro) | 730 hours | $6.11 |
| Static External IP | 1 IP | $3.50 |
| Cloud Run (Frontend) | Minimal traffic | $0-5 |
| Cloud Run (Backend) | Minimal traffic | $0-5 |
| Firestore | <1GB storage, low reads/writes | $0-2 |
| Secret Manager | <100 secrets | $0-1 |
| Cloud Monitoring | Basic metrics | Free tier |
| Cloud Logging | <10GB/month | Free tier |
| **Total Fixed** | | **~$15-25** |

### 6.2 Variable Costs (Per VPN Session)

| Component | Cost |
|-----------|------|
| e2-micro instance (24 hours) | $0.152 |
| External IP (24 hours) | $0.012 |
| Network egress (10GB assumed) | $0.080 |
| Firestore writes (10) | $0.0001 |
| Secret Manager operations | $0.0001 |
| **Total per session** | **~$0.24** |

### 6.3 Projected Monthly Costs

**Scenario 1: Low Usage (10 sessions/month)**
- Fixed: $20
- Variable: $2.40
- **Total: ~$22/month**

**Scenario 2: Medium Usage (100 sessions/month)**
- Fixed: $20
- Variable: $24
- **Total: ~$44/month**

**Scenario 3: High Usage (500 sessions/month)**
- Fixed: $20
- Variable: $120
- **Total: ~$140/month**

### 6.4 Cost Optimization Strategies
- Use preemptible VMs for VPN instances (not recommended for production due to interruptions)
- Optimize network egress by using closest region
- Implement aggressive cleanup to avoid zombie instances
- Consider sustained use discounts for load balancer
- Use Cloud CDN for frontend static assets

### 6.5 Cost Alerts
- Alert at $50/month (medium usage threshold)
- Alert at $100/month (high usage threshold)
- Daily budget alerts via Cloud Billing

---

## 7. Risk Analysis & Mitigation

### 7.1 Technical Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Provisioning failures due to GCP quota limits | Medium | High | Implement quota monitoring, request increases proactively, graceful error handling |
| Instance cleanup failures leading to cost overruns | Low | High | Redundant cleanup (Scheduler + manual scripts), cost alerts, instance TTL tags |
| DDoS attack overwhelming load balancer | Medium | Medium | CrowdSec + Cloud Armor, rate limiting, auto-scaling Cloud Run |
| VPN instances compromised | Low | High | Shielded VM, firewall rules, no SSH from internet, regular security patches |
| WireGuard configuration errors | Low | Medium | Extensive testing, config validation, user-submitted bug reports |
| Firestore write contention | Low | Low | Implement exponential backoff, optimize write patterns |
| Cloud Run cold starts affecting UX | Medium | Low | Min instances = 1 for backend, frontend is lightweight |

### 7.2 Security Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Abuse for illegal activities | High | High | Rate limiting, IP reputation, clear ToS, cooperation with authorities if required |
| Credential leakage (service accounts) | Low | High | Least privilege IAM, Secret Manager, no credentials in code, regular audits |
| XSS/CSRF attacks on frontend | Low | Medium | CSP headers, CORS configuration, input validation, security headers |
| Man-in-the-middle attacks | Low | Medium | HTTPS everywhere, HSTS, certificate pinning (mobile apps if built) |
| Instance isolation bypass | Low | High | VPC firewalls, separate subnets, no shared resources between instances |

### 7.3 Operational Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Cost overruns due to usage spike | Medium | Medium | Cost alerts, hard caps on instance count, automatic scaling limits |
| Maintenance window causes downtime | Low | Low | Blue-green deployments, load balancer redundancy (future) |
| Loss of GCP access/credentials | Low | High | Multiple admin accounts, Terraform state backup, documented recovery procedures |
| Key developer unavailability | Low | Medium | Comprehensive documentation, runbooks, knowledge transfer |

### 7.4 Legal & Compliance Risks

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| GDPR/privacy law violations | Low | High | No user data collection, clear privacy policy, EU region support, data retention policy |
| Copyright infringement by users | Medium | Medium | Clear ToS stating prohibited uses, DMCA takedown process if needed |
| Terms of Service with GCP | Low | Medium | Review GCP ToS, ensure compliance, no prohibited use cases |

---

## 8. Future Enhancements (Post-Launch)

### Phase 6+: Advanced Features (If Continuing Project)

**Authentication & User Accounts**
- Firebase Authentication
- User dashboard (view active VPNs)
- VPN history
- Multiple concurrent VPNs per user

**Premium Features**
- Dedicated IPs (paid tier)
- Longer session durations (7 days)
- Higher bandwidth instances (e2-medium)
- Priority provisioning

**Protocol Support**
- OpenVPN support (broader client compatibility)
- IKEv2/IPSec (enterprise compatibility)
- SOCKS5 proxy mode

**Advanced Security**
- Multi-hop VPN (chain instances)
- Built-in ad blocking (Pi-hole integration)
- Malware filtering
- Tor over VPN

**Monitoring & Analytics**
- User-facing speed tests
- Connection quality metrics
- Bandwidth usage tracking (aggregated, anonymous)
- Regional performance dashboard

**Infrastructure Improvements**
- Multi-region load balancer (global anycast)
- Terraform workspaces for environments (dev/staging/prod)
- Kubernetes for VPN instances (GKE Autopilot)
- Service mesh for advanced traffic management

**Developer Features**
- Public API for third-party integrations
- Terraform provider for VPN provisioning
- CLI tool for power users
- Browser extension

---

## 9. Acceptance Criteria Summary

### Must Have (MVP)
- ✅ User can select from 10+ countries
- ✅ VPN instance provisions automatically in <3 minutes
- ✅ WireGuard configuration delivered via QR code and download
- ✅ Mobile setup works on iOS and Android
- ✅ Instances auto-delete after 24 hours
- ✅ Load balancer provides DDoS protection
- ✅ No user data collected (zero-log)
- ✅ HTTPS everywhere
- ✅ Cost per session <$0.25

### Should Have
- ✅ Rate limiting (5 requests/hour per IP)
- ✅ Monitoring dashboard with alerts
- ✅ Graceful error handling with clear messages
- ✅ Privacy policy and ToS
- ✅ FAQ and user documentation
- ✅ Responsive design for all screen sizes
- ✅ Provisioning success rate >95%

### Nice to Have
- Optional: User authentication for tracking
- Optional: Instance termination API
- Optional: Multiple concurrent VPNs
- Optional: Video tutorials
- Optional: Dark mode
- Optional: Speed test integration

---

## 10. Success Metrics (Post-Launch)

### Technical Metrics
- Provisioning success rate: Target >95%
- Average provisioning time: Target <2 minutes
- Cleanup success rate: Target 100%
- API uptime: Target >99.5%
- Frontend uptime: Target >99.9%

### User Metrics
- Successful QR code scans: Target >90%
- Return users: Target >20%
- User-reported bugs: Target <5 in first month
- Setup success rate (users connecting): Target >85%

### Business Metrics
- Cost per VPN session: Target <$0.20
- Monthly operational cost: Target <$50 (low usage)
- GitHub stars (if open-sourced): Target 100+ in first 3 months
- Portfolio case study views: Target 500+ in first month

### Security Metrics
- Security incidents: Target 0
- Abuse reports: Target <5 per month
- Blocked malicious IPs (CrowdSec): Track for baseline
- Provisioning attempts from banned IPs: Track for baseline

---

## 11. Appendices

### Appendix A: WireGuard vs OpenVPN Comparison

| Feature | WireGuard | OpenVPN |
|---------|-----------|---------|
| Setup Complexity | Very Simple | Moderate |
| Mobile Support | Excellent (native apps) | Good |
| QR Code Config | Yes | No |
| Performance | Faster (modern crypto) | Slower |
| Code Size | 4,000 lines | 70,000+ lines |
| Battery Impact (Mobile) | Lower | Higher |
| Enterprise Support | Growing | Mature |
| **Recommendation** | **✅ Use for MVP** | Consider for Phase 6+ |

### Appendix B: GCP Regions Reference

Full list of supported regions with details:

| Region Code | Location | Latency to Brazil | Latency to US | Notes |
|-------------|----------|-------------------|---------------|-------|
| southamerica-east1 | São Paulo | Low | Medium | Best for South America |
| northamerica-northeast1 | Montreal | Medium | Low | Close to US East Coast |
| us-east1 | South Carolina | Medium | Low | Good for East Coast USA |
| us-west1 | Oregon | High | Low | Good for West Coast USA |
| europe-west2 | London | High | Medium | UK content access |
| europe-west3 | Frankfurt | High | Medium | EU content access |
| europe-west9 | Paris | High | Medium | EU alternative |
| asia-southeast1 | Singapore | Very High | High | Southeast Asia hub |
| asia-northeast1 | Tokyo | Very High | High | Japan content access |
| asia-south1 | Mumbai | High | High | India content access |
| australia-southeast1 | Sydney | Very High | Very High | Oceania region |

### Appendix C: Useful Links

**GCP Documentation**
- Compute Engine: https://cloud.google.com/compute/docs
- Cloud Run: https://cloud.google.com/run/docs
- Firestore: https://cloud.google.com/firestore/docs
- Secret Manager: https://cloud.google.com/secret-manager/docs

**WireGuard Resources**
- Official Site: https://www.wireguard.com/
- Protocol Specification: https://www.wireguard.com/protocol/
- Mobile Apps: https://www.wireguard.com/install/

**Security Tools**
- CrowdSec: https://www.crowdsec.net/
- Caddy: https://caddyserver.com/
- Cloud Armor: https://cloud.google.com/armor

**Development Tools**
- Terraform GCP Provider: https://registry.terraform.io/providers/hashicorp/google/latest/docs
- FastAPI: https://fastapi.tiangolo.com/
- React: https://react.dev/

### Appendix D: Terraform Modules Structure

Recommended Terraform project structure:

```
terraform/
├── environments/
│   ├── dev/
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   └── terraform.tfvars
│   ├── staging/
│   └── prod/
├── modules/
│   ├── load-balancer/
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   └── outputs.tf
│   ├── cloud-run/
│   ├── vpn-instance/
│   ├── firestore/
│   └── monitoring/
└── scripts/
    ├── setup-caddy.sh
    ├── setup-crowdsec.sh
    └── wireguard-install.sh
```

### Appendix E: Monitoring Queries (Cloud Monitoring)

**Active VPN Instances**
```
fetch gce_instance
| filter resource.project_id == "your-project-id"
| filter metric.instance_name =~ "vpn-.*"
| filter metric.instance_state == "RUNNING"
| group_by 1m, [value_instance_count: count(true)]
```

**Provisioning Success Rate**
```
fetch cloud_run_revision
| filter resource.service_name == "vpn-backend-api"
| filter metric.response_code_class == "2xx" || metric.response_code_class == "5xx"
| group_by 5m, [success_rate: fraction(metric.response_code_class == "2xx")]
```

**Cost by Region (BigQuery for Billing Export)**
```sql
SELECT
  location.region,
  SUM(cost) as total_cost,
  COUNT(DISTINCT resource.name) as instance_count
FROM `project.dataset.gcp_billing_export`
WHERE service.description = 'Compute Engine'
  AND sku.description LIKE '%E2%'
  AND DATE(_PARTITIONTIME) >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
GROUP BY location.region
ORDER BY total_cost DESC
```

---

## 12. Conclusion

This VPN-as-a-Service platform represents a comprehensive portfolio project demonstrating:

- **Cloud Architecture**: Multi-region infrastructure on GCP
- **Infrastructure as Code**: 100% Terraform automation
- **Full-Stack Development**: React frontend + Python backend
- **Security Best Practices**: Zero-log, encryption, DDoS protection
- **DevOps Excellence**: CI/CD, monitoring, alerting
- **Cost Optimization**: Efficient resource utilization

The phased implementation approach allows for iterative development, testing, and refinement while maintaining a clear path to a production-ready system.

**Timeline Summary:**
- Phase 1 (Foundation): 2 weeks
- Phase 2 (Backend): 2 weeks  
- Phase 3 (Frontend): 2 weeks
- Phase 4 (Security & Monitoring): 1 week
- Phase 5 (Launch): 1 week
- **Total: 8 weeks** (~200 hours)

**Estimated Total Cost (First 3 Months):**
- Development/Testing: ~$50-100
- Production (Low-Medium Usage): ~$100-150
- **Total: ~$200-300**

This project will serve as an excellent demonstration of your technical capabilities for potential employers or clients, showcasing expertise across cloud infrastructure, security, automation, and full-stack development.

---

**Document Version Control**

| Version | Date       | Author | Changes              |
|---------|------------|--------|----------------------|
| 1.0     | 2024-12-27 | Wagner | Initial PRD creation |

---

**Approval & Sign-off**

| Role           | Name   | Date       | Signature |
|----------------|--------|------------|-----------|
| Product Owner  | Wagner | 2024-12-27 | [Pending] |
| Technical Lead | Wagner | 2024-12-27 | [Pending] |

---

**END OF DOCUMENT**