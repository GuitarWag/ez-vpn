"""
WireGuard Utilities
Key generation, config file creation, and QR code generation
"""

import base64
import secrets
import subprocess
from pathlib import Path
from typing import Optional
import structlog
import qrcode
from io import BytesIO

logger = structlog.get_logger()


class WireGuardKeyPair:
    """WireGuard public/private key pair"""

    def __init__(self, private_key: str, public_key: str):
        self.private_key = private_key
        self.public_key = public_key

    def __repr__(self) -> str:
        return f"WireGuardKeyPair(public_key={self.public_key[:16]}...)"


def generate_private_key() -> str:
    """
    Generate a WireGuard private key.

    Uses Curve25519 key generation (32 random bytes).
    WireGuard private keys are clamped according to Curve25519 spec.

    Returns:
        Base64-encoded private key string
    """
    try:
        # Generate 32 random bytes
        key_bytes = secrets.token_bytes(32)

        # Clamp the key according to Curve25519 spec
        # Clear the lowest 3 bits
        key_bytes = bytes([key_bytes[0] & 248] + list(key_bytes[1:31]) + [0])
        # Set bit 254
        key_bytes = bytes(list(key_bytes[:31]) + [(key_bytes[31] & 127) | 64])

        # Encode to base64
        private_key = base64.b64encode(key_bytes).decode("utf-8")

        logger.info("wireguard_private_key_generated")
        return private_key

    except Exception as e:
        logger.error("wireguard_private_key_generation_failed", error=str(e))
        raise ValueError(f"Failed to generate private key: {e}")


