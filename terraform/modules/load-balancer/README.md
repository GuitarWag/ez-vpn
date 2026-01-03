# Load Balancer Module

Terraform module for deploying an always-on e2-micro VM as a load balancer with Caddy and CrowdSec.

## Features

- **Caddy**: Automatic HTTPS with Let's Encrypt
- **CrowdSec**: Collaborative IPS running in Docker
- **Default VPC**: Uses existing default VPC (no custom networking costs)
- **Static IP**: Persistent external IP for DNS configuration
- **IAP SSH**: Secure SSH access via Identity-Aware Proxy

## Architecture

```
Internet → Domain (A record) → Static IP → VM Instance
                                             ├── Caddy (reverse proxy)
                                             ├── CrowdSec (Docker container)
                                             └── Firewall Bouncer (Docker container)
```

## Usage

```hcl
module "load_balancer" {
  source = "../../modules/load-balancer"

  project_id     = "your-project-id"
  project_prefix = "ez-vpn"
  domain         = "vpn.yourdomain.com"
  region         = "us-central1"
  zone           = "us-central1-a"
}
```

## Inputs

| Name | Description | Type | Default | Required |
|------|-------------|------|---------|:--------:|
| project_id | GCP project ID | string | n/a | yes |
| project_prefix | Prefix for resource names | string | "ez-vpn" | no |
| domain | Domain name for the load balancer | string | n/a | yes |
| region | GCP region | string | "us-central1" | no |
| zone | GCP zone | string | "us-central1-a" | no |
| machine_type | VM machine type | string | "e2-micro" | no |
| disk_size_gb | Boot disk size in GB | number | 10 | no |
| network_tags | Network tags for firewall rules | list(string) | ["load-balancer", "http-server", "https-server"] | no |

## Outputs

| Name | Description |
|------|-------------|
| external_ip | Static external IP address |
| instance_name | VM instance name |
| instance_id | VM instance ID |
| instance_self_link | VM instance self-link |
| zone | Deployment zone |
| dns_a_record | DNS A record to configure |
| ssh_command | SSH command via IAP |

## Deployment

1. **Terraform Apply:**
   ```bash
   cd terraform/environments/dev
   terraform init
   terraform apply
   ```

2. **Configure DNS:**
   - Create A record: `domain → external_ip`

3. **SSH and Setup:**
   ```bash
   # Copy setup script
   gcloud compute scp setup.sh instance-name:~/
   
   # SSH into VM
   gcloud compute ssh instance-name --tunnel-through-iap
   
   # Run setup
   sudo ./setup.sh vpn.yourdomain.com admin@yourdomain.com
   ```

## Manual Setup Script

The module does NOT use automatic startup scripts. Instead, you SSH into the VM and run `setup.sh` manually.

**Why manual setup?**
- Easier debugging
- Clearer error messages
- Better control over installation process
- Can review and customize before running

**What setup.sh does:**
1. Updates system packages
2. Installs Docker
3. Installs Caddy
4. Creates Caddyfile configuration
5. Starts CrowdSec in Docker
6. Starts CrowdSec firewall bouncer
7. Enables and starts Caddy

## Files

```
load-balancer/
├── main.tf              # VM instance, static IP, firewall rules
├── variables.tf         # Input variables
├── outputs.tf           # Output values
├── setup.sh             # Manual installation script (run after SSH)
├── startup-scripts/     # Old startup scripts (deprecated)
│   ├── caddy-setup.sh
│   └── crowdsec-setup.sh
└── README.md            # This file
```

## Resources Created

- 1 static external IP address
- 1 e2-micro VM instance (always-on)
- 3 firewall rules:
  - HTTP (port 80)
  - HTTPS (port 443)
  - SSH via IAP (port 22)

## Cost Estimate

- **e2-micro VM**: ~$6/month
- **10GB SSD**: ~$0.40/month
- **Static IP**: ~$3/month
- **Total**: ~$10/month (baseline)

## Documentation

See [LOAD_BALANCER_DEPLOYMENT.md](../../../docs/setup/LOAD_BALANCER_DEPLOYMENT.md) for complete deployment guide.

## Security

- OS Login enabled (SSH keys managed by Google Cloud)
- IAP SSH only (no direct SSH from internet)
- CrowdSec monitors logs and blocks malicious IPs
- Caddy automatically obtains and renews Let's Encrypt certificates
- Security headers enabled by default

## Troubleshooting

See [troubleshooting section](../../../docs/setup/LOAD_BALANCER_DEPLOYMENT.md#troubleshooting) in the deployment guide.

---

**Last Updated:** December 31, 2024

