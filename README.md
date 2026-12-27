# Atelier — Local Outfit Picker (V1)

A local-first outfit picker powered by **Ollama** (vision + styling), **Open-Meteo** hourly weather, **free zero-key image search** (`ddgs`), and an optional **SerpApi (Google Lens)** key.

## Features
- **Wardrobe Registration**: Upload a clothing photo + optional hint. Your local Ollama vision model extracts category, color/hex/undertone, fit, fabric, warmth, formality, and style tags, then searches closest online models so you can pick a reference or edit manually.
- **Laundry Status**: Mark pieces clean / in laundry so dirty clothes aren't recommended.
- **Outfit Picker**: Pick an anchor item (e.g., your brown jacket), style, mood, occasion, dress-up level, and outing time window (`leave at` → `return at`). Fetches hourly weather via Open-Meteo and builds 2–3 outfits with color palettes, layering tips, and **Pinterest outfit samples**.
- **Steal This Look**: Upload a Pinterest screenshot or street-style photo. Local AI breaks it down piece by piece and maps it to substitutes in your actual wardrobe (plus shows missing items).

## Quick Start
1. Make sure **Ollama** is running (`http://localhost:11434`).
2. Install Python dependencies (if missing):
   ```powershell
   pip install -r backend\requirements.txt
   ```
3. Run the app:
   ```powershell
   .\run.ps1
   ```
4. Open `http://127.0.0.1:8000` in your browser.
