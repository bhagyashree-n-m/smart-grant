import React, { useState } from 'react';
import QueryForm from './components/QueryForm';
import OnboardingPlan from './components/OnboardingPlan';
import IngestPanel from './components/IngestPanel';
import StatsCard from './components/StatsCard';
import './App.css';

export default function App() {
  const [activeTab, setActiveTab] = useState('query');

  return (
    <div className="app">
      <header className="app-header">
        <h1>Onboarding Agent</h1>
        <p>AI-powered internal knowledge assistant</p>
      </header>
      <nav className="app-nav">
        {['query', 'plan', 'ingest', 'stats'].map((tab) => (
          <button
            key={tab}
            className={activeTab === tab ? 'active' : ''}
            onClick={() => setActiveTab(tab)}
          >
            {tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </nav>
      <main className="app-main">
        {activeTab === 'query' && <QueryForm />}
        {activeTab === 'plan' && <OnboardingPlan />}
        {activeTab === 'ingest' && <IngestPanel />}
        {activeTab === 'stats' && <StatsCard />}
      </main>
    </div>
  );
}
