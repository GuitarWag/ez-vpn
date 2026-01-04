/**
 * Footer Component
 */

export default function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="bg-white border-t border-gray-200 mt-16">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
          <div className="text-center md:text-left">
            <p className="text-sm text-gray-600">
              © {currentYear} EZ-VPN. Built with WireGuard on Google Cloud Platform.
            </p>
            <p className="text-xs text-gray-500 mt-1">
              Free, temporary VPN access • No registration • No logs
            </p>
          </div>

          <div className="flex items-center space-x-6 text-sm">
            <a
              href="https://www.wireguard.com/"
              target="_blank"
              rel="noopener noreferrer"
              className="text-gray-600 hover:text-primary-600 transition-colors"
            >
              WireGuard®
            </a>
            <a
              href="https://github.com/GuitarWag/ez-vpn"
              target="_blank"
              rel="noopener noreferrer"
              className="text-gray-600 hover:text-primary-600 transition-colors"
            >
              GitHub
            </a>
          </div>
        </div>

        <div className="mt-6 pt-6 border-t border-gray-200">
          <p className="text-xs text-gray-500 text-center">
            <strong>Disclaimer:</strong> This is a proof-of-concept service. VPN connections expire after 24 hours.
            Do not use for production or sensitive activities. By using this service, you acknowledge that traffic may be logged
            for debugging purposes.
          </p>
        </div>
      </div>
    </footer>
  );
}
