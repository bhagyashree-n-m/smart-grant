import React, { useState } from 'react';
import axios from 'axios';

const ALL_SOURCES = ['confluence', 'jira', 'gitlab', 'local'];

export default function IngestPanel() {
  const [selected, setSelected] = useState(new Set(ALL_SOURCES));
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const toggle = (src) => {
    setSelected((prev) => {
      const next = new Set(prev);
      next.has(src) ? next.delete(src) : next.add(src);
      return next;
    });
  };

  const handleIngest = async () => {
    setLoading(true);
    setError('');
    setResult(null);
    try {
      const res = await axios.post('/ingest', { sources: [...selected] });
      setResult(res.data.details);
    } catch (err) {
      setError(err.response?.data?.detail || 'Ingest failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>Ingest Documents</h2>
      <p style={{ marginTop: '0.5rem', color: '#666' }}>
        Select sources to index into the knowledge base.
      </p>
      <div style={{ margin: '1rem 0', display: 'flex', gap: '1rem' }}>
        {ALL_SOURCES.map((src) => (
          <label key={src} style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', cursor: 'pointer' }}>
            <input type="checkbox" checked={selected.has(src)} onChange={() => toggle(src)} />
            {src.charAt(0).toUpperCase() + src.slice(1)}
          </label>
        ))}
      </div>
      <button className="primary" onClick={handleIngest} disabled={loading || selected.size === 0}>
        {loading ? 'Ingesting...' : 'Start Ingest'}
      </button>
      {error && <p style={{ color: 'red', marginTop: '1rem' }}>{error}</p>}
      {result && (
        <div className="answer-box" style={{ marginTop: '1rem' }}>
          <strong>Ingest complete</strong>
          <pre style={{ marginTop: '0.5rem', fontSize: '0.85rem' }}>{JSON.stringify(result, null, 2)}</pre>
        </div>
      )}
    </div>
  );
}
