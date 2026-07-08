import React, { useState, useEffect, useRef } from 'react';
import ChatBubble from '../components/ChatBubble';
import { Send, Loader2 } from 'lucide-react';
import api from '../services/api';
import { askAIChat } from '../services/chatStream';

const AIChat: React.FC = () => {
  const [messages, setMessages] = useState<any[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  useEffect(() => {
    // Load history
    api.get('/chat/history').then(res => {
      setMessages(res.data);
    });
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMsg = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    
    // Add temporary assistant message
    setMessages(prev => [...prev, { role: 'assistant', content: '', isStreaming: true }]);
    setIsLoading(true);

    let streamedContent = '';

    abortControllerRef.current = askAIChat(
      userMsg,
      (chunk) => {
        streamedContent += chunk;
        setMessages(prev => {
          const next = [...prev];
          next[next.length - 1] = { ...next[next.length - 1], content: streamedContent };
          return next;
        });
      },
      (fullText) => {
        setIsLoading(false);
        setMessages(prev => {
          const next = [...prev];
          next[next.length - 1] = { ...next[next.length - 1], content: fullText, isStreaming: false };
          return next;
        });
      },
      (error) => {
        console.error(error);
        setIsLoading(false);
        setMessages(prev => {
          const next = [...prev];
          next[next.length - 1] = { ...next[next.length - 1], content: '*(Error communicating with AI COO)*', isStreaming: false };
          return next;
        });
      }
    );
  };

  const handleStop = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      setIsLoading(false);
      setMessages(prev => {
        const next = [...prev];
        next[next.length - 1].isStreaming = false;
        return next;
      });
    }
  };

  return (
    <div style={{ height: 'calc(100vh - 4rem)', display: 'flex', flexDirection: 'column' }}>
      <div className="page-header">
        <h1 className="page-title">AI COO Assistant</h1>
      </div>

      <div className="glass-panel" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden', padding: 0 }}>
        <div style={{ flex: 1, overflowY: 'auto', padding: '1.5rem' }}>
          {messages.length === 0 && (
            <div style={{ textAlign: 'center', color: 'var(--text-muted)', marginTop: '4rem' }}>
              <p>Hello! I'm your AI COO.</p>
              <p>Ask me about inventory, sales, fraud, or ask me to generate a report.</p>
            </div>
          )}
          {messages.map((msg, i) => (
            <ChatBubble key={i} role={msg.role} content={msg.content} />
          ))}
          <div ref={messagesEndRef} />
        </div>

        <div style={{ padding: '1rem', borderTop: '1px solid var(--border-color)', background: 'var(--bg-surface)' }}>
          <form onSubmit={handleSubmit} style={{ display: 'flex', gap: '0.5rem' }}>
            <input
              type="text"
              className="form-input"
              value={input}
              onChange={e => setInput(e.target.value)}
              placeholder="Ask the AI COO..."
              disabled={isLoading}
              style={{ flex: 1 }}
            />
            {isLoading ? (
              <button type="button" onClick={handleStop} className="btn btn-outline" style={{ color: 'var(--danger)', borderColor: 'var(--danger-light)' }}>
                Stop
              </button>
            ) : (
              <button type="submit" className="btn btn-primary" disabled={!input.trim()}>
                <Send size={18} />
              </button>
            )}
          </form>
        </div>
      </div>
    </div>
  );
};

export default AIChat;
