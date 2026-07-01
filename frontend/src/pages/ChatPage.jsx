import { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useChat } from '../context/ChatContext';

const ChatPage = () => {
  const { user } = useAuth();
  const { conversations, activeConversationId, setActiveConversationId, messages, setMessages, loadConversations, loadMessages, sendMessage, deleteConversation } = useChat();
  const [draft, setDraft] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadConversations();
  }, []);

  const openConversation = async (conversationId) => {
    setActiveConversationId(conversationId);
    await loadMessages(conversationId);
  };

  const handleSend = async () => {
    if (!draft.trim()) return;
    setLoading(true);
    try {
      const payload = await sendMessage(draft);
      if (payload.conversation_id) {
        setActiveConversationId(payload.conversation_id);
      }
      await loadMessages(payload.conversation_id);
    } finally {
      setDraft('');
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <div className="layout">
        <aside className="sidebar card">
          <h3>Conversations</h3>
          <button className="button" onClick={() => setActiveConversationId(null)}>New Chat</button>
          {conversations.map((conversation) => (
            <div key={conversation.id} className="list-item">
              <button style={{ background: 'transparent', color: 'white', border: 'none', textAlign: 'left' }} onClick={() => openConversation(conversation.id)}>
                {conversation.title}
              </button>
              <button className="button secondary" onClick={() => deleteConversation(conversation.id)}>Delete</button>
            </div>
          ))}
        </aside>
        <section className="chat-area card">
          <h2>Chat with your AI assistant</h2>
          <p className="small-muted">Hello {user?.name || 'there'}, ask about AI, coding, documents, products, or any topic.</p>
          <div className="message-list">
            {(messages.length > 0 ? messages : [{ role: 'assistant', content: 'Start a conversation by asking a question, or use your uploaded documents for grounded answers.' }]).map((message, index) => (
              <div key={`${message.role}-${index}`} className={`message ${message.role === 'user' ? 'user' : 'assistant'}`}>
                {message.content}
              </div>
            ))}
            {loading && <div className="message assistant">Thinking...</div>}
          </div>
          <textarea className="textarea" rows="4" value={draft} onChange={(e) => setDraft(e.target.value)} placeholder="Ask about AI, coding, documents, products, or any topic." />
          <button className="button" onClick={handleSend}>Send message</button>
        </section>
      </div>
    </div>
  );
};

export default ChatPage;
