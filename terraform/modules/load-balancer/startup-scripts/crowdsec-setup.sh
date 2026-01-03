#!/bin/bash
# CrowdSec Installation and Configuration Script for EZ-VPN Load Balancer
set -e

echo "=== Starting CrowdSec Installation ==="

# Add CrowdSec repository
curl -s https://packagecloud.io/install/repositories/crowdsec/crowdsec/script.deb.sh | bash

# Install CrowdSec
apt-get update
apt-get install -y crowdsec
apt-get install -y crowdsec-firewall-bouncer-iptables

echo "=== CrowdSec Installed Successfully ==="

# Install collections for web protection
cscli collections install crowdsecurity/linux
cscli collections install crowdsecurity/caddy
cscli collections install crowdsecurity/http-cve
cscli collections install crowdsecurity/whitelist-good-actors

echo "=== Installed CrowdSec Collections ==="

# Configure CrowdSec for Caddy logs
cat > /etc/crowdsec/acquis.yaml << 'EOF'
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
EOF

echo "=== Configured Log Acquisition ==="

# Enable and start CrowdSec
systemctl enable crowdsec
systemctl restart crowdsec

# Wait for CrowdSec to start
sleep 5

# Configure firewall bouncer
systemctl enable crowdsec-firewall-bouncer
systemctl restart crowdsec-firewall-bouncer

echo "=== CrowdSec Services Started ==="

# Display CrowdSec status
cscli metrics
cscli hub list

echo "=== CrowdSec Installation Complete ==="
echo "CrowdSec is actively monitoring Caddy logs and system logs"
echo "Firewall bouncer will automatically block malicious IPs"

# Optional: Enroll in CrowdSec console (requires manual token)
# cscli console enroll <TOKEN>
