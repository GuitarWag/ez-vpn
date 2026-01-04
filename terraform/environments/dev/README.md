# EZ-VPN Terraform Development Environment

## Setup Instructions

### 1. Prerequisites
- [Terraform](https://www.terraform.io/downloads) >= 1.5
- [Google Cloud SDK](https://cloud.google.com/sdk/docs/install)
- GCP Project with billing enabled
- Domain name pointed to GCP (for HTTPS)

### 2. Configure Variables

Create a `terraform.tfvars` file with your actual values:

```hcl
# terraform.tfvars (gitignored)
project_id              = "your-gcp-project-id"
default_region          = "us-central1"  # or your preferred region
project_prefix          = "ez-vpn"       # or your custom prefix
load_balancer_domain    = "vpn.yourdomain.com"
load_balancer_region    = "us-central1"  # region for load balancer VM
load_balancer_zone      = "us-central1-a"
```

**Do NOT commit `terraform.tfvars` to git!** It's already in `.gitignore`.

### 3. Authenticate with GCP

```bash
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
```

### 4. Initialize Terraform

```bash
terraform init
```

### 5. Review Plan

```bash
terraform plan
```

### 6. Deploy Infrastructure

```bash
terraform apply
```

## What Gets Deployed

- **Networking**: Firewall rules for WireGuard and SSH
- **Load Balancer**: VM with Caddy reverse proxy + CrowdSec
- **Cleanup Function**: Hourly Cloud Function to remove expired VPN instances

## Important Files

- ✅ `main.tf` - Infrastructure definitions (tracked in git)
- ✅ `variables.tf` - Variable declarations with examples (tracked in git)
- ✅ `outputs.tf` - Output definitions (tracked in git)
- ❌ `terraform.tfvars` - **YOUR actual values** (gitignored, create locally)
- ❌ `terraform.tfstate` - State file (gitignored, sensitive)
- ❌ `.terraform/` - Provider plugins (gitignored)

## Security Notes

**Never commit these files to git:**
- `terraform.tfvars` - Contains your project ID and domain
- `terraform.tfstate` - Contains all resource IDs and sensitive data
- `*.tfstate.backup` - Backup state files
- Service account keys (`sa-key.json`)

## After Deployment

1. **Configure Load Balancer**: SSH into the load balancer VM and run the setup script
2. **Deploy Backend & Frontend**: Use Cloud Build to deploy containerized services
3. **Update DNS**: Point your domain to the load balancer IP (shown in outputs)

## Cleanup

To destroy all infrastructure:

```bash
terraform destroy
```

⚠️ **Warning**: This will delete all VPN instances, the load balancer, and firewall rules.
