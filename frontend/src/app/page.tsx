'use client';

import { useState } from 'react';
import ChatInterface from '@/components/chat/ChatInterface';
import Sidebar from '@/components/ui/Sidebar';
import Header from '@/components/ui/Header';

export default function Home() {
  const [sessionId, setSessionId] = useState<string>('');
  const [selectedProvider, setSelectedProvider] = useState<string>('openai');
  const [enableDebug, setEnableDebug] = useState(false);
  const [useTools, setUseTools] = useState(true);
  const [useRAG, setUseRAG] = useState(false);

  return (
    <div className="flex h-screen bg-gray-50 dark:bg-gray-900">
      {/* Sidebar */}
      <Sidebar
        selectedProvider={selectedProvider}
        onProviderChange={setSelectedProvider}
        enableDebug={enableDebug}
        onDebugChange={setEnableDebug}
        useTools={useTools}
        onToolsChange={setUseTools}
        useRAG={useRAG}
        onRAGChange={setUseRAG}
      />

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        <Header />
        
        <main className="flex-1 overflow-hidden">
          <ChatInterface
            sessionId={sessionId}
            onSessionIdChange={setSessionId}
            provider={selectedProvider}
            enableDebug={enableDebug}
            useTools={useTools}
            useRAG={useRAG}
          />
        </main>
      </div>
    </div>
  );
}
