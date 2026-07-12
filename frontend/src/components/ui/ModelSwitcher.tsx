'use client';

import { useQuery } from '@tanstack/react-query';
import { modelsAPI } from '@/lib/api';

interface ModelSwitcherProps {
  selectedProvider: string;
  onProviderChange: (provider: string) => void;
}

export default function ModelSwitcher({
  selectedProvider,
  onProviderChange,
}: ModelSwitcherProps) {
  const { data: providers } = useQuery({
    queryKey: ['providers'],
    queryFn: modelsAPI.listProviders,
  });

  return (
    <div className="space-y-2">
      {providers &&
        Object.entries(providers).map(([key, provider]: [string, any]) => (
          <button
            key={key}
            onClick={() => onProviderChange(key)}
            disabled={!provider.configured}
            className={`w-full text-left px-4 py-3 rounded-lg border transition-colors ${
              selectedProvider === key
                ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20'
                : 'border-gray-200 dark:border-gray-700 hover:border-gray-300'
            } ${
              !provider.configured
                ? 'opacity-50 cursor-not-allowed'
                : 'cursor-pointer'
            }`}
          >
            <div className="flex items-center justify-between">
              <div>
                <div className="font-medium text-gray-900 dark:text-white">
                  {provider.name}
                </div>
                <div className="text-xs text-gray-500 dark:text-gray-400">
                  {provider.default_model}
                </div>
              </div>
              {provider.configured ? (
                <span className="text-xs text-green-600 dark:text-green-400">
                  ✓ Ready
                </span>
              ) : (
                <span className="text-xs text-red-600 dark:text-red-400">
                  Not configured
                </span>
              )}
            </div>
          </button>
        ))}
    </div>
  );
}
