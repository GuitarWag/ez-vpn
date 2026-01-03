#!/usr/bin/env python3
"""
WireGuard Configuration Validator
Tests WireGuard config files for validity and common issues
"""

import re
import sys
import base64
from typing import Optional, List, Dict


class WireGuardConfigValidator:
    """Validates WireGuard configuration files"""

    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.info: List[str] = []

    def validate_base64_key(self, key: str, key_name: str) -> bool:
        """Validate a WireGuard key (must be 44 chars base64)"""
        if not key:
            self.errors.append(f"{key_name}: Missing or empty")
            return False

        # WireGuard keys are 32 bytes = 44 chars in base64
        if len(key) != 44:
            self.errors.append(f"{key_name}: Invalid length {len(key)}, expected 44")
            return False

        # Must end with '='
        if not key.endswith('='):
            self.errors.append(f"{key_name}: Must end with '='")
            return False

        # Try to decode
        try:
            decoded = base64.b64decode(key)
            if len(decoded) != 32:
                self.errors.append(f"{key_name}: Decoded to {len(decoded)} bytes, expected 32")
                return False
        except Exception as e:
            self.errors.append(f"{key_name}: Invalid base64 encoding - {e}")
            return False

        self.info.append(f"{key_name}: ✓ Valid")
        return True

    def validate_ip_address(self, ip: str, field_name: str, require_cidr: bool = False) -> bool:
        """Validate IP address format"""
        if not ip:
            self.errors.append(f"{field_name}: Missing or empty")
            return False

        # Check for CIDR notation
        has_cidr = '/' in ip

        if require_cidr and not has_cidr:
            self.errors.append(f"{field_name}: Missing CIDR notation (e.g., /32 or /24)")
            return False

        # Extract IP and CIDR
        if has_cidr:
            ip_part, cidr = ip.rsplit('/', 1)
            try:
                cidr_num = int(cidr)
                if not (0 <= cidr_num <= 128):  # Support IPv6
                    self.errors.append(f"{field_name}: Invalid CIDR {cidr}, must be 0-128")
                    return False
            except ValueError:
                self.errors.append(f"{field_name}: Invalid CIDR format")
                return False
        else:
            ip_part = ip

        # Validate IP format (basic check)
        # IPv4: 0-255.0-255.0-255.0-255
        ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        # IPv6: simplified check
        ipv6_pattern = r'^[\da-fA-F:]+$'

        if re.match(ipv4_pattern, ip_part):
            octets = ip_part.split('.')
            for octet in octets:
                if int(octet) > 255:
                    self.errors.append(f"{field_name}: Invalid IPv4 octet {octet}")
                    return False
            self.info.append(f"{field_name}: ✓ Valid IPv4{' with CIDR' if has_cidr else ''}")
            return True
        elif re.match(ipv6_pattern, ip_part):
            self.info.append(f"{field_name}: ✓ Valid IPv6{' with CIDR' if has_cidr else ''}")
            return True
        else:
            self.errors.append(f"{field_name}: Invalid IP address format")
            return False

    def validate_port(self, port_str: str, field_name: str) -> bool:
        """Validate port number"""
        try:
            port = int(port_str)
            if not (1 <= port <= 65535):
                self.errors.append(f"{field_name}: Port {port} out of range (1-65535)")
                return False
            self.info.append(f"{field_name}: ✓ Valid port {port}")
            return True
        except ValueError:
            self.errors.append(f"{field_name}: Invalid port format")
            return False

    def validate_config(self, config: str) -> Dict[str, any]:
        """
        Validate a complete WireGuard configuration

        Returns:
            Dict with 'valid', 'errors', 'warnings', 'info'
        """
        self.errors = []
        self.warnings = []
        self.info = []

        lines = config.strip().split('\n')

        # Parse sections
        interface_section = {}
        peer_section = {}
        current_section = None

        for line in lines:
            line = line.strip()

            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue

            # Section headers
            if line == '[Interface]':
                current_section = 'interface'
                continue
            elif line == '[Peer]':
                current_section = 'peer'
                continue

            # Parse key = value
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()

                if current_section == 'interface':
                    interface_section[key] = value
                elif current_section == 'peer':
                    peer_section[key] = value

        # Validate [Interface] section
        if not interface_section:
            self.errors.append("[Interface] section missing")
        else:
            # Required fields
            if 'PrivateKey' in interface_section:
                self.validate_base64_key(interface_section['PrivateKey'], 'PrivateKey')
            else:
                self.errors.append("PrivateKey missing in [Interface]")

            if 'Address' in interface_section:
                self.validate_ip_address(interface_section['Address'], 'Address', require_cidr=True)
            else:
                self.errors.append("Address missing in [Interface]")

            # Optional but recommended
            if 'DNS' in interface_section:
                dns_servers = [ip.strip() for ip in interface_section['DNS'].split(',')]
                for dns in dns_servers:
                    self.validate_ip_address(dns, f'DNS ({dns})', require_cidr=False)
            else:
                self.warnings.append("DNS servers not configured")

        # Validate [Peer] section
        if not peer_section:
            self.errors.append("[Peer] section missing")
        else:
            # Required fields
            if 'PublicKey' in peer_section:
                self.validate_base64_key(peer_section['PublicKey'], 'Peer PublicKey')
            else:
                self.errors.append("PublicKey missing in [Peer]")

            if 'Endpoint' in peer_section:
                endpoint = peer_section['Endpoint']
                if ':' in endpoint:
                    host, port = endpoint.rsplit(':', 1)
                    # Host could be IP or domain
                    if not re.match(r'^[\da-fA-F.:]+$', host):
                        # Probably a domain name
                        self.info.append(f"Endpoint host: {host} (domain)")
                    else:
                        self.validate_ip_address(host, 'Endpoint IP', require_cidr=False)
                    self.validate_port(port, 'Endpoint Port')
                else:
                    self.errors.append("Endpoint missing port number")
            else:
                self.errors.append("Endpoint missing in [Peer]")

            if 'AllowedIPs' in peer_section:
                allowed_ips = [ip.strip() for ip in peer_section['AllowedIPs'].split(',')]
                for ip in allowed_ips:
                    self.validate_ip_address(ip, f'AllowedIPs ({ip})', require_cidr=True)
            else:
                self.warnings.append("AllowedIPs not specified (no traffic will be routed)")

            # Optional fields
            if 'PersistentKeepalive' in peer_section:
                try:
                    keepalive = int(peer_section['PersistentKeepalive'])
                    if keepalive < 0 or keepalive > 65535:
                        self.warnings.append(f"PersistentKeepalive {keepalive} seems unusual")
                    else:
                        self.info.append(f"PersistentKeepalive: {keepalive}s")
                except ValueError:
                    self.errors.append("PersistentKeepalive must be a number")

            if 'PresharedKey' in peer_section:
                self.validate_base64_key(peer_section['PresharedKey'], 'PresharedKey')

        return {
            'valid': len(self.errors) == 0,
            'errors': self.errors,
            'warnings': self.warnings,
            'info': self.info
        }


