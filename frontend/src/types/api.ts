/**
 * API Type Definitions for EZ-VPN Frontend
 */

export interface Region {
  country: string;
  country_code: string;
  region: string;
  city: string;
  estimated_latency_ms: number | null;
  available: boolean;
}

export interface ProvisionRequest {
  country: string;
  client_public_key: string;
}

export interface ProvisionResponse {
  status: string;
  instance_id: string;
  config: {
    server_public_key: string;
    server_endpoint: string;
    server_port: number;
    client_address: string;
    dns_servers: string[];
    allowed_ips: string;
  };
  config_file: string;  // WireGuard config text
  qr_code: string;  // base64 encoded PNG
  expires_at: string;  // ISO 8601 timestamp
  region_info: {
    country: string;
    region: string;
    city: string;
  };
}

// Alias for backwards compatibility
export type ProvisionResponseLegacy = {
  instance_id: string;
  region: string;
  country: string;
  external_ip: string;
  wireguard_port: number;
  client_config: string;
  qr_code: string;
  expires_at: string;
  time_remaining_hours: number;
};

export interface StatusResponse {
  instance_id: string;
  status: string;
  region: string;
  country: string;
  external_ip: string | null;
  created_at: string;
  expires_at: string;
  time_remaining_seconds: number;
}

export interface HealthCheckResponse {
  status: string;
  timestamp: string;
  uptime_seconds: number;
  services: {
    firestore: boolean;
    compute: boolean;
    secrets: boolean;
  };
}

export interface ErrorResponse {
  detail: string;
}

export type VpnStatus = 'provisioning' | 'active' | 'expired' | 'deleted' | 'failed';
