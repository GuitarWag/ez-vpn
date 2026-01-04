"""
Application Configuration
Environment variables and settings for EZ-VPN backend
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Application
    app_name: str = "EZ-VPN API"
    app_version: str = "1.0.0"
    environment: str = "development"  # development, staging, production
    debug: bool = False

    # GCP Configuration
    gcp_project_id: str
    gcp_region: str = "us-east1"

    # API Configuration
    api_prefix: str = "/api/v1"
    allowed_origins: list[str] = [
        "http://localhost:5173",  # Vite dev server
        "http://localhost:3000",
        "https://vpn.yourdomain.com",
    ]

    # Rate Limiting
    rate_limit_provisioning: str = "5/hour"  # 5 requests per hour per IP
    rate_limit_status: str = "60/hour"
    rate_limit_regions: str = "100/hour"
    rate_limit_delete: str = "10/hour"

    # WireGuard Configuration
    wireguard_port: int = 51820
    wireguard_network: str = "10.0.0.0/24"
    wireguard_server_ip: str = "10.0.0.1/24"
    wireguard_client_ip: str = "10.0.0.2/32"
    wireguard_dns: list[str] = ["1.1.1.1", "1.0.0.1"]

    # VPN Instance Configuration
    instance_machine_type: str = "e2-micro"
    instance_disk_size_gb: int = 10
    instance_disk_type: str = "pd-standard"
    instance_ttl_hours: int = 24

    # Firestore Configuration
    firestore_database: str = "(default)"  # Firestore database name
    firestore_collection: str = "vpn_instances"

    # Circuit Breaker Configuration
    circuit_breaker_failure_threshold: int = 5
    circuit_breaker_timeout_seconds: int = 60
    circuit_breaker_retry_seconds: int = 30

    # Logging
    log_level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR
    log_json: bool = True

    # Resource Quotas
    max_instances_per_region: int = 10
    max_instances_global: int = 100

    # GCP Credentials
    google_application_credentials: str = "./sa-key.json"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Region Mapping - Country to GCP Region
REGION_MAPPING = {
    # Americas
    "Brazil": {
        "region": "southamerica-east1",
        "zone": "southamerica-east1-a",
        "city": "São Paulo",
        "country_code": "BR",
    },
    "Chile": {
        "region": "southamerica-west1",
        "zone": "southamerica-west1-a",
        "city": "Santiago",
        "country_code": "CL",
    },
    "USA (East)": {
        "region": "us-east1",
        "zone": "us-east1-b",
        "city": "South Carolina",
        "country_code": "US",
    },
    "USA (Central)": {
        "region": "us-central1",
        "zone": "us-central1-a",
        "city": "Iowa",
        "country_code": "US",
    },
    "USA (West)": {
        "region": "us-west1",
        "zone": "us-west1-a",
        "city": "Oregon",
        "country_code": "US",
    },
    "Canada": {
        "region": "northamerica-northeast1",
        "zone": "northamerica-northeast1-a",
        "city": "Montreal",
        "country_code": "CA",
    },
    # Europe
    "UK": {
        "region": "europe-west2",
        "zone": "europe-west2-a",
        "city": "London",
        "country_code": "GB",
    },
    "Belgium": {
        "region": "europe-west1",
        "zone": "europe-west1-b",
        "city": "Brussels",
        "country_code": "BE",
    },
    "Netherlands": {
        "region": "europe-west4",
        "zone": "europe-west4-a",
        "city": "Amsterdam",
        "country_code": "NL",
    },
    "Germany": {
        "region": "europe-west3",
        "zone": "europe-west3-a",
        "city": "Frankfurt",
        "country_code": "DE",
    },
    "Switzerland": {
        "region": "europe-west6",
        "zone": "europe-west6-a",
        "city": "Zürich",
        "country_code": "CH",
    },
    "Finland": {
        "region": "europe-north1",
        "zone": "europe-north1-a",
        "city": "Hamina",
        "country_code": "FI",
    },
    "Poland": {
        "region": "europe-central2",
        "zone": "europe-central2-a",
        "city": "Warsaw",
        "country_code": "PL",
    },
    "Italy": {
        "region": "europe-west8",
        "zone": "europe-west8-a",
        "city": "Milan",
        "country_code": "IT",
    },
    "Spain": {
        "region": "europe-southwest1",
        "zone": "europe-southwest1-a",
        "city": "Madrid",
        "country_code": "ES",
    },
    "France": {
        "region": "europe-west9",
        "zone": "europe-west9-a",
        "city": "Paris",
        "country_code": "FR",
    },
    # Asia Pacific
    "India": {
        "region": "asia-south1",
        "zone": "asia-south1-a",
        "city": "Mumbai",
        "country_code": "IN",
    },
    "Singapore": {
        "region": "asia-southeast1",
        "zone": "asia-southeast1-a",
        "city": "Singapore",
        "country_code": "SG",
    },
    "Indonesia": {
        "region": "asia-southeast2",
        "zone": "asia-southeast2-a",
        "city": "Jakarta",
        "country_code": "ID",
    },
    "Taiwan": {
        "region": "asia-east1",
        "zone": "asia-east1-a",
        "city": "Taiwan",
        "country_code": "TW",
    },
    "Hong Kong": {
        "region": "asia-east2",
        "zone": "asia-east2-a",
        "city": "Hong Kong",
        "country_code": "HK",
    },
    "Japan": {
        "region": "asia-northeast1",
        "zone": "asia-northeast1-a",
        "city": "Tokyo",
        "country_code": "JP",
    },
    "South Korea": {
        "region": "asia-northeast3",
        "zone": "asia-northeast3-a",
        "city": "Seoul",
        "country_code": "KR",
    },
    "Australia": {
        "region": "australia-southeast1",
        "zone": "australia-southeast1-a",
        "city": "Sydney",
        "country_code": "AU",
    },
    # Middle East
    "Israel": {
        "region": "me-west1",
        "zone": "me-west1-a",
        "city": "Tel Aviv",
        "country_code": "IL",
    },
    "Qatar": {
        "region": "me-central1",
        "zone": "me-central1-a",
        "city": "Doha",
        "country_code": "QA",
    },
    # Africa
    "South Africa": {
        "region": "africa-south1",
        "zone": "africa-south1-a",
        "city": "Johannesburg",
        "country_code": "ZA",
    },
}


def get_supported_countries() -> list[str]:
    """Get list of supported country names"""
    return list(REGION_MAPPING.keys())


def validate_country(country: str) -> bool:
    """Check if country is supported"""
    return country in REGION_MAPPING


def get_region_info(country: str) -> dict | None:
    """Get region information for a country"""
    return REGION_MAPPING.get(country)
