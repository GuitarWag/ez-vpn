#!/bin/bash
# Caddy Installation and Configuration Script for EZ-VPN Load Balancer
set -e

echo "=== Starting Caddy Installation ==="

# Update system packages
apt-get update
apt-get install -y debian-keyring debian-archive-keyring apt-transport-https

# Add Caddy repository
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list

# Install Caddy
apt-get update
apt-get install -y caddy

echo "=== Caddy Installed Successfully ==="

# Create Caddyfile configuration
cat > /etc/caddy/Caddyfile << 'EOF'
# EZ-VPN Caddy Configuration
# Reverse proxy to Cloud Run services

{
    # Global options
    email ${ADMIN_EMAIL}
    admin off
}

${DOMAIN} {
    # Reverse proxy to Cloud Run frontend
    reverse_proxy ${FRONTEND_URL} {
        header_up Host {upstream_hostport}
        header_up X-Forwarded-For {remote}
        header_up X-Forwarded-Proto {scheme}
    }

    # Security headers
    header {
        # Enable HSTS
        Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"
        # Prevent clickjacking
        X-Frame-Options "DENY"
        # Prevent MIME sniffing
        X-Content-Type-Options "nosniff"
        # XSS Protection
        X-XSS-Protection "1; mode=block"
        # Referrer policy
        Referrer-Policy "strict-origin-when-cross-origin"
        # Remove server header
        -Server
    }

    # Logging
    log {
        output file /var/log/caddy/access.log
        format json
    }

    # Enable compression
    encode gzip

    # Rate limiting (handled by CrowdSec)
}

# API subdomain (optional)
api.${DOMAIN} {
    reverse_proxy ${BACKEND_URL} {
        header_up Host {upstream_hostport}
        header_up X-Forwarded-For {remote}
        header_up X-Forwarded-Proto {scheme}
    }

    # CORS headers for API
    @options method OPTIONS
    handle @options {
        header {
            Access-Control-Allow-Origin *
            Access-Control-Allow-Methods "GET, POST, DELETE, OPTIONS"
            Access-Control-Allow-Headers "Content-Type, Authorization"
        }
        respond 204
    }

    header {
        Strict-Transport-Security "max-age=31536000"
        X-Content-Type-Options "nosniff"
    }

    log {
        output file /var/log/caddy/api-access.log
        format json
    }

    encode gzip
}
EOF

# Create log directory
mkdir -p /var/log/caddy
chown caddy:caddy /var/log/caddy

# Enable and start Caddy
systemctl enable caddy
systemctl restart caddy

echo "=== Caddy Configuration Complete ==="
echo "Caddy is running and will automatically obtain Let's Encrypt certificates"

# Check Caddy status
systemctl status caddy --no-pager
