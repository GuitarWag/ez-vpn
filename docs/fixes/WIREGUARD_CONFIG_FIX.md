# WireGuard Configuration Fix

## Issue Summary
The WireGuard client configuration was being generated with an invalid `Address` field missing the required CIDR notation (e.g., `/32`), causing the WireGuard app to reject the configuration.

## Root Cause
The `.env` file was overriding the default configuration values in `config.py`:
- `.env` had: `WIREGUARD_CLIENT_IP=10.0.0.2` (invalid)
- Should be: `WIREGUARD_CLIENT_IP=10.0.0.2/32` (valid)

## Fixes Applied

### 1. Updated `.env` Configuration
Fixed the WireGuard IP addresses in `/backend/.env`:
```bash
WIREGUARD_SERVER_IP=10.0.0.1/24  # Was: 10.0.0.1
WIREGUARD_CLIENT_IP=10.0.0.2/32  # Was: 10.0.0.2
```

### 2. Created WireGuard Config Validator
A new validation script `validate_wireguard_config.py` can now test configs programmatically:

**Location:** `/backend/validate_wireguard_config.py`

**Usage:**
```bash
# Validate a config file
python3 validate_wireguard_config.py client.conf

# Validate from stdin
cat wireguard.conf | python3 validate_wireguard_config.py -
```

**Features:**
- Validates WireGuard key format (base64, 44 chars)
- Checks IP addresses and CIDR notation
- Validates endpoints and ports
- Verifies AllowedIPs and DNS settings
- Provides detailed error messages

### 3. Restarted Backend
The backend was restarted to clear the cached settings and load the corrected `.env` values.

## Verification

### Settings are now correct:
```bash
source .venv/bin/activate
python3 -c "from app.config import get_settings; s = get_settings(); \
  print(f'client_ip = {s.wireguard_client_ip}'); \
  print(f'server_ip = {s.wireguard_server_ip}')"
```

**Output:**
```
client_ip = 10.0.0.2/32  ✓
server_ip = 10.0.0.1/24  ✓
```

### Test the validator:
```bash
# Test with invalid config (missing /32)
cat <<'EOF' | python3 validate_wireguard_config.py -
[Interface]
PrivateKey = ABC123...
Address = 10.0.0.2
DNS = 1.1.1.1

[Peer]
PublicKey = DEF456...
Endpoint = 1.2.3.4:51820
AllowedIPs = 0.0.0.0/0
EOF
```

**Expected Output:**
```
❌ Errors:
   Address: Missing CIDR notation (e.g., /32 or /24)

❌ Configuration is INVALID
```

## What's Next
The next VPN provisioning request will generate a valid WireGuard configuration with:
- `Address = 10.0.0.2/32` ✓ (WireGuard app will accept this)
- Proper CIDR notation on all IP fields
- All validation checks passing

## Testing the Fix
1. Start the backend: `uvicorn app.main:app --reload`
2. Provision a new VPN instance via the frontend
3. Download the generated config
4. Validate it: `python3 validate_wireguard_config.py downloaded_config.conf`
5. Import into WireGuard app - should work without errors!

---

**Generated:** 2025-12-30
**Fixed by:** Claude Code with Desktop Commander MCP
