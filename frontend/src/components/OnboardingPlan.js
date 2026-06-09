import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import axios from 'axios';
import './OnboardingPlan.css';

export default function OnboardingPlan() {
  const [name, setName] = useState('');
  const [role, setRole] = useState('');
  const [team, setTeam] = useState('');
  const [plan, setPlan] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const generate = async () => {
    if (!role.trim() || !team.trim()) { setError('Role and team are required.'); return; }
    setError('');
    setLoading(true);
    try {
      const { data } = await axios.post('/onboarding-plan', { role, team, name: name || 'New Employee' });
      setPlan(data.plan);
    } catch {
      setError('Failed to generate plan. Make sure documents are ingested first.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="plan-container">
      <div className="card plan-form">
        <h2>Generate Onboarding Plan</h2>
        <div className="form-grid">
          <div>
            <label>Full Name (optional)</label>
            <input placeholder="Jane Smith" value={name} onChange={e => setName(e.target.value)} />
          </div>
          <div>
            <label>Role *</label>
            <input placeholder="e.g. Backend Engineer" value={role} onChange={e => setRole(e.target.value)} />
          </div>
          <div>
            <label>Team *</label>
            <input placeholder="e.g. Platform" value={team} onChange={e => setTeam(e.target.value)} />
          </div>
        </div>
        {error && <p className="error">{error}</p>}
        <button className="primary-btn" onClick={generate} disabled={loading}>
          {loading ? 'Generating...' : 'Generate Plan'}
        </button>
      </div>
      {plan && (
        <div className="card plan-output">
          <ReactMarkdown>{plan}</ReactMarkdown>
        </div>
      )}
    </div>
  );
}
