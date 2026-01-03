/**
 * VPN Configuration Component
 * Displays QR code and configuration details for provisioned VPN
 */

import { useState } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import type { ProvisionResponse } from '../../types/api';
import { downloadTextFile, copyToClipboard, formatTimeRemaining } from '../../utils/helpers';

interface VpnConfigurationProps {
  vpnData: ProvisionResponse;
  onNewConnection: () => void;
  clientPrivateKey: string;
}

export default function VpnConfiguration({ vpnData, onNewConnection, clientPrivateKey }: VpnConfigurationProps) {
  const [copied, setCopied] = useState(false);

  // Replace placeholder with actual private key
  const finalConfig = vpnData.config_file.replace('<CLIENT_PRIVATE_KEY>', clientPrivateKey);

  const handleCopyConfig = async () => {
    await copyToClipboard(finalConfig);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadConfig = () => {
    downloadTextFile(finalConfig, `ez-vpn-${vpnData.region_info.country}.conf`);
  };

  return (
    <div className="space-y-6">
      {/* Success Header */}
      <div className="card bg-gradient-to-r from-green-50 to-primary-50 border-2 border-green-200">
        <div className="flex items-center space-x-3 mb-4">
          <svg
            className="h-8 w-8 text-green-600"
            fill="currentColor"
            viewBox="0 0 20 20"
          >
            <path
              fillRule="evenodd"
              d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
              clipRule="evenodd"
            />
          </svg>
          <div>
            <h2 className="text-2xl font-bold text-gray-900">VPN Ready!</h2>
            <p className="text-gray-600">Your VPN server is provisioned and ready to use</p>
          </div>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6">
          <div className="bg-white rounded-lg p-3">
            <p className="text-xs text-gray-500 uppercase font-medium">Location</p>
            <p className="text-lg font-bold text-gray-900">{vpnData.region_info.country}</p>
          </div>
          <div className="bg-white rounded-lg p-3">
            <p className="text-xs text-gray-500 uppercase font-medium">Server IP</p>
            <p className="text-lg font-bold text-gray-900 font-mono">{vpnData.config.server_endpoint}</p>
          </div>
          <div className="bg-white rounded-lg p-3">
            <p className="text-xs text-gray-500 uppercase font-medium">Port</p>
            <p className="text-lg font-bold text-gray-900">{vpnData.config.server_port}</p>
          </div>
          <div className="bg-white rounded-lg p-3">
            <p className="text-xs text-gray-500 uppercase font-medium">Expires In</p>
            <p className="text-lg font-bold text-gray-900">
              24 hours
            </p>
          </div>
        </div>
      </div>

      {/* QR Code Section */}
      <div className="card">
        <h3 className="text-xl font-bold mb-4">Scan QR Code (Mobile)</h3>
        <div className="flex flex-col items-center">
          <div className="bg-white p-6 rounded-lg border-2 border-gray-200">
            {/* Always use frontend-generated QR code with real private key */}
            <QRCodeSVG value={finalConfig} size={256} level="M" />
          </div>
          <p className="mt-4 text-sm text-gray-600 text-center max-w-md">
            Open the WireGuard app on your phone, tap "Add Tunnel" → "Create from QR code", and scan this code.
          </p>
        </div>
      </div>

      {/* Configuration File Section */}
      <div className="card">
        <h3 className="text-xl font-bold mb-4">Configuration File (Desktop)</h3>
        <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
          <pre className="text-xs font-mono text-gray-700 overflow-x-auto whitespace-pre-wrap break-all">
            {finalConfig}
          </pre>
        </div>

        <div className="flex flex-col sm:flex-row gap-3 mt-4">
          <button onClick={handleDownloadConfig} className="btn-primary flex-1">
            <svg className="inline-block h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
            </svg>
            Download Config
          </button>

          <button onClick={handleCopyConfig} className="btn-secondary flex-1">
            {copied ? (
              <>
                <svg className="inline-block h-5 w-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                </svg>
                Copied!
              </>
            ) : (
              <>
                <svg className="inline-block h-5 w-5 mr-2" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
                Copy to Clipboard
              </>
            )}
          </button>
        </div>
      </div>

      {/* Instructions Section */}
      <div className="card bg-blue-50 border-2 border-blue-200">
        <h3 className="text-lg font-bold mb-3 text-blue-900">Setup Instructions</h3>
        <ol className="list-decimal list-inside space-y-2 text-sm text-blue-900">
          <li>Download and install WireGuard from <a href="https://www.wireguard.com/install/" target="_blank" rel="noopener noreferrer" className="underline font-medium">wireguard.com</a></li>
          <li><strong>Mobile:</strong> Scan the QR code above with the WireGuard app</li>
          <li><strong>Desktop:</strong> Download the config file and import it into WireGuard</li>
          <li>Activate the tunnel to connect to your VPN</li>
          <li>Your VPN will automatically expire in {vpnData.time_remaining_hours} hours</li>
        </ol>
      </div>

      {/* New Connection Button */}
      <div className="text-center">
        <button onClick={onNewConnection} className="btn-secondary">
          Create Another VPN Connection
        </button>
      </div>
    </div>
  );
}
