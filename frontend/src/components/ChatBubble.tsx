import React from 'react';
import ReactMarkdown from 'react-markdown';
import { User, Brain } from 'lucide-react';

interface ChatBubbleProps {
  role: 'user' | 'assistant' | 'tool';
  content: string;
}

const ChatBubble: React.FC<ChatBubbleProps> = ({ role, content }) => {
  if (role === 'tool') return null; // We hide raw tool responses from the UI

  const isAssistant = role === 'assistant';

  return (
    <div style={{
      display: 'flex',
      gap: '1rem',
      marginBottom: '1.5rem',
      flexDirection: isAssistant ? 'row' : 'row-reverse'
    }}>
      <div style={{
        width: '40px',
        height: '40px',
        borderRadius: '50%',
        background: isAssistant ? 'var(--primary-light)' : 'var(--bg-surface-elevated)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        flexShrink: 0
      }}>
        {isAssistant ? <Brain size={20} color="var(--primary)" /> : <User size={20} color="var(--text-secondary)" />}
      </div>
      
      <div style={{
        background: isAssistant ? 'var(--glass-bg)' : 'var(--primary)',
        color: isAssistant ? 'var(--text-primary)' : 'white',
        padding: '1rem 1.5rem',
        borderRadius: '1rem',
        borderTopLeftRadius: isAssistant ? '0' : '1rem',
        borderTopRightRadius: isAssistant ? '1rem' : '0',
        maxWidth: '75%',
        boxShadow: 'var(--glass-shadow)',
        border: isAssistant ? '1px solid var(--glass-border)' : 'none'
      }}>
        <div className="markdown-content" style={{ fontSize: '0.9375rem', lineHeight: '1.6' }}>
          <ReactMarkdown>{content}</ReactMarkdown>
        </div>
      </div>
    </div>
  );
};

export default ChatBubble;
