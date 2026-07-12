'use client';

import { Bot } from 'lucide-react';

export default function Header() {
  return (
    <header className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 px-6 py-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="bg-primary-500 p-2 rounded-lg">
            <Bot className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-gray-900 dark:text-white">
              MultiAgentAI
            </h1>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Multi-Agent System with RAG & Tool Calling
            </p>
          </div>
        </div>
        
        <div className="flex items-center space-x-2">
          <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200">
            <span className="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
            Online
          </span>
        </div>
      </div>
    </header>
  );
}
