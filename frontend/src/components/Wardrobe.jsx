import React, { useRef, useState } from 'react';
import {
  Camera,
  Check,
  ExternalLink,
  Loader2,
  Plus,
  Search,
  Shirt,
  Trash2,
  Upload,
  X,
} from 'lucide-react';
import { api } from '../api.js';

const CATEGORIES = ['all', 'outerwear', 'top', 'bottom', 'shoes', 'accessory', 'fullbody'];
const FITS = ['slim', 'regular', 'relaxed', 'boxy', 'oversized', 'tailored'];
const UNDERTONES = ['warm', 'cool', 'neutral'];

const EMPTY_FORM = {
  name: '',
  category: 'outerwear',
  subcategory: '',
  primary_color: '',
  secondary_color: '',
  color_hex: '#7B4B2A',
  undertone: 'warm',
  fit: 'regular',
  fabric: '',
  pattern: 'solid',
  warmth: 3,
  formality: 3,
  weather_tags: ['mild'],
  style_tags: ['casual'],
  brand: '',
  notes: '',
  status: 'clean',
  image_path: '',
  reference_url: '',
  reference_title: '',
  reference_image: '',
};

export default function Wardrobe({ items, onChanged }) {
  const [filterCat, setFilterCat] = useState('all');
  const [showAdd, setShowAdd] = useState(false);
  const [uploadingId, setUploadingId] = useState(null);
  const photoInputRef = useRef(null);
  const photoTargetIdRef = useRef(null);

  const filtered =
    filterCat === 'all' ? items : items.filter((i) => i.category === filterCat);

  const toggleLaundry = async (item) => {
    const next = item.status === 'clean' ? 'laundry' : 'clean';
    await api.updateItem(item.id, { status: next });
    onChanged();
  };

  const handleDelete = async (item) => {
    if (!window.confirm(`Remove "${item.name}" from your wardrobe?`)) return;
    await api.deleteItem(item.id);
    onChanged();
  };

  const triggerPhotoUpload = (item) => {
    photoTargetIdRef.current = item.id;
    photoInputRef.current?.click();
  };

  const handlePhotoSelected = async (e) => {
    const file = e.target.files?.[0];
    const targetId = photoTargetIdRef.current;
    e.target.value = '';
    if (!file || !targetId) return;
    setUploadingId(targetId);
    try {
      await api.uploadItemPhoto(targetId, file);
      onChanged();
    } finally {
      setUploadingId(null);
      photoTargetIdRef.current = null;
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h2 className="page-title">Your Wardrobe</h2>
          <p className="page-subtitle">
            Upload a photo with an optional hint. Local AI tags the properties and searches closest models online.
          </p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowAdd(true)}>
          <Plus size={17} /> Add Item
        </button>
      </div>

      <input
        ref={photoInputRef}
        type="file"
        accept="image/*"
        hidden
        onChange={handlePhotoSelected}
      />

      <div className="chip-group" style={{ marginBottom: 20 }}>
        {CATEGORIES.map((c) => (
          <button
            key={c}
            className={`chip ${filterCat === c ? 'selected' : ''}`}
            onClick={() => setFilterCat(c)}
            style={{ textTransform: 'capitalize' }}
          >
            {c}
          </button>
        ))}
      </div>

      {filtered.length === 0 ? (
        <div className="card empty-state">
          <Shirt size={36} strokeWidth={1.5} />
          <h3>No items here yet</h3>
          <p>Click "Add Item" to upload your brown jacket or other staples.</p>
        </div>
      ) : (
        <div className="wardrobe-grid">
          {filtered.map((item) => (
            <div
              className={`item-card ${item.status === 'laundry' ? 'laundry' : ''}`}
              key={item.id}
            >
              <div className={`item-img-wrap ${item.reference_image && item.image_path ? 'has-hover-swap' : ''}`}>
                {item.reference_image || item.image_path ? (
                  <>
                    <img
                      className="item-img-front"
                      src={item.reference_image || item.image_path}
                      alt={item.name}
                      onError={(e) => {
                        if (item.image_path && e.currentTarget.src !== window.location.origin + item.image_path) {
                          e.currentTarget.src = item.image_path;
                        }
                      }}
                    />
                    {item.reference_image && item.image_path && (
                      <img
                        className="item-img-hover"
                        src={item.image_path}
                        alt={`${item.name} (your photo)`}
                      />
                    )}
                  </>
                ) : (
                  <div
                    className="item-img-placeholder"
                    style={{ background: item.color_hex || '#ddd' }}
                  >
                    No photo
                  </div>
                )}
                {item.reference_image && (
                  <span className="cover-badge">
                    <span className="badge-front">Stock</span>
                    {item.image_path && <span className="badge-hover">Yours</span>}
                  </span>
                )}
                <span className={`item-status-badge ${item.status === 'laundry' ? 'laundry' : ''}`}>
                  {item.status}
                </span>
              </div>

              <div className="item-body">
                <h4 className="item-name">{item.name}</h4>
                <div className="item-meta">
                  <span
                    className="color-swatch"
                    style={{ background: item.color_hex || '#888' }}
                  />
                  <span style={{ textTransform: 'capitalize' }}>{item.category}</span>
                  <span>·</span>
                  <span style={{ textTransform: 'capitalize' }}>{item.fit}</span>
                </div>
                <div className="item-meta">
                  <span>Warmth {item.warmth}/5</span>
                  <span>·</span>
                  <span>Formality {item.formality}/5</span>
                </div>
                {item.reference_url && (
                  <a
                    href={item.reference_url}
                    target="_blank"
                    rel="noreferrer"
                    style={{
                      fontSize: '0.76rem',
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: 4,
                    }}
                  >
                    Matched model <ExternalLink size={11} />
                  </a>
                )}
                <div className="item-actions">
                  <button
                    className="btn btn-secondary btn-sm"
                    onClick={() => triggerPhotoUpload(item)}
                    disabled={uploadingId === item.id}
                    title={item.image_path ? 'Replace your photo' : 'Upload your photo'}
                  >
                    {uploadingId === item.id ? (
                      <Loader2 size={14} className="spinner" />
                    ) : (
                      <Camera size={14} />
                    )}
                  </button>
                  <button
                    className="btn btn-secondary btn-sm"
                    style={{ flex: 1 }}
                    onClick={() => toggleLaundry(item)}
                  >
                    {item.status === 'clean' ? 'Mark Laundry' : 'Mark Clean'}
                  </button>
                  <button
                    className="btn btn-ghost btn-sm"
                    onClick={() => handleDelete(item)}
                    title="Delete item"
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {showAdd && (
        <AddItemModal
          onClose={() => setShowAdd(false)}
          onSaved={() => {
            setShowAdd(false);
            onChanged();
          }}
        />
      )}
    </div>
  );
}

function AddItemModal({ onClose, onSaved }) {
  const fileRef = useRef(null);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState('');
  const [hint, setHint] = useState('');
  const [analyzing, setAnalyzing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [aiWarning, setAiWarning] = useState('');

  const [form, setForm] = useState(EMPTY_FORM);
  const [searchQuery, setSearchQuery] = useState('');
  const [candidates, setCandidates] = useState([]);
  const [searching, setSearching] = useState(false);
  const [selectedCandIdx, setSelectedCandIdx] = useState(null);
  const [step, setStep] = useState('upload'); // upload | review

  const onFilePick = (f) => {
    if (!f) return;
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setError('');
  };

  const handleAnalyze = async () => {
    if (!file) {
      setError('Please pick a photo first (or click Skip to enter manually).');
      return;
    }
    setAnalyzing(true);
    setError('');
    setAiWarning('');
    try {
      const res = await api.analyzeItem(file, hint);
      const a = res.analysis || {};
      if (res.ai_error) {
        setAiWarning(`Local AI note: ${res.ai_error}. You can still edit everything manually below.`);
      }
      setForm({
        ...EMPTY_FORM,
        ...a,
        image_path: res.image_path,
        weather_tags: Array.isArray(a.weather_tags) ? a.weather_tags : ['mild'],
        style_tags: Array.isArray(a.style_tags) ? a.style_tags : ['casual'],
      });
      setSearchQuery(a.search_query || hint || a.name || '');
      setCandidates(res.candidates?.results || []);
      setStep('review');
    } catch (err) {
      setError(err.message);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleRefineSearch = async () => {
    if (!searchQuery.trim()) return;
    setSearching(true);
    setSelectedCandIdx(null);
    try {
      const res = await api.searchCandidates(searchQuery);
      setCandidates(res.results || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setSearching(false);
    }
  };

  const chooseCandidate = (c, idx) => {
    setSelectedCandIdx(idx);
    setForm((prev) => ({
      ...prev,
      reference_url: c.source_url || c.image_url,
      reference_title: c.title || '',
      reference_image: c.thumbnail_url || c.image_url || '',
    }));
  };

  const handleSave = async (e) => {
    e.preventDefault();
    if (!form.name.trim()) {
      setError('Please give this item a name.');
      return;
    }
    setSaving(true);
    setError('');
    try {
      await api.createItem(form);
      onSaved();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Add Wardrobe Item</h2>
          <button className="btn btn-ghost" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        {error && <div className="alert alert-error">{error}</div>}
        {aiWarning && <div className="alert alert-info">{aiWarning}</div>}

        {step === 'upload' && (
          <div>
            <div
              className="dropzone"
              onClick={() => fileRef.current?.click()}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                onFilePick(e.dataTransfer.files?.[0]);
              }}
            >
              <input
                ref={fileRef}
                type="file"
                accept="image/*"
                hidden
                onChange={(e) => onFilePick(e.target.files?.[0])}
              />
              {preview ? (
                <img
                  src={preview}
                  alt="Preview"
                  style={{ maxHeight: 260, borderRadius: 10, objectFit: 'contain' }}
                />
              ) : (
                <>
                  <Upload size={32} color="var(--accent)" />
                  <p style={{ margin: '10px 0 4px', fontWeight: 600 }}>
                    Drop a clothing photo or click to browse
                  </p>
                  <p style={{ margin: 0, fontSize: '0.84rem', color: 'var(--muted)' }}>
                    Supports JPG, PNG, WebP
                  </p>
                </>
              )}
            </div>

            <div className="form-group" style={{ marginTop: 18 }}>
              <label className="form-label">Optional Hint (helps reverse search &amp; AI)</label>
              <input
                className="input"
                value={hint}
                onChange={(e) => setHint(e.target.value)}
                placeholder='e.g. "Zara brown suede trucker jacket" or "boxy vintage leather bomber"'
              />
            </div>

            <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end' }}>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setStep('review')}
              >
                Skip to Manual Entry
              </button>
              <button
                type="button"
                className="btn btn-primary"
                onClick={handleAnalyze}
                disabled={analyzing || !file}
              >
                {analyzing ? (
                  <>
                    <Loader2 size={16} className="spinner" /> Analyzing &amp; Searching...
                  </>
                ) : (
                  <>Analyze Photo &amp; Find Closest Models</>
                )}
              </button>
            </div>
          </div>
        )}

        {step === 'review' && (
          <form onSubmit={handleSave}>
            <div style={{ marginBottom: 20 }}>
              <label className="form-label">
                Closest Online Models (pick one to link reference specs, or skip)
              </label>
              <div style={{ display: 'flex', gap: 8, marginBottom: 10 }}>
                <input
                  className="input"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Refine search query (brand, model, color, fabric...)"
                />
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={handleRefineSearch}
                  disabled={searching}
                >
                  {searching ? <Loader2 size={15} className="spinner" /> : <Search size={15} />}
                  Search
                </button>
              </div>

              {candidates.length > 0 && (
                <div className="candidate-grid">
                  {candidates.map((c, idx) => (
                    <div
                      key={idx}
                      className={`candidate-card ${selectedCandIdx === idx ? 'selected' : ''}`}
                      onClick={() => chooseCandidate(c, idx)}
                    >
                      <img src={c.thumbnail_url || c.image_url} alt={c.title} />
                      <div className="candidate-title">
                        {selectedCandIdx === idx && (
                          <Check size={12} color="var(--accent)" style={{ marginRight: 4 }} />
                        )}
                        {c.title}
                      </div>
                    </div>
                  ))}
                </div>
              )}
              {form.reference_url && (
                <div style={{ fontSize: '0.8rem', marginTop: 6, color: 'var(--success)' }}>
                  Linked reference: {form.reference_title || form.reference_url}
                </div>
              )}
            </div>

            <div className="row-2 form-group">
              <div>
                <label className="form-label">Name</label>
                <input
                  className="input"
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  required
                />
              </div>
              <div>
                <label className="form-label">Category</label>
                <select
                  className="select"
                  value={form.category}
                  onChange={(e) => setForm({ ...form, category: e.target.value })}
                >
                  {CATEGORIES.filter((c) => c !== 'all').map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="row-3 form-group">
              <div>
                <label className="form-label">Primary Color</label>
                <input
                  className="input"
                  value={form.primary_color}
                  onChange={(e) => setForm({ ...form, primary_color: e.target.value })}
                />
              </div>
              <div>
                <label className="form-label">Color Hex</label>
                <div style={{ display: 'flex', gap: 6 }}>
                  <input
                    type="color"
                    value={form.color_hex || '#7B4B2A'}
                    onChange={(e) => setForm({ ...form, color_hex: e.target.value })}
                    style={{ width: 42, height: 40, border: 'none', padding: 0, background: 'none' }}
                  />
                  <input
                    className="input"
                    value={form.color_hex}
                    onChange={(e) => setForm({ ...form, color_hex: e.target.value })}
                  />
                </div>
              </div>
              <div>
                <label className="form-label">Undertone</label>
                <select
                  className="select"
                  value={form.undertone}
                  onChange={(e) => setForm({ ...form, undertone: e.target.value })}
                >
                  {UNDERTONES.map((u) => (
                    <option key={u} value={u}>
                      {u}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="row-3 form-group">
              <div>
                <label className="form-label">Fit</label>
                <select
                  className="select"
                  value={form.fit}
                  onChange={(e) => setForm({ ...form, fit: e.target.value })}
                >
                  {FITS.map((f) => (
                    <option key={f} value={f}>
                      {f}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="form-label">Fabric</label>
                <input
                  className="input"
                  value={form.fabric}
                  onChange={(e) => setForm({ ...form, fabric: e.target.value })}
                />
              </div>
              <div>
                <label className="form-label">Brand (optional)</label>
                <input
                  className="input"
                  value={form.brand}
                  onChange={(e) => setForm({ ...form, brand: e.target.value })}
                />
              </div>
            </div>

            <div className="row-2 form-group">
              <div>
                <label className="form-label">Warmth: {form.warmth}/5</label>
                <input
                  type="range"
                  min="1"
                  max="5"
                  value={form.warmth}
                  onChange={(e) => setForm({ ...form, warmth: Number(e.target.value) })}
                  style={{ width: '100%', accentColor: 'var(--accent)' }}
                />
              </div>
              <div>
                <label className="form-label">Formality: {form.formality}/5</label>
                <input
                  type="range"
                  min="1"
                  max="5"
                  value={form.formality}
                  onChange={(e) => setForm({ ...form, formality: Number(e.target.value) })}
                  style={{ width: '100%', accentColor: 'var(--accent)' }}
                />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label">Notes (e.g. layering limits, fit quirks)</label>
              <textarea
                className="textarea"
                value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
              />
            </div>

            <div style={{ display: 'flex', gap: 10, justifyContent: 'space-between' }}>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setStep('upload')}
              >
                Back
              </button>
              <button className="btn btn-primary" type="submit" disabled={saving}>
                {saving ? <Loader2 size={15} className="spinner" /> : <Check size={15} />}
                Save to Wardrobe
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
