import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './IngestPanel.css';

const SOURCES = ['confluence', 'jira', 'gitlab', 'local'];

export default function IngestPanel() {
  const [selected, setSelected] = useState(['local']);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [stats, setStats] = useState(null);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const { data } = await axios.get('/collections/stats');
      setStats(data);
    } catch {}
  };

  const toggle = source => {
    setSelected(prev =>
      prev.includes(source) ? prev.filter(s => s !== source) : [...prev, source]
    );
  };

  const ingest = async () => {
    if (!selected.length) { setError('Select at least one source.'); return; }
    setError('');
    setResult(null);
    setLoading(true);
    try {
      const { data } = await axios.post('/ingest', { sources: selected });
      setResult(data.details);
      await fetchStats();
    } catch {
      setError('Ingestion failed. Check your API credentials in .env.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="ingest-container">
      <div className="card">
        <h2>Ingest Knowledge Sources</h2>
        <p className="ingest-desc">Select sources to load into the vector store (ChromaDB).</p>
        <div className="source-grid">
          {SOURCES.map(s => (
            <label key={s} className={`source-card ${selected.includes(s) ? 'checked' : ''}`}>
              <input type="checkbox" checked={selected.includes(s)} onChange={() => toggle(s)} />
              <span className="source-icon">{iconFor(s)}</span>
              <span className="source-name">{s.charAt(0).toUpperCase() + s.slice(1)}</span>
            </label>
          ))}
        </div>
        {error && <p className="error">{error}</p>}
        <button className="primary-btn" onClick={ingest} disabled={loading || !selected.length}>
          {loading ? 'Ingesting...' : 'Start Ingestion'}
        </button>
      </div>

      {result && (
        <div className="card result-card">
          <h3>Ingestion Result</h3>
          <ul>
            {Object.entries(result).map(([k, v]) => (
              <li key={k}><strong>{k}</strong>: {v} {k.includes('chunk') ? 'chunks' : 'documents'}</li>
            ))}
          </ul>
        </div>
      )}

      {stats && (
        <div className="card stats-card">
          <h3>Vector Store Stats</h3>
          <p><strong>Collection:</strong> {stats.collection}</p>
          <p><strong>Documents indexed:</strong> {stats.document_count}</p>
          <p><strong>Storage path:</strong> <code>{stats.persist_dir}</code></p>
        </div>
      )}
    </div>
  );
}

function iconFor(source) {
  const icons = { confluence: '\u{1F4C4}', jira: '\u{1F3AF}', gitlab: '\u{1F98A}', local: '\u{1F4C1}' };
  return icons[source] || '\u{1F4E6}';
}
