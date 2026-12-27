import React, { useEffect, useState } from 'react';
import { Sparkles, Shirt, ScanEye, Settings as SettingsIcon } from 'lucide-react';
import { api } from './api.js';
import OutfitPicker from './components/OutfitPicker.jsx';
import Wardrobe from './components/Wardrobe.jsx';
import StealThisLook from './components/StealThisLook.jsx';
import SettingsModal from './components/SettingsModal.jsx';

export default function App() {
  const [tab, setTab] = useState('picker');
  const [items, setItems] = useState([]);
  const [health, setHealth] = useState(null);
  const [settings, setSettings] = useState(null);
  const [showSettings, setShowSettings] = useState(false);

  const refreshItems = async () => {
    try {
      const data = await api.listItems();
      setItems(data);
    } catch {
      // backend might still be starting
    }
  };

  const refreshHealth = async () => {
    try {
      const h = await api.health();
      setHealth(h);
    } catch {
      setHealth({ status: 'offline', ollama: { online: false } });
    }
  };

  const refreshSettings = async () => {
    try {
      const s = await api.getSettings();
      setSettings(s);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    refreshItems();
    refreshHealth();
    refreshSettings();
  }, []);

  const ollamaOnline = Boolean(health?.ollama?.online);

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand">
            <h1>Atelier</h1>
            <span className="brand-sub">Local Outfit Picker</span>
          </div>

          <nav className="nav-tabs" aria-label="Primary">
            <button
              className={`nav-tab ${tab === 'picker' ? 'active' : ''}`}
              onClick={() => setTab('picker')}
            >
              <Sparkles size={16} />
              Pick Outfit
            </button>
            <button
              className={`nav-tab ${tab === 'wardrobe' ? 'active' : ''}`}
              onClick={() => setTab('wardrobe')}
            >
              <Shirt size={16} />
              Wardrobe ({items.length})
            </button>
            <button
              className={`nav-tab ${tab === 'steal' ? 'active' : ''}`}
              onClick={() => setTab('steal')}
            >
              <ScanEye size={16} />
              Steal This Look
            </button>
          </nav>

          <div className="header-right">
            <div className="status-pill" title={ollamaOnline ? health?.ollama?.active_model : 'Start Ollama to enable local AI'}>
              <span className={`status-dot ${ollamaOnline ? 'online' : 'offline'}`} />
              {ollamaOnline ? 'Ollama Ready' : 'Ollama Offline'}
            </div>
            <button
              className="btn btn-ghost btn-sm"
              onClick={() => setShowSettings(true)}
              aria-label="Settings"
              title="Settings"
            >
              <SettingsIcon size={18} />
            </button>
          </div>
        </div>
      </header>

      <main className="main-content">
        {tab === 'picker' && (
          <OutfitPicker
            items={items}
            defaultCity={settings?.default_city || 'London'}
            onGoWardrobe={() => setTab('wardrobe')}
          />
        )}
        {tab === 'wardrobe' && (
          <Wardrobe items={items} onChanged={refreshItems} />
        )}
        {tab === 'steal' && (
          <StealThisLook items={items} onGoWardrobe={() => setTab('wardrobe')} />
        )}
      </main>

      {showSettings && (
        <SettingsModal
          onClose={() => setShowSettings(false)}
          onSaved={(updated) => {
            setSettings(updated);
            refreshHealth();
          }}
        />
      )}
    </div>
  );
}
