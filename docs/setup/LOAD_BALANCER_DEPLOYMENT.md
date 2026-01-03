# Load Balancer Deployment Guide

## Overview

The EZ-VPN load balancer is an always-on `e2-micro` VM instance running:
- **Caddy** - Modern reverse proxy with automatic HTTPS (Let's Encrypt)
- **CrowdSec** - Collaborative IPS (Intrusion Prevention System) running in Docker
- **CrowdSec Firewall Bouncer** - Automatically blocks malicious IPs

## Architecture

```
Internet → vpn.wagnersilva.eu (DNS A record)
         ↓
    Load Balancer VM (e2-micro, static IP)
         ↓
    Caddy (reverse proxy + auto HTTPS)
         ↓
    CrowdSec (security monitoring via Docker)
         ↓
    Cloud Run Services (frontend/backend)
```

## Cost Estimate

- **e2-micro VM**: ~$6/month (always-on, not preemptible)
- **10GB disk**: ~$0.40/month
- **Static IP**: ~$3/month
- **Egress**: Varies by traffic
- **Total**: ~$10/month (baseline)

Much cheaper than Cloud Load Balancer ($18/month) and provides better security with CrowdSec.

---

## Deployment Steps

### 1. Deploy Infrastructure with Terraform

```bash
cd terraform/environments/dev

# Initialize Terraform (first time only)
terraform init

# Review what will be created
terraform plan

# Deploy the load balancer VM
terraform apply
```

**Expected resources:**
- 1 static external IP
- 1 e2-micro VM instance
- 3 firewall rules (HTTP, HTTPS, IAP SSH)

**Terraform outputs:**
```
load_balancer_ip          = "34.XX.XX.XX"
load_balancer_domain      = "vpn.wagnersilva.eu"
load_balancer_dns_record  = "vpn.wagnersilva.eu -> 34.XX.XX.XX"
load_balancer_ssh_command = "gcloud compute ssh ..."
```

### 2. Configure DNS

Add an A record for your domain pointing to the load balancer IP:

```
Type: A
Name: vpn (or @)
Value: 34.XX.XX.XX (from Terraform output)
TTL: 300
```

**DNS Providers:**
- Cloudflare: DNS → Add record
- Google Cloud DNS: Create record set
- Route53: Create record

### 3. SSH into the Load Balancer

Use the SSH command from Terraform output:

```bash
gcloud compute ssh wagnersilva-eu-load-balancer \
  --zone=us-central1-a \
  --tunnel-through-iap \
  --project=wagnersilva-eu
```

Or copy the command from:
```bash
terraform output -raw load_balancer_ssh_command
```

### 4. Copy setup.sh to the VM

From your local machine:

```bash
# Copy setup.sh to the VM
gcloud compute scp \
  terraform/modules/load-balancer/setup.sh \
  wagnersilva-eu-load-balancer:~/ \
  --zone=us-central1-a \
  --tunnel-through-iap \
  --project=wagnersilva-eu
```

### 5. Run the Setup Script

SSH into the VM and run the setup script:

```bash
# Make it executable
chmod +x setup.sh

# Run as root
sudo ./setup.sh vpn.wagnersilva.eu admin@wagnersilva.eu
```

The script will:
1. ✅ Update system packages
2. ✅ Install Docker
3. ✅ Install Caddy
4. ✅ Create Caddyfile configuration
5. ✅ Start CrowdSec in Docker
6. ✅ Install CrowdSec firewall bouncer
7. ✅ Start Caddy with automatic HTTPS

**Expected duration:** 3-5 minutes

### 6. Verify Installation

After the script completes, verify everything is running:

```bash
# Check Caddy status
sudo systemctl status caddy

# Check Docker containers
docker ps

# Check CrowdSec metrics
docker exec crowdsec cscli metrics

# Test HTTPS (wait 1-2 minutes for Let's Encrypt)
curl -I https://vpn.wagnersilva.eu
```

---

## Configuration

### Update Backend URLs

The initial Caddyfile serves a placeholder. Update it with your Cloud Run URLs:

```bash
sudo nano /etc/caddy/Caddyfile
```

Uncomment and update the reverse_proxy directives:

```caddy
vpn.wagnersilva.eu {
    reverse_proxy https://your-frontend-xxxxx.run.app {
        header_up Host {upstream_hostport}
        header_up X-Forwarded-For {remote}
        header_up X-Forwarded-Proto {scheme}
    }
    
    # ... rest of config
}

# Uncomment for API subdomain
api.vpn.wagnersilva.eu {
    reverse_proxy https://your-backend-xxxxx.run.app {
        header_up Host {upstream_hostport}
        header_up X-Forwarded-For {remote}
        header_up X-Forwarded-Proto {scheme}
    }
    
    # ... CORS config
}
```

Reload Caddy after changes:

```bash
sudo systemctl reload caddy
```

### Configure CrowdSec Collections

The setup script installs these collections by default:
- `crowdsecurity/linux` - Linux system protection
- `crowdsecurity/caddy` - Caddy log parsing
- `crowdsecurity/http-cve` - HTTP vulnerability protection

Add more collections:

```bash
# List available collections
docker exec crowdsec cscli collections list

# Install additional collections
docker exec crowdsec cscli collections install crowdsecurity/sshd
```

### Enroll in CrowdSec Console (Optional)

Get better insights by enrolling in the CrowdSec console:

1. Go to https://app.crowdsec.net/
2. Create an account
3. Get your enrollment token
4. Enroll the instance:

```bash
docker exec crowdsec cscli console enroll YOUR_TOKEN
```

---

## Management Commands

### Caddy Commands

```bash
# Check Caddy status
sudo systemctl status caddy

# Reload configuration (after editing Caddyfile)
sudo systemctl reload caddy

# Restart Caddy
sudo systemctl restart caddy

# View Caddy logs
sudo journalctl -u caddy -f

# View access logs
sudo tail -f /var/log/caddy/access.log

# Test Caddyfile syntax
caddy validate --config /etc/caddy/Caddyfile
```

### CrowdSec Commands

```bash
# Check CrowdSec metrics
docker exec crowdsec cscli metrics

# List blocked IPs
docker exec crowdsec cscli decisions list

# Ban an IP manually
docker exec crowdsec cscli decisions add --ip 1.2.3.4

# Unban an IP
docker exec crowdsec cscli decisions delete --ip 1.2.3.4

# View CrowdSec alerts
docker exec crowdsec cscli alerts list

# Check installed collections
docker exec crowdsec cscli collections list

# Update CrowdSec hub
docker exec crowdsec cscli hub update

# Upgrade CrowdSec hub items
docker exec crowdsec cscli hub upgrade
```

### Docker Commands

```bash
# List running containers
docker ps

# View CrowdSec logs
docker logs crowdsec -f

# View firewall bouncer logs
docker logs crowdsec-firewall-bouncer -f

# Restart CrowdSec
docker restart crowdsec

# Stop all containers
docker stop crowdsec crowdsec-firewall-bouncer

# Start all containers
docker start crowdsec crowdsec-firewall-bouncer
```

---

## Troubleshooting

### Let's Encrypt Certificate Not Issued

**Symptoms:**
- `curl -I https://vpn.wagnersilva.eu` returns SSL error
- Caddy logs show certificate errors

**Solutions:**
1. Verify DNS is propagating:
   ```bash
   dig vpn.wagnersilva.eu
   # Should show your load balancer IP
   ```

2. Check Caddy logs:
   ```bash
   sudo journalctl -u caddy -n 100
   ```

3. Ensure ports 80 and 443 are open:
   ```bash
   sudo netstat -tlnp | grep -E ':(80|443)'
   ```

4. Wait 5-10 minutes - Let's Encrypt has rate limits

### CrowdSec Not Blocking IPs

**Symptoms:**
- Malicious IPs not getting blocked
- `cscli decisions list` shows decisions but IPs not blocked

**Solutions:**
1. Check firewall bouncer logs:
   ```bash
   docker logs crowdsec-firewall-bouncer
   ```

2. Verify firewall bouncer is running:
   ```bash
   docker ps | grep bouncer
   ```

3. Check iptables rules:
   ```bash
   sudo iptables -L -n | grep CROWDSEC
   ```

4. Restart firewall bouncer:
   ```bash
   docker restart crowdsec-firewall-bouncer
   ```

### Caddy Not Starting

**Symptoms:**
- `sudo systemctl status caddy` shows failed
- Port 80/443 already in use

**Solutions:**
1. Check what's using the ports:
   ```bash
   sudo lsof -i :80
   sudo lsof -i :443
   ```

2. Validate Caddyfile syntax:
   ```bash
   caddy validate --config /etc/caddy/Caddyfile
   ```

3. Check Caddy logs:
   ```bash
   sudo journalctl -u caddy -n 50
   ```

### Can't SSH into VM

**Symptoms:**
- SSH connection times out
- Permission denied

**Solutions:**
1. Use IAP tunnel (not direct SSH):
   ```bash
   gcloud compute ssh ... --tunnel-through-iap
   ```

2. Check firewall rules:
   ```bash
   gcloud compute firewall-rules list | grep iap
   ```

3. Verify OS Login is enabled:
   ```bash
   gcloud compute instances describe wagnersilva-eu-load-balancer \
     --zone=us-central1-a \
     --format="get(metadata.items[enable-oslogin])"
   ```

---

## Monitoring

### Key Metrics to Monitor

1. **VM Health:**
   - CPU usage (should be <30% normally)
   - Memory usage (e2-micro has 1GB RAM)
   - Disk usage

2. **Caddy:**
   - Request rate
   - Error rate (5xx responses)
   - Response times

3. **CrowdSec:**
   - Alerts triggered
   - IPs banned
   - Attack patterns detected

### View Real-time Metrics

```bash
# System resources
top

# Disk usage
df -h

# CrowdSec metrics
docker exec crowdsec cscli metrics

# Caddy access log (real-time)
sudo tail -f /var/log/caddy/access.log | jq
```

---

## Security Best Practices

1. **Keep Software Updated:**
   ```bash
   # Update system packages
   sudo apt update && sudo apt upgrade -y
   
   # Update CrowdSec hub
   docker exec crowdsec cscli hub update
   docker exec crowdsec cscli hub upgrade
   
   # Update Caddy (when new version available)
   sudo apt update && sudo apt install caddy
   ```

2. **Monitor CrowdSec Alerts:**
   ```bash
   docker exec crowdsec cscli alerts list
   ```

3. **Review Firewall Rules:**
   ```bash
   gcloud compute firewall-rules list --project=wagnersilva-eu
   ```

4. **Use OS Login (Already Configured):**
   - SSH keys managed by Google Cloud
   - No need to manage authorized_keys manually

5. **Backup Configuration:**
   ```bash
   # Backup Caddyfile
   sudo cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.backup
   
   # Backup CrowdSec config
   sudo tar -czf crowdsec-backup.tar.gz /etc/crowdsec /var/lib/crowdsec
   ```

---

## Maintenance

### Update Docker Containers

```bash
# Pull latest CrowdSec images
docker pull crowdsecurity/crowdsec:latest
docker pull crowdsecurity/cs-firewall-bouncer:latest

# Recreate containers with new images
docker stop crowdsec crowdsec-firewall-bouncer
docker rm crowdsec crowdsec-firewall-bouncer

# Re-run setup.sh or manually recreate containers
```

### Restart Everything

```bash
# Restart Caddy
sudo systemctl restart caddy

# Restart CrowdSec containers
docker restart crowdsec crowdsec-firewall-bouncer

# Full system reboot (if needed)
sudo reboot
```

---

## Cost Optimization

Current setup is already optimized:
- ✅ Using e2-micro (cheapest VM)
- ✅ Using default VPC (no NAT costs)
- ✅ Using CrowdSec (free, open-source)
- ✅ Using Caddy (free, automatic HTTPS)

**Monthly cost:** ~$10/month

**Alternative:** Cloud Load Balancer would cost ~$18/month without CrowdSec.

---

## Next Steps

After successful deployment:

1. ✅ Deploy Cloud Run services (frontend/backend)
2. ✅ Update Caddyfile with Cloud Run URLs
3. ✅ Test end-to-end VPN provisioning
4. ✅ Set up monitoring and alerts
5. ✅ Configure CrowdSec console for insights

---

**Last Updated:** December 31, 2024  
**Terraform Module:** `terraform/modules/load-balancer`  
**Setup Script:** `terraform/modules/load-balancer/setup.sh`  
**Architecture:** Default VPC + e2-micro + Caddy + CrowdSec (Docker)

