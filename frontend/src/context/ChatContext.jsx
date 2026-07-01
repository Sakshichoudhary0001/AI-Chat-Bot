import { createContext, useContext, useMemo, useState } from 'react';
import api from '../api/client';

const ChatContext = createContext(null);

export const ChatProvider = ({ children }) => {
  const [conversations, setConversations] = useState([]);
  const [activeConversationId, setActiveConversationId] = useState(null);
  const [messages, setMessages] = useState([]);

  const loadConversations = async () => {
    const { data } = await api.get('/chat/conversations');
    setConversations(data);
  };

  const loadMessages = async (conversationId) => {
    const { data } = await api.get(`/chat/history?conversation_id=${conversationId}`);
    setMessages(data);
  };

  const sendMessage = async (message, systemPrompt = '') => {
    const { data } = await api.post('/chat/send', { conversation_id: activeConversationId, message, system_prompt: systemPrompt });
    await loadConversations();
    await loadMessages(data.conversation_id);
    return data;
  };

  const deleteConversation = async (conversationId) => {
    await api.delete(`/chat/conversation/${conversationId}`);
    await loadConversations();
    if (activeConversationId === conversationId) {
      setActiveConversationId(null);
      setMessages([]);
    }
  };

  const value = useMemo(() => ({ conversations, setConversations, activeConversationId, setActiveConversationId, messages, setMessages, loadConversations, loadMessages, sendMessage, deleteConversation }), [conversations, activeConversationId, messages]);
  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>;
};

export const useChat = () => useContext(ChatContext);
