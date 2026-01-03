/**
 * Main App Component
 * Orchestrates the VPN provisioning flow
 */

import { useState } from 'react';
import Header from './components/layout/Header';
import Footer from './components/layout/Footer';
import CountrySelector from './components/vpn/CountrySelector';
import VpnConfiguration from './components/vpn/VpnConfiguration';
import LoadingSpinner from './components/common/LoadingSpinner';
import { provisionVpn } from './services/api';
import type { ProvisionResponse } from './types/api';
import { generateWireGuardKeypair } from './utils/wireguard';

type AppState = 'selecting' | 'provisioning' | 'configured' | 'error';

function App() {
  const [state, setState] = useState<AppState>('selecting');
  const [selectedCountry, setSelectedCountry] = useState<string | null>(null);
  const [vpnData, setVpnData] = useState<ProvisionResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [clientPrivateKey, setClientPrivateKey] = useState<string | null>(null);

  const handleCountrySelect = (country: string) => {
    setSelectedCountry(country);
  };

  const handleProvision = async () => {
    if (!selectedCountry) return;

    setState('provisioning');
    setError(null);

    try {
      // Generate WireGuard keypair on client side
      const { privateKey, publicKey } = await generateWireGuardKeypair();

      // Store private key for configuration
      setClientPrivateKey(privateKey);

      // Provision VPN with client public key
      const response = await provisionVpn({
        country: selectedCountry,
        client_public_key: publicKey
      });

      setVpnData(response);
      setState('configured');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to provision VPN');
      setState('error');
    }
  };

  const handleNewConnection = () => {
    setState('selecting');
    setSelectedCountry(null);
    setVpnData(null);
    setError(null);
    setClientPrivateKey(null);
  };

  const handleRetry = () => {
    setState('selecting');
    setError(null);
    setClientPrivateKey(null);
  };

  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <Header />

      <main className="flex-1 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 w-full">
        {state === 'selecting' && (
          <>
            <div className="text-center mb-12">
              <h2 className="text-4xl font-bold text-gray-900 mb-4">
                Get Your Free VPN in Seconds
              </h2>
              <p className="text-lg text-gray-600 max-w-2xl mx-auto">
                Choose a location, get instant WireGuard VPN access. No registration, no email required.
                Connection expires automatically after 24 hours.
              </p>
            </div>

            <CountrySelector
              onSelect={handleCountrySelect}
              selectedCountry={selectedCountry}
              disabled={false}
            />

            {selectedCountry && (
              <div className="mt-8 text-center">
                <button onClick={handleProvision} className="btn-primary text-lg px-8 py-4">
                  <svg
                    className="inline-block h-6 w-6 mr-2"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M13 10V3L4 14h7v7l9-11h-7z"
                    />
                  </svg>
                  Provision VPN Server
                </button>
                <p className="mt-4 text-sm text-gray-500">
                  This will create a dedicated VPN server in {selectedCountry}
                </p>
              </div>
            )}
          </>
        )}

        {state === 'provisioning' && (
          <>
            <LoadingSpinner message="Provisioning your VPN server..." />
            <div className="mt-8 text-center">
              <div className="inline-block bg-blue-50 rounded-lg px-6 py-4 border border-blue-200">
                <p className="text-sm text-blue-900">
                  <strong>Please wait...</strong> This typically takes 30-60 seconds
                </p>
                <ul className="mt-3 text-xs text-blue-800 text-left space-y-1">
                  <li>✓ Creating VM instance in {selectedCountry}</li>
                  <li>✓ Installing WireGuard</li>
                  <li>✓ Generating encryption keys</li>
                  <li>✓ Configuring firewall rules</li>
                </ul>
              </div>
            </div>
          </>
        )}

        {state === 'configured' && vpnData && clientPrivateKey && (
          <>
            <div className="text-center mb-8">
              <h2 className="text-3xl font-bold text-gray-900">Your VPN is Ready!</h2>
              <p className="text-gray-600 mt-2">
                Follow the instructions below to connect
              </p>
            </div>
            <VpnConfiguration
              vpnData={vpnData}
              onNewConnection={handleNewConnection}
              clientPrivateKey={clientPrivateKey}
            />
          </>
        )}

        {state === 'error' && (
          <div className="card border-2 border-red-200 max-w-2xl mx-auto">
            <div className="text-center">
              <svg
                className="mx-auto h-16 w-16 text-red-500 mb-4"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                />
              </svg>
              <h3 className="text-2xl font-bold text-gray-900 mb-2">Provisioning Failed</h3>
              <p className="text-red-600 mb-6">{error}</p>
              <div className="flex justify-center space-x-4">
                <button onClick={handleRetry} className="btn-primary">
                  Try Again
                </button>
                <button onClick={handleNewConnection} className="btn-secondary">
                  Select Different Location
                </button>
              </div>
            </div>
          </div>
        )}
      </main>

      <Footer />
    </div>
  );
}

export default App;
