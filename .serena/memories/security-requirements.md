# EZ-VPN Security Requirements

## Core Security Principles

### 1. Zero-Knowledge Architecture
- **No User Accounts**: Anonymous provisioning, no login required
- **No Traffic Logging**: WireGuard configured without logging
- **Minimal Metadata**: Only store instance ID, region, creation time, expiration
- **No Session Replay**: Cannot reconstruct user activity from stored data
- **Client-Side Keys**: Private keys generated in browser, never transmitted

### 2. Defense in Depth

#### Layer 1: Edge Protection
- **CrowdSec**: IDS/IPS on load balancer
  - Detect and block malicious IPs
  - Community-updated attack scenarios
  - Automatic ban for brute force, DDoS patterns
- **Cloud Armor**: WAF on Cloud Run services
  - Rate limiting per IP
  - Geographic restrictions (optional)
  - OWASP Top 10 protection rules

#### Layer 2: Network Security
- **VPC Isolation**: Each VPN instance in separate subnet
- **Firewall Rules**:
  - VPN instances: UDP 51820 ONLY (no SSH from internet)
  - Load balancer: TCP 80/443 (HTTPS), TCP 22 via IAP only
- **No Public SSH**: Management via Cloud Identity-Aware Proxy only
- **Static IP Whitelist**: Backend API only accessible from load balancer

#### Layer 3: Application Security
- **Input Validation**: All API endpoints validate input
  - Country: Must be in allowed list
  - WireGuard keys: Base64, 44 chars, valid format
  - No SQL injection vectors (Firestore queries)
- **HTTPS Only**: HSTS headers, redirect HTTP → HTTPS
- **CORS**: Restricted to frontend domain only
- **CSP Headers**: Prevent XSS attacks
- **Rate Limiting**: 5 requests/hour per IP (provisioning)

#### Layer 4: Data Security
- **Encryption at Rest**: Firestore encrypted by default, Secret Manager encrypted
- **Encryption in Transit**: TLS 1.3 for HTTPS, WireGuard for VPN
- **Auto-Deletion**: All data deleted after 24 hours
- **No Backup**: No long-term storage of VPN configurations
- **Secrets Management**: All keys in Secret Manager, never in code/logs

#### Layer 5: Cryptography
- **WireGuard Protocol**:
  - ChaCha20 for symmetric encryption
  - Curve25519 for ECDH key exchange
  - BLAKE2s for hashing
  - Poly1305 for authentication
- **Perfect Forward Secrecy**: Key rotation during session
- **No Key Reuse**: New keys for each session

## Threat Model

### Threats We Protect Against

1. **DDoS Attacks**
   - **Mitigation**: CrowdSec + Cloud Armor, rate limiting, auto-scaling Cloud Run
   - **Detection**: Monitor ban events, provision failure rate

2. **Credential Theft**
   - **Mitigation**: No passwords, service account keys in Secret Manager only
   - **Detection**: IAM audit logs, Secret Manager access logs

3. **VPN Instance Compromise**
   - **Mitigation**: Shielded VMs, firewall rules, immutable infrastructure
   - **Detection**: Cloud Monitoring for unusual traffic patterns

4. **Man-in-the-Middle**
   - **Mitigation**: HTTPS everywhere, HSTS, WireGuard encryption
   - **Detection**: Certificate transparency logs

5. **XSS/CSRF Attacks**
   - **Mitigation**: CSP headers, SameSite cookies, input sanitization
   - **Detection**: Security headers audit, penetration testing

6. **Instance Isolation Bypass**
   - **Mitigation**: Separate VPC subnets, firewall rules, no shared resources
   - **Detection**: VPC Flow Logs analysis

7. **Cost-Based DoS**
   - **Mitigation**: Hard cap on instances (100 max), cost alerts
   - **Detection**: Billing alerts at $50, $100 thresholds

### Threats We Accept (Out of Scope)

1. **User Activity**: We cannot prevent illegal use, only detect and ban abusive IPs
2. **GCP Compromise**: We trust GCP's security model
3. **Client Device Security**: Users responsible for securing their devices
4. **DNS Leaks**: Client responsibility to configure properly

## Security Validations (Per Endpoint)

