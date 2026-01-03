# EZ-VPN Frontend

React + TypeScript + Vite frontend for the EZ-VPN instant WireGuard VPN service.

## Tech Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **Axios** - HTTP client
- **qrcode.react** - QR code generation for mobile setup

## Features

- 🌍 Country selector with 11 supported regions
- ⚡ Real-time VPN provisioning (30-60 seconds)
- 📱 QR code generation for mobile WireGuard setup
- 💾 Configuration file download for desktop
- 📋 One-click copy to clipboard
- ⏱️ Auto-expiring 24-hour VPN connections
- 🎨 Responsive design with Tailwind CSS
- ♿ Accessible components

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- Backend API running (see `../backend/README.md`)

### Installation

```bash
# Install dependencies
npm install

# Copy environment template
cp .env.example .env.local

# Start development server
npm run dev
```

The app will be available at http://localhost:3000

### Environment Variables

Create a `.env.local` file:

```bash
# API endpoint (defaults to /api/v1 with Vite proxy)
VITE_API_BASE_URL=/api/v1

# For remote backend:
# VITE_API_BASE_URL=https://your-backend.run.app/api/v1
```

## Development

```bash
# Start dev server with hot reload
npm run dev

# Type checking
npm run build

# Lint code
npm run lint

# Run tests
npm test
```

### Development with Backend Proxy

The Vite dev server is configured to proxy `/api` requests to `http://localhost:8000` (backend).

Start both servers:

```bash
# Terminal 1: Backend
cd ../backend
uvicorn app.main:app --reload --port 8000

# Terminal 2: Frontend
npm run dev
```

## Project Structure

```
frontend/
├── public/              # Static assets
├── src/
│   ├── components/      # React components
│   │   ├── common/      # Shared components (LoadingSpinner, etc.)
│   │   ├── layout/      # Layout components (Header, Footer)
│   │   └── vpn/         # VPN-specific components
│   ├── services/        # API client and services
│   ├── types/           # TypeScript type definitions
│   ├── utils/           # Utility functions
│   ├── App.tsx          # Main app component
│   ├── main.tsx         # Entry point
│   └── index.css        # Global styles + Tailwind
├── index.html           # HTML template
├── vite.config.ts       # Vite configuration
├── tailwind.config.js   # Tailwind CSS config
└── tsconfig.json        # TypeScript config
```

## Components

### CountrySelector

Displays available VPN regions and allows user selection.

```tsx
<CountrySelector
  onSelect={(country) => console.log(country)}
  selectedCountry={selectedCountry}
  disabled={false}
/>
```

### VpnConfiguration

Shows QR code, configuration file, and connection details.

```tsx
<VpnConfiguration
  vpnData={provisionResponse}
  onNewConnection={() => reset()}
/>
```

### LoadingSpinner

Animated loading indicator.

```tsx
<LoadingSpinner message="Provisioning your VPN..." />
```

## API Integration

The frontend communicates with the backend via the `api.ts` service:

```typescript
import { getRegions, provisionVpn, getVpnStatus } from './services/api';

// Get available regions
const regions = await getRegions();

// Provision new VPN
const vpn = await provisionVpn({ country: 'United States' });

// Check VPN status
const status = await getVpnStatus(instanceId);
```

## Building for Production

```bash
# Build optimized production bundle
npm run build

# Preview production build locally
npm run preview
```

Output will be in `dist/` directory.

### Production Deployment

The production build is a static site that can be deployed to:

- **Cloud Run** (with nginx or caddy)
- **Cloud Storage + Cloud CDN**
- **Vercel / Netlify**
- **Firebase Hosting**

#### Example: Deploy to Cloud Run with Caddy

```dockerfile
FROM node:18 AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM caddy:2-alpine
COPY --from=builder /app/dist /usr/share/caddy
COPY Caddyfile /etc/caddy/Caddyfile
```

## Styling

The app uses Tailwind CSS with custom utility classes defined in `src/index.css`:

- `.btn-primary` - Primary action button
- `.btn-secondary` - Secondary button
- `.card` - Card container with shadow
- `.input` - Form input field

### Color Palette

Primary blue scale defined in `tailwind.config.js`:

- `primary-50` to `primary-900`

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+

## Performance

- Lazy loading of QR code component
- Optimized bundle size with Vite
- Tree-shaking of unused code
- Code splitting for better caching

## Security

- HTTPS enforced in production
- CORS configured on backend
- Rate limiting on API endpoints
- No sensitive data stored in localStorage
- QR codes generated client-side when possible

## License

MIT

## Support

For issues or questions, please open a GitHub issue.
