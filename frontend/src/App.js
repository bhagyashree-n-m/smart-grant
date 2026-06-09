import React, { useState } from 'react';
import Chat from './components/Chat';
import OnboardingPlan from './components/OnboardingPlan';
import IngestPanel from './components/IngestPanel';
import './App.css';

const TABS = ['Chat', 'Onboarding Plan', 'Ingest'];

export default function App() {
  const [tab, setTab] = useState('Chat');

  return (
    <div className="app">
      <header className="app-header">
        <h1>Onboarding Agent</h1>
        <p>AI-powered assistant for new employee onboarding</p>
      </header>
      <nav className="tab-nav">
        {TABS.map(t => (
          <button
            key={t}
            className={`tab-btn ${tab === t ? 'active' : ''}`}
            onClick={() => setTab(t)}
          >
            {t}
          </button>
        ))}
      </nav>
      <main className="app-main">
        {tab === 'Chat' && <Chat />}
        {tab === 'Onboarding Plan' && <OnboardingPlan />}
        {tab === 'Ingest' && <IngestPanel />}
      </main>
    </div>
  );
}
