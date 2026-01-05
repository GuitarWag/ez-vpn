# Changelog

All notable changes to the EZ-VPN project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-01-05

### 🎉 Initial Release

The first public release of EZ-VPN - a self-hosted, on-demand VPN solution built on Google Cloud Platform.

### ✨ Features

#### Frontend
- Modern React + TypeScript web interface with Tailwind CSS
- Country selection with 27 available locations worldwide
- Real-time VPN instance status monitoring
- One-click WireGuard configuration download
- QR code generation for mobile device setup
- Responsive design for desktop and mobile devices
- Clean, intuitive user interface

#### Backend
- FastAPI (Python) REST API deployed on Cloud Run
- On-demand VPN instance provisioning via Compute Engine
- Automatic WireGuard configuration generation
- Firestore integration for instance tracking
- Health check endpoints for monitoring
- Support for 27 global regions across 6 continents

#### Infrastructure
- Terraform Infrastructure as Code (IaC)
- Modular architecture for easy deployment
- Load balancer with Caddy reverse proxy
- CrowdSec integration for DDoS protection
- Automated cleanup via Cloud Functions (hourly schedule)
- Cloud Scheduler for automated maintenance
- Firewall rules for WireGuard (UDP 51820) and SSH access

#### Available Regions (27 Countries)
**Americas:**
- 🇧🇷 Brazil (São Paulo)
- 🇨🇱 Chile (Santiago)
- 🇺🇸 USA East (South Carolina)
- 🇺🇸 USA Central (Iowa)
- 🇨🇦 Canada (Montréal)

**Europe:**
- 🇧🇪 Belgium (Brussels)
- 🇳🇱 Netherlands (Amsterdam)
- 🇩🇪 Germany (Frankfurt)
- 🇨🇭 Switzerland (Zurich)
- 🇫🇮 Finland (Helsinki)
- 🇵🇱 Poland (Warsaw)
- 🇮🇹 Italy (Milan)
- 🇪🇸 Spain (Madrid)
- 🇬🇧 UK (London)
- 🇫🇷 France (Paris)

**Asia:**
- 🇸🇬 Singapore
- 🇯🇵 Japan (Tokyo)
- 🇮🇳 India (Mumbai)
- 🇮🇩 Indonesia (Jakarta)
- 🇹🇼 Taiwan (Taipei)
- 🇭🇰 Hong Kong
- 🇰🇷 South Korea (Seoul)

**Middle East:**
- 🇮🇱 Israel (Tel Aviv)
- 🇶🇦 Qatar (Doha)
- 🇦🇪 UAE (Dubai)

**Oceania:**
- 🇦🇺 Australia (Sydney)

**Africa:**
- 🇿🇦 South Africa (Johannesburg)

### 🔒 Security Features
- WireGuard protocol for modern, secure VPN connections
- CrowdSec integration for threat detection and prevention
- Automated firewall rules via Terraform
- HTTPS-only access via Caddy reverse proxy
- Service account with minimal required permissions

### 💰 Cost Optimization
- On-demand instance provisioning (pay only when in use)
- Hourly automated cleanup of expired VPN instances
- Cloud Run auto-scaling to zero when idle
- Firestore free tier for database operations
- Average cost: ~$2/month for typical usage
- 92% cost savings vs commercial VPN services (~$15/month)

### 📚 Documentation
- Comprehensive README with setup instructions
- Terraform environment setup guide
- Security guidelines for public repository
- Example environment files
- LinkedIn post templates for project showcase

### 🛠️ Developer Experience
- Modular Terraform architecture
- Environment-specific configurations
- .gitignore protection for sensitive files
- Example configuration files
- Clean separation of concerns (frontend/backend/infrastructure)

### 🌐 Public Service
- Free public VPN service available at https://vpn.wagnersilva.eu/
- No signup required, no payment, no catch
- Community-driven approach
- Open source for learning and self-hosting

### 📦 Deployment
- Backend: Cloud Run (containerized FastAPI)
- Frontend: Cloud Run (containerized React app)
- Infrastructure: Terraform modules for repeatable deployments
- CI/CD: Google Cloud Build integration

### 🔧 Technical Stack
- **Frontend**: React 18, TypeScript 5, Tailwind CSS 3, Vite
- **Backend**: Python 3.11, FastAPI, Pydantic
- **Infrastructure**: Terraform 1.5+, Google Cloud Platform
- **Database**: Firestore (NoSQL)
- **VPN**: WireGuard
- **Proxy**: Caddy 2
- **Security**: CrowdSec

### 📝 Notes
- Initial development time: ~2 weeks
- Tested across multiple regions and devices
- Production-ready deployment on GCP
- Built by a Brazilian developer living in Europe to solve the challenge of accessing content across regions without expensive VPN subscriptions

---

## Project Links

- **Live Service**: https://vpn.wagnersilva.eu/
- **GitHub Repository**: https://github.com/GuitarWag/ez-vpn
- **Documentation**: See README.md

---

## Future Considerations

Potential features for future releases:
- Multi-user support with authentication
- Usage analytics and bandwidth monitoring
- Additional VPN protocols (OpenVPN, IKEv2)
- Mobile apps (iOS, Android)
- API rate limiting
- Custom DNS configuration
- Split tunneling options
- Automated region performance testing

---

**Full Changelog**: https://github.com/GuitarWag/ez-vpn/commits/main
