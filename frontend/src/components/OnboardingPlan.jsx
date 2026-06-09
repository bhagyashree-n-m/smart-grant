import React, { useState } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';

export default function OnboardingPlan() {
  const [role, setRole] = useState('');
  const [team, setTeam] = useState('');
  const [name, setName] = useState('');
  const [plan, setPlan] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await axios.post('/onboarding-plan', { role, team, name });
      setPlan(res.data.plan);
    } catch (err) {
      setError(err.response?.data?.detail || 'Request failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>Generate Onboarding Plan</h2>
      <form onSubmit={handleSubmit} style={{ marginTop: '1rem' }}>
        <label>Employee Name</label>
        <input value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. Jane Smith" />
        <label>Role *</label>
        <input value={role} onChange={(e) => setRole(e.target.value)} placeholder="e.g. Backend Engineer" required />
        <label>Team *</label>
        <input value={team} onChange={(e) => setTeam(e.target.value)} placeholder="e.g. Platform" required />
        <button className="primary" type="submit" disabled={loading || !role || !team}>
          {loading ? 'Generating...' : 'Generate Plan'}
        </button>
      </form>
      {error && <p style={{ color: 'red', marginTop: '1rem' }}>{error}</p>}
      {plan && (
        <div className="answer-box" style={{ marginTop: '1.5rem' }}>
          <ReactMarkdown>{plan}</ReactMarkdown>
        </div>
      )}
    </div>
  );
}
