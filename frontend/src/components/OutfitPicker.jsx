import React, { useState } from 'react';
import {
  CloudSun,
  ExternalLink,
  Heart,
  Loader2,
  Shirt,
  Sparkles,
} from 'lucide-react';
import { api } from '../api.js';

const STYLES = [
  'Smart Casual',
  'Minimalist',
  'Daniel Simmons',
  'POPEYE City Boy',
  'Streetwear',
  'Old Money',
  'Workwear',
  'Casual',
  'Vintage',
  'Sharp / Tailored',
];

const MOODS = [
  'Confident',
  'Cozy',
  'Low-key',
  'Sharp',
  'Effortless',
  'Experimental',
];

export default function OutfitPicker({ items, defaultCity, onGoWardrobe }) {
  const [anchorId, setAnchorId] = useState(null);
  const [style, setStyle] = useState('Smart Casual');
  const [mood, setMood] = useState('Confident');
  const [occasion, setOccasion] = useState('Work + Evening Out');
  const [dressLevel, setDressLevel] = useState(3);
  const [city, setCity] = useState(defaultCity || 'London');
  const [startHour, setStartHour] = useState(8);
  const [endHour, setEndHour] = useState(20);
  const [dayOffset, setDayOffset] = useState(0);
  const [extraNotes, setExtraNotes] = useState('');
  const [includeLaundry, setIncludeLaundry] = useState(false);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [savedIndexes, setSavedIndexes] = useState({});

  const cleanItems = includeLaundry
    ? items
    : items.filter((i) => (i.status || 'clean') === 'clean');

  const handlePick = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    setSavedIndexes({});
    try {
      const data = await api.pickOutfits({
        anchor_item_id: anchorId,
        style,
        mood,
        occasion,
        dress_level: Number(dressLevel),
        city: city.trim() || defaultCity || 'London',
        start_hour: Number(startHour),
        end_hour: Number(endHour),
        day_offset: Number(dayOffset),
        extra_notes: extraNotes,
        include_laundry: includeLaundry,
      });
      setResult(data);
    } catch (err) {
      setError(err.message || 'Could not generate outfits.');
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async (outfit, idx) => {
    try {
      await api.saveOutfit({
        title: outfit.title,
        item_ids: outfit.item_ids,
        style,
        mood,
        occasion,
        weather_summary: result?.weather?.summary || '',
        reasoning: outfit.why_it_works,
        liked: 1,
      });
      setSavedIndexes((prev) => ({ ...prev, [idx]: true }));
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h2 className="page-title">What should I wear today?</h2>
          <p className="page-subtitle">
            Pick an anchor piece (like your brown jacket), set the vibe and trip weather, and get styled combos with Pinterest inspo.
          </p>
        </div>
      </div>

      <div className="picker-layout">
        <form className="card" onSubmit={handlePick}>
          <div className="form-group">
            <label className="form-label">1. Anchor Piece (optional)</label>
            {cleanItems.length === 0 ? (
              <div className="alert alert-info" style={{ marginBottom: 0 }}>
                Your wardrobe is empty.{' '}
                <button
                  type="button"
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
                  Add clothes first
                </button>
                .
              </div>
            ) : (
              <div className="anchor-scroll">
                <button
                  type="button"
                  className={`anchor-tile ${anchorId === null ? 'selected' : ''}`}
                  onClick={() => setAnchorId(null)}
                >
                  <div
                    style={{
                      width: '100%',
                      aspectRatio: '1 / 1',
                      borderRadius: 6,
                      background: 'var(--surface-alt)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      marginBottom: 3,
                    }}
                  >
                    <Sparkles size={18} color="var(--muted)" />
                  </div>
                  <span>Any</span>
                </button>
                {cleanItems.map((it) => (
                  <button
                    key={it.id}
                    type="button"
                    className={`anchor-tile ${anchorId === it.id ? 'selected' : ''}`}
                    onClick={() => setAnchorId(anchorId === it.id ? null : it.id)}
                    title={it.name}
                  >
                    {it.reference_image || it.image_path ? (
                      <img src={it.reference_image || it.image_path} alt={it.name} />
                    ) : (
                      <div
                        style={{
                          width: '100%',
                          aspectRatio: '1 / 1',
                          borderRadius: 6,
                          background: it.color_hex || '#bbb',
                          marginBottom: 3,
                        }}
                      />
                    )}
                    <span>{it.name}</span>
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className="form-group">
            <label className="form-label">2. Style</label>
            <div className="chip-group">
              {STYLES.map((s) => (
                <button
                  key={s}
                  type="button"
                  className={`chip ${style === s ? 'selected' : ''}`}
                  onClick={() => setStyle(s)}
                >
                  {s}
                </button>
              ))}
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">3. Mood / Vibe</label>
            <div className="chip-group">
              {MOODS.map((m) => (
                <button
                  key={m}
                  type="button"
                  className={`chip ${mood === m ? 'selected' : ''}`}
                  onClick={() => setMood(m)}
                >
                  {m}
                </button>
              ))}
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">4. Where are you going?</label>
            <input
              className="input"
              value={occasion}
              onChange={(e) => setOccasion(e.target.value)}
              placeholder="e.g. Office then dinner, coffee date, errands"
            />
          </div>

          <div className="form-group">
            <label className="form-label">
              5. Dress-up level: {dressLevel}/5{' '}
              <span style={{ fontWeight: 400, textTransform: 'none' }}>
                ({['Very relaxed', 'Casual', 'Smart casual', 'Dressed up', 'Full formal'][dressLevel - 1]})
              </span>
            </label>
            <input
              type="range"
              min="1"
              max="5"
              value={dressLevel}
              onChange={(e) => setDressLevel(Number(e.target.value))}
              style={{ width: '100%', accentColor: 'var(--accent)' }}
            />
          </div>

          <div className="form-group">
            <label className="form-label">6. Weather Window</label>
            <div className="row-2" style={{ marginBottom: 8 }}>
              <input
                className="input"
                value={city}
                onChange={(e) => setCity(e.target.value)}
                placeholder="City (e.g. London)"
              />
              <select
                className="select"
                value={dayOffset}
                onChange={(e) => setDayOffset(Number(e.target.value))}
              >
                <option value={0}>Today</option>
                <option value={1}>Tomorrow</option>
                <option value={2}>In 2 days</option>
              </select>
            </div>
            <div className="row-2">
              <label style={{ fontSize: '0.82rem', color: 'var(--muted)' }}>
                Leave at
                <input
                  className="input"
                  type="number"
                  min="0"
                  max="23"
                  value={startHour}
                  onChange={(e) => setStartHour(Number(e.target.value))}
                />
              </label>
              <label style={{ fontSize: '0.82rem', color: 'var(--muted)' }}>
                Return at
                <input
                  className="input"
                  type="number"
                  min="0"
                  max="23"
                  value={endHour}
                  onChange={(e) => setEndHour(Number(e.target.value))}
                />
              </label>
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Extra notes (optional)</label>
            <textarea
              className="textarea"
              value={extraNotes}
              onChange={(e) => setExtraNotes(e.target.value)}
              placeholder="e.g. lots of walking, AC is freezing at work"
            />
          </div>

          <label
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 8,
              fontSize: '0.84rem',
              color: 'var(--muted)',
              marginBottom: 16,
              cursor: 'pointer',
            }}
          >
            <input
              type="checkbox"
              checked={includeLaundry}
              onChange={(e) => setIncludeLaundry(e.target.checked)}
            />
            Include items marked "in laundry"
          </label>

          {error && <div className="alert alert-error">{error}</div>}

          <button
            className="btn btn-primary btn-block"
            type="submit"
            disabled={loading || items.length === 0}
          >
            {loading ? (
              <>
                <Loader2 size={17} className="spinner" /> Styling your outfits...
              </>
            ) : (
              <>
                <Sparkles size={17} /> Generate Outfits
              </>
            )}
          </button>
        </form>

        <div>
          {!result && !loading && (
            <div className="card empty-state">
              <Shirt size={36} strokeWidth={1.5} />
              <h3>Ready when you are</h3>
              <p style={{ maxWidth: 420, margin: '0 auto' }}>
                Choose an anchor piece or leave it open, set your style, mood, and outing hours, and Atelier will combine items from your closet with weather-aware layering and Pinterest inspiration.
              </p>
            </div>
          )}

          {loading && (
            <div className="card empty-state">
              <Loader2 size={32} className="spinner" color="var(--accent)" />
              <h3>Checking weather &amp; styling combos</h3>
              <p>Running your local Ollama model and pulling Pinterest outfit references...</p>
            </div>
          )}

          {result && (
            <>
              {result.weather && (
                <div className="weather-banner">
                  <div className="weather-summary">
                    <CloudSun size={20} color="var(--accent)" />
                    <span>{result.weather.summary}</span>
                  </div>
                  {result.weather.hourly?.length > 0 && (
                    <div className="hourly-strip">
                      {result.weather.hourly.map((h) => (
                        <div className="hour-pill" key={h.time}>
                          <div style={{ color: 'var(--muted)' }}>{h.time}</div>
                          <strong>{h.temp_c}°C</strong>
                          <div>{h.rain_prob}% rain</div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {result.outfits?.map((o, idx) => (
                <div className="outfit-card" key={idx}>
                  <div className="outfit-header">
                    <div>
                      <h3 className="outfit-title">{o.title}</h3>
                      {o.color_palette?.length > 0 && (
                        <div className="palette-dots">
                          {o.color_palette.map((hex, i) => (
                            <span
                              key={i}
                              className="palette-dot"
                              style={{ background: hex }}
                              title={hex}
                            />
                          ))}
                        </div>
                      )}
                    </div>
                    <button
                      className="btn btn-secondary btn-sm"
                      onClick={() => handleSave(o, idx)}
                      disabled={savedIndexes[idx]}
                    >
                      <Heart
                        size={14}
                        fill={savedIndexes[idx] ? 'var(--accent)' : 'none'}
                        color="var(--accent)"
                      />
                      {savedIndexes[idx] ? 'Saved' : 'Save Look'}
                    </button>
                  </div>

                  <div
                    className={`outfit-hero-layout ${
                      o.pinterest_inspo?.results?.length > 0 ? 'has-cover' : ''
                    }`}
                  >
                    {o.pinterest_inspo?.results?.length > 0 && (
                      <a
                        className="complete-look-cover"
                        href={
                          o.pinterest_inspo.results[0].source_url ||
                          o.pinterest_inspo.deep_link
                        }
                        target="_blank"
                        rel="noreferrer"
                        title={o.pinterest_inspo.results[0].title || 'Complete look inspiration'}
                      >
                        <img
                          src={
                            o.pinterest_inspo.results[0].thumbnail_url ||
                            o.pinterest_inspo.results[0].image_url
                          }
                          alt={o.pinterest_inspo.results[0].title || 'Complete look reference'}
                        />
                        <span className="complete-look-label">
                          Complete Look <ExternalLink size={11} />
                        </span>
                      </a>
                    )}

                    <div className="flatlay-grid">
                      {o.items?.map((it) => (
                        <div className="flatlay-item" key={it.id}>
                          {it.reference_image || it.image_path ? (
                            <img src={it.reference_image || it.image_path} alt={it.name} />
                          ) : (
                            <div
                              style={{
                                width: '100%',
                                aspectRatio: '4 / 5',
                                background: it.color_hex || '#ccc',
                              }}
                            />
                          )}
                          <div className="flatlay-label" title={it.name}>
                            {it.name}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  <p className="outfit-notes">{o.why_it_works}</p>
                  {o.layering_tip && (
                    <div className="layering-tip">
                      <strong>Weather &amp; Layering:</strong> {o.layering_tip}
                    </div>
                  )}

                  {o.pinterest_inspo && (
                    <div className="inspo-section">
                      <div className="inspo-head">
                        <span>Pinterest Outfit Samples</span>
                        <a
                          href={o.pinterest_inspo.deep_link}
                          target="_blank"
                          rel="noreferrer"
                          style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: 4,
                            fontSize: '0.82rem',
                            fontWeight: 500,
                          }}
                        >
                          Open on Pinterest <ExternalLink size={13} />
                        </a>
                      </div>
                      {o.pinterest_inspo.results?.length > 0 ? (
                        <div className="inspo-grid">
                          {o.pinterest_inspo.results.map((pin, pIdx) => (
                            <a
                              key={pIdx}
                              className="inspo-tile"
                              href={pin.source_url || o.pinterest_inspo.deep_link}
                              target="_blank"
                              rel="noreferrer"
                              title={pin.title}
                            >
                              <img
                                src={pin.thumbnail_url || pin.image_url}
                                alt={pin.title || 'Pinterest outfit sample'}
                                loading="lazy"
                              />
                            </a>
                          ))}
                        </div>
                      ) : (
                        <div style={{ fontSize: '0.84rem', color: 'var(--muted)' }}>
                          No inline thumbnails returned — use the Pinterest link above to browse "{o.pinterest_query}".
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}

              {result.wardrobe_gap && (
                <div className="alert alert-info">
                  <strong>Wardrobe Gap Idea:</strong> {result.wardrobe_gap}
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