def validate_config_file(file_path: str) -> bool:
    """Validate a WireGuard config file"""
    try:
        with open(file_path, 'r') as f:
            config = f.read()
    except FileNotFoundError:
        print(f"❌ Error: File not found: {file_path}")
        return False
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return False

    return validate_config_string(config)


def validate_config_string(config: str) -> bool:
    """Validate a WireGuard config string"""
    validator = WireGuardConfigValidator()
    result = validator.validate_config(config)

    print("\n" + "="*60)
    print("WireGuard Configuration Validation")
    print("="*60 + "\n")

    if result['info']:
        print("ℹ️  Information:")
        for info in result['info']:
            print(f"   {info}")
        print()

    if result['warnings']:
        print("⚠️  Warnings:")
        for warning in result['warnings']:
            print(f"   {warning}")
        print()

    if result['errors']:
        print("❌ Errors:")
        for error in result['errors']:
            print(f"   {error}")
        print()

    if result['valid']:
        print("✅ Configuration is VALID")
    else:
        print("❌ Configuration is INVALID")

    print("="*60 + "\n")

    return result['valid']


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python validate_wireguard_config.py <config_file>")
        print("  python validate_wireguard_config.py -")
        print("\nExample:")
        print("  python validate_wireguard_config.py client.conf")
        print("  echo '<config>' | python validate_wireguard_config.py -")
        sys.exit(1)

    if sys.argv[1] == '-':
        # Read from stdin
        config = sys.stdin.read()
        valid = validate_config_string(config)
    else:
        # Read from file
        valid = validate_config_file(sys.argv[1])

    sys.exit(0 if valid else 1)
