# EZ-VPN Frontend Dockerfile for Cloud Run
# Multi-stage build for optimized production image

# Build stage
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY . .

# Build the app
RUN npm run build

# Production stage - nginx to serve static files
FROM nginx:alpine

# Remove default nginx config
RUN rm /etc/nginx/conf.d/default.conf

# Copy custom nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy built assets from builder
COPY --from=builder /app/dist /usr/share/nginx/html

# Cloud Run expects PORT env var (nginx.conf uses 8080)
ENV PORT=8080

# Expose port
EXPOSE 8080

# Start nginx (runs as root by default in nginx:alpine for permissions)
CMD ["nginx", "-g", "daemon off;"]
