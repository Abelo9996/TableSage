import React, { useState } from 'react';
import { Send } from 'lucide-react';
import type { ChatMessage } from '@/types/api';

interface ChatBoxProps {
  onSendMessage: (message: string) => void;
  messages: ChatMessage[];
  isLoading: boolean;
}

export const ChatBox: React.FC<ChatBoxProps> = ({
  onSendMessage,
  messages,
  isLoading,
}) => {
  const [input, setInput] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (input.trim() && !isLoading) {
      onSendMessage(input.trim());
      setInput('');
    }
  };

  return (
    <div className="card h-[600px] flex flex-col">
      <h2 className="text-xl font-semibold mb-4 text-gray-900">
        Chat with Your Data
      </h2>

      <div className="flex-1 overflow-y-auto mb-4 space-y-4">
        {messages.length === 0 ? (
          <div className="text-center py-12 text-gray-500">
            <p className="mb-2">Ask questions about your dataset</p>
            <p className="text-sm">
              Example: "How many rows are missing values?" or "What's the
              average age?"
            </p>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <div
              key={idx}
              className={`p-3 rounded-lg ${
                msg.role === 'user'
                  ? 'bg-primary-100 ml-12'
                  : 'bg-gray-100 mr-12'
              }`}
            >
              <p className="text-sm font-medium text-gray-700 mb-1">
                {msg.role === 'user' ? 'You' : 'TableSage'}
              </p>
              <p className="text-gray-900 whitespace-pre-wrap">{msg.content}</p>
            </div>
          ))
        )}
        {isLoading && (
          <div className="bg-gray-100 p-3 rounded-lg mr-12">
            <p className="text-sm font-medium text-gray-700 mb-1">TableSage</p>
            <div className="flex items-center space-x-2">
              <div className="animate-bounce">●</div>
              <div className="animate-bounce delay-100">●</div>
              <div className="animate-bounce delay-200">●</div>
            </div>
          </div>
        )}
      </div>

      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question about your data..."
          className="input-field flex-1"
          disabled={isLoading}
        />
        <button
          type="submit"
          className="btn-primary"
          disabled={isLoading || !input.trim()}
        >
          <Send className="h-5 w-5" />
        </button>
      </form>
    </div>
  );
};
