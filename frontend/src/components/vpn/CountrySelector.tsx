/**
 * Country Selector Component
 * Displays available VPN regions and allows user to select one
 */

import { useState, useEffect } from 'react';
import { getRegions } from '../../services/api';
import type { Region } from '../../types/api';
import { getCountryFlag } from '../../utils/countryFlags';

interface CountrySelectorProps {
  onSelect: (country: string) => void;
  selectedCountry: string | null;
  disabled?: boolean;
}

export default function CountrySelector({
  onSelect,
  selectedCountry,
  disabled = false,
}: CountrySelectorProps) {
  const [regions, setRegions] = useState<Region[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchRegions = async () => {
      try {
        setLoading(true);
        const data = await getRegions();
        setRegions(data);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load regions');
      } finally {
        setLoading(false);
      }
    };

    fetchRegions();
  }, []);

  if (loading) {
    return (
      <div className="card">
        <div className="flex items-center justify-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card border-2 border-red-200">
        <div className="text-center py-8">
          <svg
            className="mx-auto h-12 w-12 text-red-500 mb-4"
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
          <p className="text-red-600 font-medium">{error}</p>
          <button
            onClick={() => window.location.reload()}
            className="mt-4 text-primary-600 hover:text-primary-700 font-medium"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      <h2 className="text-2xl font-bold mb-6 text-center">Select Your VPN Location</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {regions.map((region) => (
          <button
            key={region.country}
            onClick={() => onSelect(region.country)}
            disabled={disabled}
            className={`
              p-4 rounded-lg border-2 transition-all duration-200
              ${
                selectedCountry === region.country
                  ? 'border-primary-600 bg-primary-50 ring-2 ring-primary-600'
                  : 'border-gray-200 hover:border-primary-300 hover:bg-gray-50'
              }
              ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
            `}
          >
            <div className="flex items-center space-x-3">
              <span className="text-3xl">{getCountryFlag(region.country_code)}</span>
              <div className="text-left flex-1">
                <p className="font-semibold text-gray-900">{region.country}</p>
                <p className="text-sm text-gray-600">{region.city}</p>
              </div>
              {selectedCountry === region.country && (
                <svg
                  className="h-6 w-6 text-primary-600"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path
                    fillRule="evenodd"
                    d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                    clipRule="evenodd"
                  />
                </svg>
              )}
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}
