# EZ-VPN API Specifications

## Base URLs
- Production: `https://vpn.yourdomain.com/api`
- Development: `http://localhost:8080/api`

## Authentication
- Phase 1 (MVP): None (anonymous)
- Phase 2+: Optional Firebase Auth for usage tracking

## Rate Limiting
- 5 provisioning requests per hour per client IP
- 100 status check requests per hour per instance
- Implementation: In-memory cache or Cloud Memorystore + Cloud Armor

## Endpoints

### POST /api/vpn/provision
**Description**: Create new VPN instance

**Request Body**:
```json
{
  "country": "Brazil",
  "client_public_key": "base64_encoded_wireguard_public_key"
}
```

**Validation**:
- `country`: Must be in supported regions list (11 countries)
- `client_public_key`: Valid WireGuard public key (44 chars base64)
- Rate limit: 5 requests/hour per IP

**Success Response (201)**:
```json
{
  "status": "success",
  "instance_id": "vpn-a7f3c2d1",
  "config": {
    "interface": {
      "address": "10.0.0.2/24",
      "dns": ["1.1.1.1", "1.0.0.1"]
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

**Error Responses**:
- `429 RATE_LIMIT_EXCEEDED`: "You can only provision 5 VPN instances per hour. Please try again in X minutes."
- `400 INVALID_COUNTRY`: "Country 'X' is not supported." + list of supported countries
- `400 INVALID_KEY`: "Invalid WireGuard public key format."
- `503 PROVISIONING_FAILED`: "Failed to provision VPN instance in region X. Please try again or select a different region."

### GET /api/vpn/status/{instance_id}
**Description**: Check instance status and expiration

**Success Response (200)**:
```json
{
  "status": "running | provisioning | failed | deleted",
  "instance_id": "vpn-a7f3c2d1",
  "external_ip": "35.198.10.45",
  "created_at": "2024-12-27T10:30:00Z",
  "expires_at": "2024-12-28T10:30:00Z",
  "time_remaining_seconds": 82800,
  "region": "southamerica-east1"
}
```

**Error Responses**:
- `404 NOT_FOUND`: "VPN instance not found."

### GET /api/vpn/regions
**Description**: List available regions with metadata

**Success Response (200)**:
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
    }
  ]
}
```

### DELETE /api/vpn/{instance_id}
**Description**: Early termination (optional feature)

**Success Response (200)**:
```json
{
  "status": "deleted",
  "instance_id": "vpn-a7f3c2d1",
  "message": "VPN instance successfully deleted."
}
```

**Error Responses**:
- `404 NOT_FOUND`: "VPN instance not found."
- `409 CONFLICT`: "Instance already deleted."

## Country → Region Mapping

The backend must maintain this mapping:

```python
REGION_MAPPING = {
    "Brazil": "southamerica-east1",
    "USA (East)": "us-east1",
    "USA (West)": "us-west1",
    "Canada": "northamerica-northeast1",
    "UK": "europe-west2",
    "Germany": "europe-west3",
    "France": "europe-west9",
    "India": "asia-south1",
    "Singapore": "asia-southeast1",
    "Japan": "asia-northeast1",
    "Australia": "australia-southeast1"
}
```

## WireGuard Configuration Format

**Server Config** (on instance):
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

**Client Config** (returned to user):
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

## Error Handling Principles

1. **Graceful Degradation**: If provisioning fails, return clear error with alternative regions
2. **Rollback**: On provisioning failure, clean up partial resources (delete instance, secret)
3. **Logging**: Log all errors to Cloud Logging with structured fields
4. **Alerting**: Alert on >10% provisioning failure rate
5. **Timeout**: Provisioning timeout = 5 minutes (return 503 after)

## Security Headers

All API responses must include:
- `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Content-Security-Policy: default-src 'self'`
- `X-XSS-Protection: 1; mode=block`
