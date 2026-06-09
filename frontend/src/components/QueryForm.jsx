import React, { useState } from 'react';
import axios from 'axios';

export default function QueryForm() {
  const [question, setQuestion] = useState('');
  const [role, setRole] = useState('');
  const [team, setTeam] = useState('');
  const [answer, setAnswer] = useState('');
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await axios.post('/query', { question, role, team });
      setAnswer(res.data.answer);
      setSources(res.data.sources || []);
    } catch (err) {
      setError(err.response?.data?.detail || 'Request failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>Ask the Onboarding Agent</h2>
      <form onSubmit={handleSubmit} style={{ marginTop: '1rem' }}>
        <label>Your Question</label>
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="e.g. How do I get access to the AWS console?"
          required
        />
        <label>Your Role (optional)</label>
        <input value={role} onChange={(e) => setRole(e.target.value)} placeholder="e.g. Software Engineer" />
        <label>Your Team (optional)</label>
        <input value={team} onChange={(e) => setTeam(e.target.value)} placeholder="e.g. Platform" />
        <button className="primary" type="submit" disabled={loading || !question}>
          {loading ? 'Thinking...' : 'Ask'}
        </button>
      </form>
      {error && <p style={{ color: 'red', marginTop: '1rem' }}>{error}</p>}
      {answer && (
        <div className="answer-box">
          <p>{answer}</p>
        </div>
      )}
      {sources.length > 0 && (
        <div className="sources">
          <h4>Sources</h4>
          <ul>
            {sources.map((s, i) => (
              <li key={i}>{s.source}: {s.title}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
