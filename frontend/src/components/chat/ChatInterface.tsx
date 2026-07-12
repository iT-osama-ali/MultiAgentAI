'use client';

import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { chatAPI } from '@/lib/api';
import type { ChatMessage, ChatRequest } from '@/lib/types';
import MessageList from './MessageList';
import MessageInput from './MessageInput';
import AgentDebugPanel from '../agent/AgentDebugPanel';

interface ChatInterfaceProps {
  sessionId: string;
  onSessionIdChange: (id: string) => void;
  provider: string;
  enableDebug: boolean;
  useTools: boolean;
  useRAG: boolean;
}

export default function ChatInterface({
  sessionId,
  onSessionIdChange,
  provider,
  enableDebug,
  useTools,
  useRAG,
}: ChatInterfaceProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [reasoningSteps, setReasoningSteps] = useState<any[]>([]);

  const chatMutation = useMutation({
    mutationFn: chatAPI.sendMessage,
    onSuccess: (data) => {
      // Update session ID if new
      if (!sessionId) {
        onSessionIdChange(data.session_id);
      }

      // Add assistant message
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: data.message,
          timestamp: data.timestamp,
        },
      ]);

      // Update reasoning steps if debug enabled
      if (data.reasoning_steps) {
        setReasoningSteps(data.reasoning_steps);
      }
    },
    onError: (error: any) => {
      console.error('Chat error:', error);
      console.error('Error response:', error.response?.data);
      
      let errorMessage = 'An error occurred';
      if (error.response?.data?.detail) {
        if (Array.isArray(error.response.data.detail)) {
          errorMessage = error.response.data.detail.map((e: any) => 
            `${e.loc?.join('.')}: ${e.msg}`
          ).join(', ');
        } else {
          errorMessage = error.response.data.detail;
        }
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: `Error: ${errorMessage}`,
          timestamp: new Date().toISOString(),
        },
      ]);
    },
  });

  const handleSendMessage = (content: string) => {
    // Add user message
    const userMessage: ChatMessage = {
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMessage]);

    // Send to API
    const request: ChatRequest = {
      message: content,
      session_id: sessionId || undefined,
      llm_provider: provider as any,
      enable_debug: enableDebug,
      use_tools: useTools,
      use_rag: useRAG,
    };

    chatMutation.mutate(request);
  };

  return (
    <div className="h-full flex">
      {/* Chat Area */}
      <div className="flex-1 flex flex-col">
        <MessageList messages={messages} isLoading={chatMutation.isPending} />
        <MessageInput
          onSendMessage={handleSendMessage}
          disabled={chatMutation.isPending}
        />
      </div>

      {/* Debug Panel */}
      {enableDebug && reasoningSteps.length > 0 && (
        <AgentDebugPanel steps={reasoningSteps} />
      )}
    </div>
  );
}
