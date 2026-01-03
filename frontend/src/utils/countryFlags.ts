/**
 * Country Flag Utilities
 * Convert country codes to emoji flags
 */

/**
 * Convert ISO country code to flag emoji
 * @param countryCode - Two-letter ISO country code (e.g., "US", "BR", "GB")
 * @returns Flag emoji for the country
 */
export function getCountryFlag(countryCode: string): string {
  // Convert country code to regional indicator symbols
  // Regional indicator symbols start at 0x1F1E6 (A) and go to 0x1F1FF (Z)
  const codePoints = countryCode
    .toUpperCase()
    .split('')
    .map((char) => 0x1f1e6 + char.charCodeAt(0) - 65);

  return String.fromCodePoint(...codePoints);
}

/**
 * Get flag emoji for a region
 * @param region - Region object with country_code
 * @returns Flag emoji
 */
export function getRegionFlag(region: { country_code: string }): string {
  return getCountryFlag(region.country_code);
}
