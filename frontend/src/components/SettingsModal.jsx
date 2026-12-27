import React, { useEffect, useState } from 'react';
import { Check, Loader2, X } from 'lucide-react';
import { api } from '../api.js';

export default function SettingsModal({ onClose, onSaved }) {
  const [form, setForm] = useState({
    ollama_url: 'http://localhost:11434',
    ollama_model: 'hf.co/bartowski/gemma-4-12B-it-GGUF:Q4_K_M',
    serpapi_key: '',
    default_city: 'London',
  });
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');

  useEffect(() => {
    api
      .getSettings()
      .then((s) => setForm((prev) => ({ ...prev, ...s })))
      .catch(() => {});
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMessage('');
    try {
      const updated = await api.updateSettings(form);
      setMessage('Saved!');
      onSaved(updated);
      setTimeout(onClose, 500);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" style={{ maxWidth: 520 }} onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Settings</h2>
          <button className="btn btn-ghost" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSave}>
          <div className="form-group">
            <label className="form-label">Ollama URL</label>
            <input
              className="input"
              value={form.ollama_url}
              onChange={(e) => setForm({ ...form, ollama_url: e.target.value })}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Ollama Vision Model</label>
            <input
              className="input"
              value={form.ollama_model}
              onChange={(e) => setForm({ ...form, ollama_model: e.target.value })}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Default City (for Open-Meteo weather)</label>
            <input
              className="input"
              value={form.default_city}
              onChange={(e) => setForm({ ...form, default_city: e.target.value })}
            />
          </div>

          <div className="form-group">
            <label className="form-label">SerpApi Key (Optional — Google Lens reverse search)</label>
            <input
              className="input"
              type="password"
              value={form.serpapi_key}
              onChange={(e) => setForm({ ...form, serpapi_key: e.target.value })}
              placeholder="Leave empty for free zero-key DuckDuckGo image search"
            />
          </div>

          {message && <div className="alert alert-success">{message}</div>}

          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
            <button type="button" className="btn btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary" disabled={saving}>
              {saving ? <Loader2 size={15} className="spinner" /> : <Check size={15} />}
              Save Settings
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
