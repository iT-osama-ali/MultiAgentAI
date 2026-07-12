'use client';

import { useState } from 'react';
import { Settings, Upload, FileText, Wrench } from 'lucide-react';
import ModelSwitcher from './ModelSwitcher';
import FileUpload from '../upload/FileUpload';

interface SidebarProps {
  selectedProvider: string;
  onProviderChange: (provider: string) => void;
  enableDebug: boolean;
  onDebugChange: (enabled: boolean) => void;
  useTools: boolean;
  onToolsChange: (enabled: boolean) => void;
  useRAG: boolean;
  onRAGChange: (enabled: boolean) => void;
}

export default function Sidebar({
  selectedProvider,
  onProviderChange,
  enableDebug,
  onDebugChange,
  useTools,
  onToolsChange,
  useRAG,
  onRAGChange,
}: SidebarProps) {
  const [activeTab, setActiveTab] = useState<'settings' | 'upload'>('settings');

  return (
    <aside className="w-80 bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700 flex flex-col">
      {/* Tabs */}
      <div className="flex border-b border-gray-200 dark:border-gray-700">
        <button
          onClick={() => setActiveTab('settings')}
          className={`flex-1 px-4 py-3 text-sm font-medium ${
            activeTab === 'settings'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700 dark:text-gray-400'
          }`}
        >
          <Settings className="w-4 h-4 inline mr-2" />
          Settings
        </button>
        <button
          onClick={() => setActiveTab('upload')}
          className={`flex-1 px-4 py-3 text-sm font-medium ${
            activeTab === 'upload'
              ? 'text-primary-600 border-b-2 border-primary-600'
              : 'text-gray-500 hover:text-gray-700 dark:text-gray-400'
          }`}
        >
          <Upload className="w-4 h-4 inline mr-2" />
          Upload
        </button>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-4">
        {activeTab === 'settings' ? (
          <div className="space-y-6">
            {/* Model Selection */}
            <div>
              <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-3">
                LLM Provider
              </h3>
              <ModelSwitcher
                selectedProvider={selectedProvider}
                onProviderChange={onProviderChange}
              />
            </div>

            {/* Features */}
            <div>
              <h3 className="text-sm font-semibold text-gray-900 dark:text-white mb-3">
                Features
              </h3>
              <div className="space-y-3">
                <label className="flex items-center">
                  <input
                    type="checkbox"
                    checked={useTools}
                    onChange={(e) => onToolsChange(e.target.checked)}
                    className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                  />
                  <span className="ml-2 text-sm text-gray-700 dark:text-gray-300">
                    <Wrench className="w-4 h-4 inline mr-1" />
                    Enable Tools
                  </span>
                </label>

                <label className="flex items-center">
                  <input
                    type="checkbox"
                    checked={useRAG}
                    onChange={(e) => onRAGChange(e.target.checked)}
                    className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                  />
                  <span className="ml-2 text-sm text-gray-700 dark:text-gray-300">
                    <FileText className="w-4 h-4 inline mr-1" />
                    Enable RAG
                  </span>
                </label>

                <label className="flex items-center">
                  <input
                    type="checkbox"
                    checked={enableDebug}
                    onChange={(e) => onDebugChange(e.target.checked)}
                    className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                  />
                  <span className="ml-2 text-sm text-gray-700 dark:text-gray-300">
                    Debug Mode
                  </span>
                </label>
              </div>
            </div>

            {/* Info */}
            <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-3">
              <p className="text-xs text-blue-800 dark:text-blue-200">
                <strong>Tools:</strong> Calculator, Web Search, Document Retrieval
                <br />
                <strong>Agents:</strong> Research, Tool, Summarizer, Orchestrator
              </p>
            </div>
          </div>
        ) : (
          <FileUpload onUploadSuccess={() => onRAGChange(true)} />
        )}
      </div>
    </aside>
  );
}
