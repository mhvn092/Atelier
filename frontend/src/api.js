const JSON_HEADERS = { 'Content-Type': 'application/json' };

async function handle(res) {
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      message = data.detail || data.error || message;
    } catch {
      // ignore parse errors
    }
    throw new Error(message);
  }
  return res.json();
}

export const api = {
  health: () => fetch('/api/health').then(handle),
  getSettings: () => fetch('/api/settings').then(handle),
  updateSettings: (payload) =>
    fetch('/api/settings', {
      method: 'PUT',
      headers: JSON_HEADERS,
      body: JSON.stringify(payload),
    }).then(handle),

  listItems: (category = '', status = '') => {
    const params = new URLSearchParams();
    if (category) params.set('category', category);
    if (status) params.set('status', status);
    const qs = params.toString();
    return fetch(`/api/items${qs ? `?${qs}` : ''}`).then(handle);
  },
  createItem: (payload) =>
    fetch('/api/items', {
      method: 'POST',
      headers: JSON_HEADERS,
      body: JSON.stringify(payload),
    }).then(handle),
  updateItem: (id, payload) =>
    fetch(`/api/items/${id}`, {
      method: 'PUT',
      headers: JSON_HEADERS,
      body: JSON.stringify(payload),
    }).then(handle),
  deleteItem: (id) =>
    fetch(`/api/items/${id}`, { method: 'DELETE' }).then(handle),
  uploadItemPhoto: (id, file) => {
    const fd = new FormData();
    fd.append('file', file);
    return fetch(`/api/items/${id}/photo`, { method: 'POST', body: fd }).then(handle);
  },

  analyzeItem: (file, hint = '') => {
    const fd = new FormData();
    fd.append('file', file);
    fd.append('hint', hint);
    return fetch('/api/items/analyze', { method: 'POST', body: fd }).then(handle);
  },
  searchCandidates: (query) =>
    fetch(`/api/search/candidates?query=${encodeURIComponent(query)}`).then(handle),
  searchPinterest: (query) =>
    fetch(`/api/search/pinterest?query=${encodeURIComponent(query)}`).then(handle),

  getWeather: (city, startHour, endHour, dayOffset = 0) => {
    const params = new URLSearchParams({
      start_hour: String(startHour),
      end_hour: String(endHour),
      day_offset: String(dayOffset),
    });
    if (city) params.set('city', city);
    return fetch(`/api/weather?${params.toString()}`).then(handle);
  },

  pickOutfits: (payload) =>
    fetch('/api/outfits/pick', {
      method: 'POST',
      headers: JSON_HEADERS,
      body: JSON.stringify(payload),
    }).then(handle),
  saveOutfit: (payload) =>
    fetch('/api/outfits/save', {
      method: 'POST',
      headers: JSON_HEADERS,
      body: JSON.stringify(payload),
    }).then(handle),
  listOutfits: () => fetch('/api/outfits/history').then(handle),

  stealLook: (file) => {
    const fd = new FormData();
    fd.append('file', file);
    return fetch('/api/steal-look', { method: 'POST', body: fd }).then(handle);
  },
};
