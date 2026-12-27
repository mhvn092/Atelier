import React, { useRef, useState } from 'react';
import { ExternalLink, Loader2, ScanEye, Upload } from 'lucide-react';
import { api } from '../api.js';

export default function StealThisLook({ items, onGoWardrobe }) {
  const fileRef = useRef(null);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const onFilePick = (f) => {
    if (!f) return;
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setResult(null);
    setError('');
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setError('');
    try {
      const data = await api.stealLook(file);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h2 className="page-title">Steal This Look</h2>
          <p className="page-subtitle">
            Drop a Pinterest screenshot or street-style photo — Atelier breaks it down piece by piece and matches it to your own wardrobe.
          </p>
        </div>
      </div>

      {items.length === 0 && (
        <div className="alert alert-info">
          Add some clothes to your{' '}
          <button
            onClick={onGoWardrobe}
            style={{
              background: 'none',
              border: 'none',
              padding: 0,
              color: 'inherit',
              fontWeight: 700,
              textDecoration: 'underline',
              cursor: 'pointer',
            }}
          >
            wardrobe
          </button>{' '}
          first so I can find substitutes for the reference outfit.
        </div>
      )}

      <div className="picker-layout">
        <div className="card">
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
                alt="Inspiration outfit"
                style={{ maxWidth: '100%', maxHeight: 380, borderRadius: 10 }}
              />
            ) : (
              <>
                <Upload size={32} color="var(--accent)" />
                <p style={{ margin: '10px 0 4px', fontWeight: 600 }}>
                  Drop a Pinterest outfit screenshot
                </p>
                <p style={{ margin: 0, fontSize: '0.84rem', color: 'var(--muted)' }}>
                  Click to browse or drag &amp; drop
                </p>
              </>
            )}
          </div>

          {error && (
            <div className="alert alert-error" style={{ marginTop: 14 }}>
              {error}
            </div>
          )}

          <button
            className="btn btn-primary btn-block"
            style={{ marginTop: 16 }}
            disabled={!file || loading || items.length === 0}
            onClick={handleAnalyze}
          >
            {loading ? (
              <>
                <Loader2 size={17} className="spinner" /> Matching your wardrobe...
              </>
            ) : (
              <>
                <ScanEye size={17} /> Match This Outfit
              </>
            )}
          </button>
        </div>

        <div>
          {!result && !loading && (
            <div className="card empty-state">
              <ScanEye size={36} strokeWidth={1.5} />
              <h3>Turn inspiration into your closet</h3>
              <p style={{ maxWidth: 420, margin: '0 auto' }}>
                Upload any saved look and see which exact items you already own, how closely they substitute, and what single piece might be missing.
              </p>
            </div>
          )}

          {loading && (
            <div className="card empty-state">
              <Loader2 size={32} className="spinner" color="var(--accent)" />
              <h3>Analyzing the reference outfit</h3>
              <p>Breaking down each piece with your local vision model...</p>
            </div>
          )}

          {result && (
            <div className="card">
              <h3 className="outfit-title" style={{ marginBottom: 8 }}>
                Look Breakdown
              </h3>
              <p className="outfit-notes" style={{ marginBottom: 18 }}>
                {result.vibe_summary}
              </p>

              {result.pieces?.map((p, idx) => (
                <div className="steal-piece" key={idx}>
                  <div>
                    <div className="form-label" style={{ marginBottom: 4 }}>
                      {p.slot}
                    </div>
                    <div style={{ fontWeight: 600 }}>{p.detected_item}</div>
                    <div style={{ fontSize: '0.82rem', color: 'var(--muted)' }}>
                      {p.color} · {p.fit}
                    </div>
                  </div>
                  <div>
                    {p.matched_item ? (
                      <div className="match-box">
                        {p.matched_item.reference_image || p.matched_item.image_path ? (
                          <img
                            src={p.matched_item.reference_image || p.matched_item.image_path}
                            alt={p.matched_item.name}
                          />
                        ) : (
                          <div
                            style={{
                              width: 58,
                              height: 70,
                              borderRadius: 7,
                              background: p.matched_item.color_hex || '#ccc',
                            }}
                          />
                        )}
                        <div>
                          <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>
                            {p.matched_item.name}
                          </div>
                          <div style={{ fontSize: '0.78rem', color: 'var(--muted)' }}>
                            {p.match_reason}
                          </div>
                        </div>
                      </div>
                    ) : (
                      <div className="alert alert-info" style={{ marginBottom: 0 }}>
                        <strong>Missing:</strong> {p.match_reason || 'No close match in your closet.'}
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {result.missing_items?.length > 0 && (
                <div className="alert alert-info" style={{ marginTop: 12 }}>
                  <strong>Pieces to consider adding:</strong> {result.missing_items.join(', ')}
                </div>
              )}

              {result.pinterest_inspo?.deep_link && (
                <div className="inspo-section" style={{ marginTop: 16 }}>
                  <div className="inspo-head">
                    <span>Similar Pinterest Looks</span>
                    <a
                      href={result.pinterest_inspo.deep_link}
                      target="_blank"
                      rel="noreferrer"
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: 4,
                        fontSize: '0.82rem',
                      }}
                    >
                      Open on Pinterest <ExternalLink size={13} />
                    </a>
                  </div>
                  {result.pinterest_inspo.results?.length > 0 && (
                    <div className="inspo-grid">
                      {result.pinterest_inspo.results.map((pin, idx) => (
                        <a
                          key={idx}
                          className="inspo-tile"
                          href={pin.source_url || result.pinterest_inspo.deep_link}
                          target="_blank"
                          rel="noreferrer"
                        >
                          <img src={pin.thumbnail_url || pin.image_url} alt={pin.title} />
                        </a>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
