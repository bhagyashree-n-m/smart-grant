import React, { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import axios from 'axios';
import './Chat.css';

export default function Chat() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hi! I\'m your onboarding assistant. Ask me anything about your new role, tools, processes, or team.' }
  ]);
  const [input, setInput] = useState('');
  const [role, setRole] = useState('');
  const [team, setTeam] = useState('');
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const send = async () => {
    const question = input.trim();
    if (!question || loading) return;

    setMessages(prev => [...prev, { role: 'user', content: question }]);
    setInput('');
    setLoading(true);

    try {
      const { data } = await axios.post('/query', { question, role: role || null, team: team || null });
      setMessages(prev => [
        ...prev,
        { role: 'assistant', content: data.answer, sources: data.sources }
      ]);
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, something went wrong. Please try again.' }]);
    } finally {
      setLoading(false);
    }
  };

  const onKeyDown = e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
  };

  return (
    <div className="chat-container card">
      <div className="chat-meta">
        <input placeholder="Your role (e.g. Backend Engineer)" value={role} onChange={e => setRole(e.target.value)} />
        <input placeholder="Your team (e.g. Platform)" value={team} onChange={e => setTeam(e.target.value)} />
      </div>
      <div className="chat-messages">
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            <div className="bubble">
              <ReactMarkdown>{msg.content}</ReactMarkdown>
              {msg.sources?.length > 0 && (
                <details className="sources">
                  <summary>{msg.sources.length} source(s)</summary>
                  <ul>
                    {msg.sources.map((s, j) => (
                      <li key={j}><strong>{s.source}</strong>: {s.title || s.source}</li>
                    ))}
                  </ul>
                </details>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="message assistant">
            <div className="bubble typing"><span /><span /><span /></div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>
      <div className="chat-input-row">
        <textarea
          rows={2}
          placeholder="Ask a question about onboarding..."
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={onKeyDown}
        />
        <button className="primary-btn" onClick={send} disabled={loading || !input.trim()}>Send</button>
      </div>
    </div>
  );
}
