import React, { useEffect, useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { apiService } from '@/services/api';
import { ChatBox } from '@/components/ChatBox';
import type { ChatMessage } from '@/types/api';

export const ChatPage: React.FC = () => {
  const [datasetId, setDatasetId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  useEffect(() => {
    const id = sessionStorage.getItem('currentDatasetId');
    if (id) setDatasetId(id);
  }, []);

  const mutation = useMutation({
    mutationFn: (question: string) => apiService.chat(datasetId!, question),
    onSuccess: (data) => {
      setMessages(prev => [
        ...prev,
        { role: 'assistant', content: data.answer }
      ]);
    },
  });

  const handleSendMessage = (message: string) => {
    setMessages(prev => [...prev, { role: 'user', content: message }]);
    mutation.mutate(message);
  };

  if (!datasetId) {
    return <div className="p-8 text-center">Please upload a dataset first</div>;
  }

  return (
    <div className="p-8 bg-gray-50 min-h-screen">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">Chat Interface</h1>
        <ChatBox
          onSendMessage={handleSendMessage}
          messages={messages}
          isLoading={mutation.isPending}
        />
      </div>
    </div>
  );
};
