"""
GCP Compute Engine Service
VPN instance provisioning and management
"""

from typing import Optional
import structlog
from google.cloud import compute_v1
from google.api_core.exceptions import GoogleAPIError, NotFound

from app.config import get_settings, REGION_MAPPING

logger = structlog.get_logger()
settings = get_settings()


class ComputeEngineService:
    """Service for GCP Compute Engine operations"""

    def __init__(self):
        """Initialize Compute Engine clients"""
        try:
            self.instances_client = compute_v1.InstancesClient()
            self.addresses_client = compute_v1.AddressesClient()
            logger.info("compute_engine_clients_initialized")
        except Exception as e:
            logger.error("compute_engine_client_initialization_failed", error=str(e))
            raise

    def generate_instance_name(self, country: str) -> str:
        """
        Generate unique instance name.

        Args:
            country: Country name from REGION_MAPPING

        Returns:
            Unique instance name
        """
        import uuid
        import time

        timestamp = int(time.time())
        short_uuid = str(uuid.uuid4())[:8]
        country_code = REGION_MAPPING[country]["country_code"].lower()

        instance_name = f"vpn-{country_code}-{timestamp}-{short_uuid}"

        logger.info("instance_name_generated", name=instance_name, country=country)
        return instance_name

    def generate_startup_script(
        self,
        server_private_key: str,
        client_public_key: str,
        wireguard_port: int,
        server_ip: str = "10.0.0.1/24",
        client_ip: str = "10.0.0.2/32",
    ) -> str:
        """
        Generate startup script for VPN instance.

        Args:
            server_private_key: WireGuard server private key
            client_public_key: Client's public key
            wireguard_port: WireGuard port
            server_ip: Server VPN IP address
            client_ip: Client allowed IP address

        Returns:
            Bash startup script
        """
        script = f"""#!/bin/bash
set -e

# Update system
apt-get update
apt-get install -y wireguard wireguard-tools ufw

# Enable IP forwarding
echo "net.ipv4.ip_forward=1" >> /etc/sysctl.conf
echo "net.ipv6.conf.all.forwarding=1" >> /etc/sysctl.conf
sysctl -p

# Create WireGuard configuration
cat > /etc/wireguard/wg0.conf << 'EOF'
[Interface]
PrivateKey = {server_private_key}
Address = {server_ip}
ListenPort = {wireguard_port}
PostUp = iptables -A FORWARD -i wg0 -j ACCEPT; iptables -t nat -A POSTROUTING -o ens4 -j MASQUERADE
PostDown = iptables -D FORWARD -i wg0 -j ACCEPT; iptables -t nat -D POSTROUTING -o ens4 -j MASQUERADE

[Peer]
PublicKey = {client_public_key}
AllowedIPs = {client_ip}
EOF

# Set proper permissions
chmod 600 /etc/wireguard/wg0.conf

# Configure firewall
ufw --force enable
ufw allow {wireguard_port}/udp
ufw allow 22/tcp  # SSH via IAP
ufw reload

# Start WireGuard
systemctl enable wg-quick@wg0
systemctl start wg-quick@wg0

# Log success
logger "WireGuard VPN instance configured and started"
"""

        logger.info("startup_script_generated")
        return script

    async def create_instance(
        self,
        instance_name: str,
        country: str,
        startup_script: str,
    ) -> compute_v1.Instance:
        """
        Create VPN compute instance.

        Args:
            instance_name: Unique instance name
            country: Country from REGION_MAPPING
            startup_script: Startup script content

        Returns:
            Created instance object

        Raises:
            GoogleAPIError: If instance creation fails
        """
        try:
            region_info = REGION_MAPPING[country]
            zone = region_info["zone"]
            region = region_info["region"]

            # Instance configuration
            disk = compute_v1.AttachedDisk()
            disk.auto_delete = True
            disk.boot = True
            disk.initialize_params = compute_v1.AttachedDiskInitializeParams()
            disk.initialize_params.source_image = "projects/debian-cloud/global/images/family/debian-12"
            disk.initialize_params.disk_size_gb = settings.instance_disk_size_gb
            disk.initialize_params.disk_type = f"zones/{zone}/diskTypes/{settings.instance_disk_type}"

            # Network configuration (using default VPC)
            network_interface = compute_v1.NetworkInterface()
            network_interface.network = "global/networks/default"
            # Default VPC has auto-created subnets, no need to specify subnetwork

            # Access config for external IP
            access_config = compute_v1.AccessConfig()
            access_config.name = "External NAT"
            access_config.type_ = "ONE_TO_ONE_NAT"
            network_interface.access_configs = [access_config]

            # Metadata
            metadata = compute_v1.Metadata()
            metadata.items = [
                compute_v1.Items(key="startup-script", value=startup_script),
                compute_v1.Items(key="enable-oslogin", value="FALSE"),
            ]

            # Instance resource
            instance = compute_v1.Instance()
            instance.name = instance_name
            instance.machine_type = f"zones/{zone}/machineTypes/{settings.instance_machine_type}"
            instance.disks = [disk]
            instance.network_interfaces = [network_interface]
            instance.metadata = metadata
            instance.tags = compute_v1.Tags(items=["vpn-server"])

            # Service account
            service_account = compute_v1.ServiceAccount()
            service_account.email = "default"
            service_account.scopes = [
                "https://www.googleapis.com/auth/cloud-platform",
            ]
            instance.service_accounts = [service_account]

            # Create instance
            operation = self.instances_client.insert(
                project=settings.gcp_project_id,
                zone=zone,
                instance_resource=instance,
            )

            # Wait for operation to complete
            operation.result(timeout=300)

            # Get created instance
            created_instance = self.instances_client.get(
                project=settings.gcp_project_id,
                zone=zone,
                instance=instance_name,
            )

            logger.info(
                "compute_instance_created",
                instance_name=instance_name,
                zone=zone,
            )

            return created_instance

        except GoogleAPIError as e:
            logger.error(
                "compute_instance_creation_failed",
                instance_name=instance_name,
                error=str(e),
            )
            raise

    async def get_instance(
        self,
        instance_name: str,
        zone: str,
    ) -> Optional[compute_v1.Instance]:
        """
        Get instance by name and zone.

        Args:
            instance_name: Instance name
            zone: GCP zone

        Returns:
            Instance object or None if not found
        """
        try:
            instance = self.instances_client.get(
                project=settings.gcp_project_id,
                zone=zone,
                instance=instance_name,
            )

            logger.info("compute_instance_retrieved", instance_name=instance_name)
            return instance

        except NotFound:
            logger.warning("compute_instance_not_found", instance_name=instance_name)
            return None
        except GoogleAPIError as e:
            logger.error(
                "compute_instance_retrieval_failed",
                instance_name=instance_name,
                error=str(e),
            )
            raise

    async def delete_instance(
        self,
        instance_name: str,
        zone: str,
    ) -> bool:
        """
        Delete VPN instance.

        Args:
            instance_name: Instance name
            zone: GCP zone

        Returns:
            True if deleted successfully
        """
        try:
            operation = self.instances_client.delete(
                project=settings.gcp_project_id,
                zone=zone,
                instance=instance_name,
            )

            # Wait for deletion to complete
            operation.result(timeout=300)

            logger.info("compute_instance_deleted", instance_name=instance_name)
            return True

        except NotFound:
            logger.warning("compute_instance_not_found_for_deletion", instance_name=instance_name)
            return False
        except GoogleAPIError as e:
            logger.error(
                "compute_instance_deletion_failed",
                instance_name=instance_name,
                error=str(e),
            )
            raise

    async def get_instance_external_ip(
        self,
        instance_name: str,
        zone: str,
    ) -> Optional[str]:
        """
        Get instance external IP address.

        Args:
            instance_name: Instance name
            zone: GCP zone

        Returns:
            External IP address or None
        """
        try:
            instance = await self.get_instance(instance_name, zone)

            if not instance:
                return None

            # Extract external IP from network interfaces
            for interface in instance.network_interfaces:
                if interface.access_configs:
                    for config in interface.access_configs:
                        if config.nat_i_p:
                            logger.info(
                                "compute_instance_external_ip_retrieved",
                                instance_name=instance_name,
                                ip=config.nat_i_p,
                            )
                            return config.nat_i_p

            logger.warning("compute_instance_no_external_ip", instance_name=instance_name)
            return None

        except GoogleAPIError as e:
            logger.error(
                "compute_instance_external_ip_retrieval_failed",
                instance_name=instance_name,
                error=str(e),
            )
            raise

    async def check_health(self) -> bool:
        """
        Check Compute Engine API health.

        Returns:
            True if healthy, False otherwise
        """
        try:
            # Try to list instances (light operation)
            self.instances_client.aggregated_list(
                request={"project": settings.gcp_project_id, "max_results": 1}
            )

            logger.info("compute_engine_health_check_passed")
            return True

        except Exception as e:
            logger.error("compute_engine_health_check_failed", error=str(e))
            return False


# Singleton instance
_compute_service: Optional[ComputeEngineService] = None


def get_compute_service() -> ComputeEngineService:
    """
    Get singleton Compute Engine service instance.

    Returns:
        ComputeEngineService instance
    """
    global _compute_service

    if _compute_service is None:
        _compute_service = ComputeEngineService()

    return _compute_service
