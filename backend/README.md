# EZ-VPN Backend

FastAPI-based backend for VPN-as-a-Service platform.

## Quick Start

### Local Development

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt -r requirements-dev.txt

# Copy environment file
cp .env.example .env
# Edit .env with your GCP project ID

# Run development server
uvicorn app.main:app --reload --port 8080
```

API will be available at: http://localhost:8080

- API docs: http://localhost:8080/docs
- Health check: http://localhost:8080/api/v1/health

### Docker Development

```bash
# Build Docker image
docker build -t ez-vpn-backend:dev -f Dockerfile.dev .

# Run container
docker run -p 8080:8080 --env-file .env ez-vpn-backend:dev
```

## Project Structure

```
backend/
├── app/
│   ├── api/v1/          # API endpoints
│   │   ├── health.py    # Health check endpoint
│   │   ├── provision.py # VPN provisioning
│   │   ├── status.py    # Instance status
│   │   └── regions.py   # Available regions
│   ├── services/        # Business logic
│   ├── models/          # Pydantic models
│   ├── core/            # Core utilities
│   ├── utils/           # Helper functions
│   ├── config.py        # Configuration
│   └── main.py          # FastAPI app
├── tests/               # Test suite
├── requirements.txt     # Dependencies
└── .env                 # Environment variables (not in git)
```

## API Endpoints

### v1 API (Production)

All endpoints are prefixed with `/api/v1`

- **GET /health** - Health check (unlimited)
- **POST /vpn/provision** - Provision VPN (5/hour per IP)
- **GET /vpn/status/{instance_id}** - Get status (60/hour per IP)
- **GET /vpn/regions** - List regions (100/hour per IP)
- **DELETE /vpn/{instance_id}** - Delete VPN (10/hour per IP)

Rate limits are enforced per client IP address.

## Configuration

See `.env.example` for all available environment variables.

Key settings:
- `GCP_PROJECT_ID` - Your GCP project
- `ENVIRONMENT` - development, staging, or production
- `DEBUG` - Enable debug mode and API docs
- Rate limiting settings for each endpoint

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/unit/test_provision.py
```

## Deployment

### Cloud Run

```bash
# Build production image
docker build -t gcr.io/YOUR_PROJECT/ez-vpn-backend:latest .

# Push to Container Registry
docker push gcr.io/YOUR_PROJECT/ez-vpn-backend:latest

# Deploy to Cloud Run
gcloud run deploy ez-vpn-backend \
  --image gcr.io/YOUR_PROJECT/ez-vpn-backend:latest \
  --platform managed \
  --region us-east1 \
  --allow-unauthenticated
```

## Development Status

### ✅ Completed (Phase 1)
- Project structure
- FastAPI application setup
- Health check endpoint
- Configuration management
- Rate limiting framework
- Logging infrastructure
- API endpoint skeletons

### 🚧 In Progress (Phase 2)
- GCP Compute Engine integration
- WireGuard key generation
- Firestore database operations
- Secret Manager integration
- Provisioning logic
- Circuit breaker implementation

### 📋 Planned (Phase 3+)
- Frontend integration
- Monitoring and alerting
- Security hardening
- Performance optimization

## Contributing

1. Create feature branch
2. Make changes
3. Run tests: `pytest`
4. Run linter: `ruff check .`
5. Format code: `black .`
6. Submit pull request

## License

MIT License - See LICENSE file
