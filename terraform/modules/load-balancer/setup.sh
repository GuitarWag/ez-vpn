#!/bin/bash
# EZ-VPN Load Balancer Setup Script
# Install Caddy + CrowdSec (Docker) for load balancing and security
# Usage: sudo ./setup.sh vpn.wagnersilva.eu admin@wagnersilva.eu

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}This script must be run as root (use sudo)${NC}" 
   exit 1
fi

# Check arguments
if [ "$#" -lt 2 ]; then
    echo -e "${RED}Usage: $0 <domain> <admin_email>${NC}"
    echo -e "Example: $0 vpn.wagnersilva.eu admin@wagnersilva.eu"
    exit 1
fi

DOMAIN=$1
ADMIN_EMAIL=$2

echo -e "${GREEN}=== EZ-VPN Load Balancer Setup ===${NC}"
echo -e "Domain: ${YELLOW}${DOMAIN}${NC}"
echo -e "Admin Email: ${YELLOW}${ADMIN_EMAIL}${NC}"
echo ""

#################################################
# Step 1: Update System
#################################################
echo -e "${GREEN}Step 1: Updating system packages...${NC}"
apt-get update
apt-get upgrade -y
apt-get install -y curl wget apt-transport-https ca-certificates gnupg lsb-release

#################################################
# Step 2: Install Docker
#################################################
echo -e "${GREEN}Step 2: Installing Docker...${NC}"

# Add Docker's official GPG key
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/debian/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
chmod a+r /etc/apt/keyrings/docker.gpg

# Add the Docker repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/debian \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
apt-get update
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Start and enable Docker
systemctl enable docker
systemctl start docker

echo -e "${GREEN}Docker installed successfully!${NC}"
docker --version


#################################################
# Step 3: Install Caddy
#################################################
echo -e "${GREEN}Step 3: Installing Caddy...${NC}"

# Add Caddy repository
apt-get install -y debian-keyring debian-archive-keyring apt-transport-https
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list

# Install Caddy
apt-get update
apt-get install -y caddy

echo -e "${GREEN}Caddy installed successfully!${NC}"
caddy version

# Create log directory
mkdir -p /var/log/caddy
chown caddy:caddy /var/log/caddy

# Stop Caddy for now (will configure and start later)
systemctl stop caddy

#################################################
# Step 4: Create Caddyfile
#################################################
echo -e "${GREEN}Step 4: Creating Caddyfile configuration...${NC}"

cat > /etc/caddy/Caddyfile << 'CADDY_CONFIG'
# EZ-VPN Caddy Configuration
# Reverse proxy with automatic HTTPS

{
    # Global options
    email ADMIN_EMAIL_PLACEHOLDER
    admin off
}

# Main domain - Frontend
DOMAIN_PLACEHOLDER {
    # For now, just serve a placeholder
    respond "EZ-VPN Load Balancer is running! Configure your backend URLs." 200

    # TODO: Update with your Cloud Run frontend URL:
    # reverse_proxy https://your-frontend-url.run.app {
    #     header_up Host {upstream_hostport}
    #     header_up X-Forwarded-For {remote}
    #     header_up X-Forwarded-Proto {scheme}
    # }

    # Security headers
    header {
        Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"
        X-Frame-Options "DENY"
        X-Content-Type-Options "nosniff"
        X-XSS-Protection "1; mode=block"
        Referrer-Policy "strict-origin-when-cross-origin"
        -Server
    }

    # Logging for CrowdSec
    log {
        output file /var/log/caddy/access.log
        format json
    }

    encode gzip
}

# API subdomain - Backend (optional)
# api.DOMAIN_PLACEHOLDER {
#     reverse_proxy https://your-backend-url.run.app {
#         header_up Host {upstream_hostport}
#         header_up X-Forwarded-For {remote}
#         header_up X-Forwarded-Proto {scheme}
#     }
#
#     # CORS headers
#     @options method OPTIONS
#     handle @options {
#         header {
#             Access-Control-Allow-Origin *
#             Access-Control-Allow-Methods "GET, POST, DELETE, OPTIONS"
#             Access-Control-Allow-Headers "Content-Type, Authorization"
#         }
#         respond 204
#     }
#
#     log {
#         output file /var/log/caddy/api-access.log
#         format json
#     }
#
#     encode gzip
# }
CADDY_CONFIG

# Replace placeholders
sed -i "s/DOMAIN_PLACEHOLDER/${DOMAIN}/g" /etc/caddy/Caddyfile
sed -i "s/ADMIN_EMAIL_PLACEHOLDER/${ADMIN_EMAIL}/g" /etc/caddy/Caddyfile

echo -e "${GREEN}Caddyfile created at /etc/caddy/Caddyfile${NC}"


#################################################
# Step 5: Setup CrowdSec with Docker
#################################################
echo -e "${GREEN}Step 5: Setting up CrowdSec with Docker...${NC}"

