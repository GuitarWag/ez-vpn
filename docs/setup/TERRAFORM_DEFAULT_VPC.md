# Terraform Default VPC Configuration

## Overview
The Terraform configuration has been updated to use GCP's **default VPC** instead of creating custom VPCs and Cloud NAT gateways. This is a cost-optimized approach that saves ~$130/month.

## Architecture Decision

### ❌ Old Approach (Expensive)
- Custom VPC with auto_create_subnetworks = false
- 11 custom subnets (one per region with custom CIDR ranges)
- 11 Cloud Routers (one per region)
- 11 Cloud NAT gateways (one per region)
- **Cost:** ~$130/month ($12/month per NAT × 11 regions)

### ✅ New Approach (Cost-Optimized)
- Use existing default VPC (pre-created in all GCP projects)
- Auto-created subnets in all GCP regions (automatic)
- VPN instances get external IPs directly (no NAT needed)
- Only firewall rules are managed
- **Cost:** $0 (firewall rules are free)

## What Changed

### Files Updated

#### `terraform/modules/networking/main.tf`
**Before:**
- Created custom VPC network
- Created custom subnets with CIDR ranges
- Created Cloud Routers for each region
- Created Cloud NAT gateways for each region

**After:**
- Uses `data "google_compute_network" "default"` to reference existing VPC
- Only manages firewall rules
- No VPC/subnet/NAT creation

#### `terraform/modules/networking/outputs.tf`
**Before:**
- Output custom VPC details
- Output subnet IDs and self-links for each region

**After:**
- Output default VPC details only
- No subnet outputs (they're automatically available)

#### `terraform/modules/networking/variables.tf`
**Before:**
- Required `regions` variable with CIDR ranges

**After:**
- Only requires `project_id` and `project_prefix`
- No regions/CIDR configuration needed

#### `terraform/environments/dev/main.tf`
**Before:**
- Passed `regions` variable to networking module

**After:**
- Only passes `project_id` and `project_prefix`

## Firewall Rules Managed

The Terraform still manages these critical firewall rules on the default VPC:

1. **Allow WireGuard** (`ez-vpn-allow-wireguard`)
   - Protocol: UDP
   - Port: 51820
   - Source: 0.0.0.0/0 (public internet)
   - Target tags: `vpn-server`

2. **Allow IAP SSH** (`ez-vpn-allow-iap-ssh`)
   - Protocol: TCP
   - Port: 22
   - Source: 35.235.240.0/20 (IAP range)
   - Target tags: `vpn-server`

## Deployment

### First Time Setup
```bash
cd terraform/environments/dev

# Initialize Terraform
terraform init

# Review what will be created (only firewall rules)
terraform plan

# Apply configuration
terraform apply
```

### Expected Output
```
Plan: 2 to add, 0 to change, 0 to destroy

+ google_compute_firewall.allow_wireguard
+ google_compute_firewall.allow_iap_ssh
```

## Cost Savings

| Resource | Old Cost/Month | New Cost/Month | Savings |
|----------|---------------|----------------|---------|
| 11 Cloud NAT Gateways | $132 | $0 | $132 |
| 11 Cloud Routers | Included | $0 | $0 |
| Firewall Rules | $0 | $0 | $0 |
| **Total** | **$132** | **$0** | **$132** |

## Why This Works

### Default VPC Features
GCP's default VPC comes with:
- ✅ Auto-created subnets in all regions
- ✅ Automatic IP address management
- ✅ External IP assignment capability
- ✅ Built-in routing between regions
- ✅ No additional cost

### VPN Instance Networking
When a VPN instance is created:
1. Backend specifies `network = "global/networks/default"`
2. GCP assigns an external IP automatically
3. No NAT needed - instance has direct internet access
4. Firewall rules control traffic (managed by Terraform)

## Backend Integration

The backend is already configured to use the default VPC:

**File:** `backend/app/services/compute.py:155`
```python
network_interface = compute_v1.NetworkInterface()
network_interface.network = "global/networks/default"
# Default VPC has auto-created subnets, no need to specify subnetwork
```

## Migration Notes

If you previously deployed the custom VPC infrastructure:

```bash
# Destroy old expensive resources
cd terraform/environments/dev
terraform destroy

# Re-initialize with updated configuration
terraform init
terraform apply
```

**Manual cleanup** (if needed):
```bash
# List any remaining custom NAT gateways
gcloud compute routers nats list --project=wagnersilva-eu

# Delete individual NAT gateway if found
gcloud compute routers nats delete ez-vpn-nat-brazil \
  --router=ez-vpn-router-brazil \
  --region=southamerica-east1
```

## Verification

After applying Terraform:

```bash
# Verify firewall rules were created
gcloud compute firewall-rules list \
  --filter="name~'ez-vpn'" \
  --project=wagnersilva-eu

# Test VPN provisioning
# Should work without any VPC/NAT issues
```

## Comparison with Manual Setup

You previously created the WireGuard firewall rule manually:
```bash
gcloud compute firewall-rules create allow-wireguard \
  --network=default \
  --allow=udp:51820 \
  --source-ranges=0.0.0.0/0 \
  --target-tags=vpn-server
```

Terraform now manages this automatically with:
- Consistent naming (`ez-vpn-allow-wireguard`)
- Version control
- Automated deployment
- Easy updates

## Best Practices

1. **Always use Terraform** for firewall rules (don't create manually)
2. **Test in dev environment** before production
3. **Review plan output** before applying
4. **Keep Terraform state** secure and backed up

---

**Last Updated:** 2025-12-30
**Architecture:** Default VPC (cost-optimized)
**Monthly Savings:** $132