def derive_public_key(private_key: str) -> str:
    """
    Derive WireGuard public key from private key.

    Falls back to subprocess call to 'wg' command if available.

    Args:
        private_key: Base64-encoded private key

    Returns:
        Base64-encoded public key
    """
    try:
        # Try using wg command if available
        result = subprocess.run(
            ["wg", "pubkey"],
            input=private_key.encode(),
            capture_output=True,
            text=True,
            timeout=5,
        )

        if result.returncode == 0:
            public_key = result.stdout.strip()
            logger.info("wireguard_public_key_derived_via_wg")
            return public_key
        else:
            raise subprocess.CalledProcessError(result.returncode, "wg pubkey")

    except (FileNotFoundError, subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
        logger.warning(
            "wireguard_wg_command_unavailable",
            error=str(e),
            fallback="using_x25519_library",
        )

        # Fallback: Use cryptography library for X25519
        try:
            from cryptography.hazmat.primitives.asymmetric import x25519
            from cryptography.hazmat.primitives import serialization

            # Decode private key
            private_key_bytes = base64.b64decode(private_key)

            # Create X25519 private key object
            x25519_private = x25519.X25519PrivateKey.from_private_bytes(private_key_bytes)

            # Derive public key
            x25519_public = x25519_private.public_key()

            # Get public key bytes
            public_key_bytes = x25519_public.public_bytes(
                encoding=serialization.Encoding.Raw,
                format=serialization.PublicFormat.Raw,
            )

            # Encode to base64
            public_key = base64.b64encode(public_key_bytes).decode("utf-8")

            logger.info("wireguard_public_key_derived_via_x25519")
            return public_key

        except ImportError:
            logger.error("wireguard_cryptography_library_not_available")
            raise ValueError(
                "WireGuard 'wg' command not found and cryptography library not available. "
                "Install with: pip install cryptography"
            )
        except Exception as e:
            logger.error("wireguard_public_key_derivation_failed", error=str(e))
            raise ValueError(f"Failed to derive public key: {e}")


def generate_keypair() -> WireGuardKeyPair:
    """
    Generate a complete WireGuard keypair.

    Returns:
        WireGuardKeyPair object with private and public keys
    """
    private_key = generate_private_key()
    public_key = derive_public_key(private_key)

    logger.info("wireguard_keypair_generated")
    return WireGuardKeyPair(private_key=private_key, public_key=public_key)


def generate_preshared_key() -> str:
    """
    Generate a WireGuard preshared key for additional security.

    Returns:
        Base64-encoded preshared key (32 random bytes)
    """
    key_bytes = secrets.token_bytes(32)
    preshared_key = base64.b64encode(key_bytes).decode("utf-8")

    logger.info("wireguard_preshared_key_generated")
    return preshared_key


def validate_public_key(public_key: str) -> bool:
    """
    Validate a WireGuard public key format.

    Args:
        public_key: Base64-encoded public key string

    Returns:
        True if valid, False otherwise
    """
    try:
        # Must be base64 encoded
        decoded = base64.b64decode(public_key)

        # Must be exactly 32 bytes
        if len(decoded) != 32:
            return False

        # Must be valid base64 (no padding issues)
        if base64.b64encode(decoded).decode("utf-8") != public_key:
            return False

        return True

    except Exception:
        return False


def validate_private_key(private_key: str) -> bool:
    """
    Validate a WireGuard private key format.

    Args:
        private_key: Base64-encoded private key string

    Returns:
        True if valid, False otherwise
    """
    try:
        # Must be base64 encoded
        decoded = base64.b64decode(private_key)

        # Must be exactly 32 bytes
        if len(decoded) != 32:
            return False

        # Must be valid base64
        if base64.b64encode(decoded).decode("utf-8") != private_key:
            return False

        return True

    except Exception:
        return False


def generate_client_config(
    server_public_key: str,
    client_private_key: str,
    client_address: str,
    server_endpoint: str,
    server_port: int = 51820,
    dns_servers: Optional[list[str]] = None,
    allowed_ips: str = "0.0.0.0/0, ::/0",
    persistent_keepalive: int = 25,
    preshared_key: Optional[str] = None,
) -> str:
    """
    Generate WireGuard client configuration file content.

    Args:
        server_public_key: Server's public key
        client_private_key: Client's private key
        client_address: Client's VPN IP address (e.g., "10.0.0.2/24")
        server_endpoint: Server's public IP or domain
        server_port: WireGuard port (default: 51820)
        dns_servers: List of DNS servers (default: Cloudflare 1.1.1.1, 1.0.0.1)
        allowed_ips: Routes to send through VPN (default: all traffic)
        persistent_keepalive: Keepalive interval in seconds
        preshared_key: Optional preshared key for additional security

    Returns:
        WireGuard configuration file content as string
    """
    if dns_servers is None:
        dns_servers = ["1.1.1.1", "1.0.0.1"]

    config = f"""[Interface]
PrivateKey = {client_private_key}
Address = {client_address}
DNS = {", ".join(dns_servers)}

[Peer]
PublicKey = {server_public_key}
Endpoint = {server_endpoint}:{server_port}
AllowedIPs = {allowed_ips}
PersistentKeepalive = {persistent_keepalive}
"""

    if preshared_key:
        config += f"PresharedKey = {preshared_key}\n"

    logger.info(
        "wireguard_client_config_generated",
        server_endpoint=server_endpoint,
        client_address=client_address,
    )

    return config.strip()


def generate_server_config(
    server_private_key: str,
    server_address: str,
    server_port: int,
    client_public_key: str,
    client_address: str,
    preshared_key: Optional[str] = None,
    network_interface: str = "eth0",
    post_up_commands: Optional[list[str]] = None,
    post_down_commands: Optional[list[str]] = None,
) -> str:
    """
    Generate WireGuard server configuration file content.

    Args:
        server_private_key: Server's private key
        server_address: Server's VPN IP (e.g., "10.0.0.1/24")
        server_port: WireGuard listen port
        client_public_key: Client's public key
        client_address: Client's allowed IP (e.g., "10.0.0.2/32")
        preshared_key: Optional preshared key
        network_interface: Network interface for NAT (default: eth0)
        post_up_commands: Custom PostUp commands
        post_down_commands: Custom PostDown commands

    Returns:
        WireGuard configuration file content as string
    """
    if post_up_commands is None:
        post_up_commands = [
            f"iptables -A FORWARD -i wg0 -j ACCEPT",
            f"iptables -t nat -A POSTROUTING -o {network_interface} -j MASQUERADE",
        ]

    if post_down_commands is None:
        post_down_commands = [
            f"iptables -D FORWARD -i wg0 -j ACCEPT",
            f"iptables -t nat -D POSTROUTING -o {network_interface} -j MASQUERADE",
        ]

    config = f"""[Interface]
PrivateKey = {server_private_key}
Address = {server_address}
ListenPort = {server_port}
"""

    for cmd in post_up_commands:
        config += f"PostUp = {cmd}\n"

    for cmd in post_down_commands:
        config += f"PostDown = {cmd}\n"

    config += f"""
[Peer]
PublicKey = {client_public_key}
AllowedIPs = {client_address}
"""

    if preshared_key:
        config += f"PresharedKey = {preshared_key}\n"

    logger.info(
        "wireguard_server_config_generated",
        server_address=server_address,
        client_count=1,
    )

    return config.strip()


def generate_qr_code(config_content: str) -> bytes:
    """
    Generate QR code image from WireGuard config.

    Args:
        config_content: WireGuard configuration file content

    Returns:
        PNG image as bytes
    """
    try:
        # Create QR code with high error correction
        qr = qrcode.QRCode(
            version=None,  # Auto-size
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4,
        )

        qr.add_data(config_content)
        qr.make(fit=True)

        # Generate image
        img = qr.make_image(fill_color="black", back_color="white")

        # Convert to bytes
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        image_bytes = buffer.getvalue()

        logger.info("wireguard_qr_code_generated", size_bytes=len(image_bytes))
        return image_bytes

    except Exception as e:
        logger.error("wireguard_qr_code_generation_failed", error=str(e))
        raise ValueError(f"Failed to generate QR code: {e}")


def generate_qr_code_base64(config_content: str) -> str:
    """
    Generate base64-encoded QR code for API responses.

    Args:
        config_content: WireGuard configuration file content

    Returns:
        Base64-encoded PNG image string
    """
    image_bytes = generate_qr_code(config_content)
    base64_image = base64.b64encode(image_bytes).decode("utf-8")

    logger.info("wireguard_qr_code_base64_generated")
    return base64_image