# Create CrowdSec directories
mkdir -p /etc/crowdsec
mkdir -p /var/lib/crowdsec/data

# Create CrowdSec acquisition configuration for Caddy logs
cat > /etc/crowdsec/acquis.yaml << 'ACQUIS'
filenames:
  - /var/log/caddy/access.log
  - /var/log/caddy/api-access.log
labels:
  type: caddy

---
filenames:
  - /var/log/auth.log
  - /var/log/syslog
labels:
  type: syslog
ACQUIS

echo -e "${GREEN}Created CrowdSec acquisition config${NC}"

# Run CrowdSec container
echo -e "${YELLOW}Starting CrowdSec container...${NC}"
docker run -d \
  --name crowdsec \
  --restart unless-stopped \
  -e COLLECTIONS="crowdsecurity/linux crowdsecurity/caddy crowdsecurity/http-cve" \
  -v /etc/crowdsec/acquis.yaml:/etc/crowdsec/acquis.yaml:ro \
  -v /var/lib/crowdsec/data:/var/lib/crowdsec/data \
  -v /var/log/caddy:/var/log/caddy:ro \
  -v /var/log/auth.log:/var/log/auth.log:ro \
  -v /var/log/syslog:/var/log/syslog:ro \
  -p 8080:8080 \
  -p 6060:6060 \
  crowdsecurity/crowdsec:latest

echo -e "${GREEN}CrowdSec container started!${NC}"

# Wait for CrowdSec to initialize
echo -e "${YELLOW}Waiting for CrowdSec to initialize (15 seconds)...${NC}"
sleep 15

# Install firewall bouncer
echo -e "${GREEN}Installing CrowdSec firewall bouncer...${NC}"
docker exec crowdsec cscli bouncers add firewall-bouncer > /tmp/bouncer-key.txt
BOUNCER_KEY=$(cat /tmp/bouncer-key.txt | grep "Api key for" | awk '{print $NF}')

# Run firewall bouncer container
docker run -d \
  --name crowdsec-firewall-bouncer \
  --restart unless-stopped \
  --network host \
  --cap-add NET_ADMIN \
  --cap-add NET_RAW \
  -e CROWDSEC_LAPI_URL=http://localhost:8080 \
  -e CROWDSEC_LAPI_KEY="${BOUNCER_KEY}" \
  crowdsecurity/cs-firewall-bouncer:latest

echo -e "${GREEN}CrowdSec firewall bouncer installed!${NC}"

# Save bouncer key for reference
echo "${BOUNCER_KEY}" > /etc/crowdsec/bouncer-key.txt
chmod 600 /etc/crowdsec/bouncer-key.txt

echo -e "${GREEN}Bouncer API key saved to /etc/crowdsec/bouncer-key.txt${NC}"


#################################################
# Step 6: Start Caddy
#################################################
echo -e "${GREEN}Step 6: Starting Caddy...${NC}"

# Enable and start Caddy
systemctl enable caddy
systemctl start caddy

# Wait for Caddy to start
sleep 3

echo -e "${GREEN}Caddy is running!${NC}"

#################################################
# Step 7: Verification
#################################################
echo -e "${GREEN}Step 7: Verifying installation...${NC}"
echo ""

# Check Caddy status
echo -e "${YELLOW}Caddy Status:${NC}"
systemctl status caddy --no-pager | head -n 10

echo ""

# Check Docker containers
echo -e "${YELLOW}Docker Containers:${NC}"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo ""

# Check CrowdSec metrics
echo -e "${YELLOW}CrowdSec Metrics:${NC}"
docker exec crowdsec cscli metrics || true

echo ""

#################################################
# Final Instructions
#################################################
echo -e "${GREEN}=== Setup Complete! ===${NC}"
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo "1. Configure DNS A record for ${DOMAIN} pointing to this server's IP"
echo "2. Wait a few minutes for Let's Encrypt certificate to be issued"
echo "3. Update Caddyfile with your Cloud Run backend URLs:"
echo "   sudo nano /etc/caddy/Caddyfile"
echo "4. Reload Caddy after changes:"
echo "   sudo systemctl reload caddy"
echo ""
echo -e "${YELLOW}Useful Commands:${NC}"
echo "  Check Caddy logs:        sudo journalctl -u caddy -f"
echo "  Check Caddy access logs: sudo tail -f /var/log/caddy/access.log"
echo "  Check CrowdSec metrics:  docker exec crowdsec cscli metrics"
echo "  Check CrowdSec decisions: docker exec crowdsec cscli decisions list"
echo "  Check Docker containers: docker ps"
echo ""
echo -e "${GREEN}CrowdSec bouncer key saved at: /etc/crowdsec/bouncer-key.txt${NC}"
echo ""
echo -e "${YELLOW}Test your setup:${NC}"
echo "  curl -I https://${DOMAIN}"
echo ""

