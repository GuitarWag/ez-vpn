/**
 * WireGuard Key Generation Utilities
 * Generate Curve25519 keypairs for WireGuard VPN using TweetNaCl
 */

import nacl from 'tweetnacl';
import { encodeBase64 } from 'tweetnacl-util';

/**
 * Generate a WireGuard keypair using Curve25519
 * @returns Object with privateKey and publicKey (both base64 encoded)
 */
export async function generateWireGuardKeypair(): Promise<{
  privateKey: string;
  publicKey: string;
}> {
  // Generate 32 random bytes for private key
  const privateKeyBytes = new Uint8Array(32);
  window.crypto.getRandomValues(privateKeyBytes);

  // Clamp the private key (WireGuard requirement)
  // This ensures the key is in the correct format for X25519
  privateKeyBytes[0] &= 248;
  privateKeyBytes[31] &= 127;
  privateKeyBytes[31] |= 64;

  // Derive public key from private key using X25519 scalar multiplication
  // In X25519, the public key is derived by multiplying the private key by the base point
  const publicKeyBytes = nacl.scalarMult.base(privateKeyBytes);

  // Convert to base64
  const privateKey = encodeBase64(privateKeyBytes);
  const publicKey = encodeBase64(publicKeyBytes);

  return { privateKey, publicKey };
}

/**
 * Validate WireGuard public key format
 * Should be 44 characters base64
 */
export function isValidPublicKey(key: string): boolean {
  return /^[A-Za-z0-9+/]{43}=$/.test(key);
}
