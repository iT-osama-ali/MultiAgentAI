'use client';

import { Bug, ChevronDown, ChevronUp } from 'lucide-react';
import { useState } from 'react';
import type { AgentStep } from '@/lib/types';

interface AgentDebugPanelProps {
  steps: AgentStep[];
}

export default function AgentDebugPanel({ steps }: AgentDebugPanelProps) {
  const [isExpanded, setIsExpanded] = useState(true);

  return (
    <div className="w-96 border-l border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 dark:border-gray-700">
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="w-full flex items-center justify-between text-left"
        >
          <div className="flex items-center space-x-2">
            <Bug className="w-5 h-5 text-primary-500" />
            <h3 className="font-semibold text-gray-900 dark:text-white">
              Agent Debug Panel
            </h3>
          </div>
          {isExpanded ? (
            <ChevronUp className="w-5 h-5 text-gray-500" />
          ) : (
            <ChevronDown className="w-5 h-5 text-gray-500" />
          )}
        </button>
      </div>

      {/* Steps */}
      {isExpanded && (
        <div className="flex-1 overflow-y-auto p-4 space-y-3">
          {steps.map((step, index) => (
            <div
              key={index}
              className="bg-white dark:bg-gray-800 rounded-lg p-3 border border-gray-200 dark:border-gray-700"
            >
              <div className="flex items-start justify-between mb-2">
                <div className="flex items-center space-x-2">
                  <span className="flex items-center justify-center w-6 h-6 rounded-full bg-primary-100 dark:bg-primary-900 text-primary-600 dark:text-primary-400 text-xs font-semibold">
                    {step.step_number}
                  </span>
                  <span className="text-sm font-medium text-gray-900 dark:text-white">
                    {step.agent_name}
                  </span>
                </div>
              </div>

              <div className="space-y-2 text-xs">
                <div>
                  <span className="font-semibold text-gray-700 dark:text-gray-300">
                    Action:
                  </span>
                  <span className="ml-2 text-gray-600 dark:text-gray-400">
                    {step.action}
                  </span>
                </div>

                {step.tool_used && (
                  <div>
                    <span className="font-semibold text-gray-700 dark:text-gray-300">
                      Tool:
                    </span>
                    <span className="ml-2 text-primary-600 dark:text-primary-400">
                      {step.tool_used}
                    </span>
                  </div>
                )}

                {step.observation && (
                  <div>
                    <span className="font-semibold text-gray-700 dark:text-gray-300">
                      Result:
                    </span>
                    <p className="mt-1 text-gray-600 dark:text-gray-400 whitespace-pre-wrap">
                      {step.observation}
                    </p>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