### POST /api/vpn/provision
- [ ] Country in allowed list (11 countries)
- [ ] WireGuard public key format valid
- [ ] Rate limit check (5/hour per IP)
- [ ] IP reputation check (optional: AbuseIPDB)
- [ ] Instance count under quota (100 global max)
- [ ] GCP quota check before provisioning
- [ ] Server private key stored in Secret Manager only
- [ ] Firestore record has expiration timestamp

### GET /api/vpn/status/{instance_id}
- [ ] Instance ID format valid (alphanumeric)
- [ ] No information disclosure (only return data for valid IDs)
- [ ] Rate limit check (100/hour per instance)

### GET /api/vpn/regions
- [ ] No sensitive information in response
- [ ] Static data, cacheable

### DELETE /api/vpn/{instance_id}
- [ ] Instance ID format valid
- [ ] Instance exists before deletion
- [ ] Cleanup secrets from Secret Manager
- [ ] Update Firestore status

## IAM Permissions (Least Privilege)

### Backend Service Account
```
roles/compute.instanceAdmin.v1       # Create/delete instances
roles/secretmanager.secretAccessor   # Read/write secrets
roles/datastore.user                 # Read/write Firestore
```

### Cleanup Function Service Account
```
roles/compute.instanceAdmin.v1       # Delete instances
roles/secretmanager.admin            # Delete secrets
roles/datastore.user                 # Update Firestore
```

### Load Balancer Service Account
```
roles/logging.logWriter              # Write logs
roles/monitoring.metricWriter        # Write metrics
```

## Security Headers (All Responses)

```
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'
X-XSS-Protection: 1; mode=block
Referrer-Policy: no-referrer
Permissions-Policy: geolocation=(), microphone=(), camera=()
```

## Monitoring & Alerting

### Security Metrics to Monitor
1. **Failed Provisioning Attempts**: Alert if >10 failures in 10 minutes
2. **Rate Limit Violations**: Alert if same IP hits limit >3 times
3. **CrowdSec Bans**: Alert if >5 bans in 10 minutes (possible attack)
4. **Unusual Instance Count**: Alert if >50 instances running
5. **Cleanup Failures**: Alert on ANY cleanup failure
6. **Secret Manager Access**: Alert on non-service account access

### Security Logs to Collect
- API request logs (method, path, IP, status code)
- Provisioning events (success/failure, region, duration)
- Rate limit violations (IP, timestamp)
- Instance lifecycle events (created, deleted)
- Secret Manager operations (create, access, delete)
- IAM changes (role grants, service account modifications)

## Penetration Testing Checklist

Before launch, test for:
- [ ] SQL injection (Firestore query injection)
- [ ] XSS vulnerabilities (frontend inputs)
- [ ] CSRF attacks (state-changing operations)
- [ ] Rate limiting bypass attempts
- [ ] DDoS resilience (CrowdSec effectiveness)
- [ ] SSRF vulnerabilities (instance metadata access)
- [ ] Instance isolation bypass (VPN cross-talk)
- [ ] Authentication bypass (if added in Phase 2+)
- [ ] Secret exposure (logs, error messages, API responses)

## Compliance Considerations

### GDPR (if operating in EU)
- No personal data collection (compliant by default)
- Data retention: 24 hours only
- Right to erasure: Automatic after 24h
- Data portability: Not applicable (no user accounts)

### Privacy Policy Requirements
Must clearly state:
- No user identification or tracking
- No VPN traffic logging
- 24-hour data retention for metadata only
- Third-party services used (GCP)
- Cookie usage (if any)
- Contact for privacy questions

## Incident Response Plan

### If Instance Compromised
1. Delete instance immediately via console
2. Delete associated secrets
3. Update Firestore status to "compromised"
4. Review VPC Flow Logs for unusual traffic
5. Check if other instances affected
6. Document incident for post-mortem

### If API Compromised
1. Disable Cloud Run service
2. Review access logs for unauthorized access
3. Rotate service account keys
4. Check Firestore for data tampering
5. Restore from known-good state
6. Enable service after validation

### If Cost Anomaly Detected
1. Check instance count (should be <100)
2. Manually trigger cleanup function
3. Review billing for unexpected charges
4. Check for quota abuse (same IP provisioning repeatedly)
5. Temporarily disable provisioning if needed
6. Investigate root cause
