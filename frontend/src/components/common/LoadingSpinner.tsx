/**
 * Loading Spinner Component
 */

interface LoadingSpinnerProps {
  message?: string;
}

export default function LoadingSpinner({ message = 'Loading...' }: LoadingSpinnerProps) {
  return (
    <div className="card">
      <div className="flex flex-col items-center justify-center py-12">
        <div className="relative">
          <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-primary-600"></div>
          <div className="absolute top-0 left-0 animate-ping rounded-full h-16 w-16 border-4 border-primary-400 opacity-20"></div>
        </div>
        <p className="mt-6 text-lg font-medium text-gray-700">{message}</p>
      </div>
    </div>
  );
}
