"""Local Ollama client for vision auto-tagging, outfit styling, and Steal This Look."""

from __future__ import annotations

import base64
import io
import json
import re
from pathlib import Path
from typing import Any

import httpx
from PIL import Image, ImageOps

from . import style_refs


def _encode_image(image_path: Path, max_side: int = 1024) -> str:
    """Resize large images in memory before base64 encoding for faster local VLM inference."""
    try:
        with Image.open(image_path) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")
            img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=85)
            return base64.b64encode(buf.getvalue()).decode("utf-8")
    except Exception:
        return base64.b64encode(image_path.read_bytes()).decode("utf-8")


def _extract_json(text: str) -> Any:
    """Robustly pull a JSON object or array out of an LLM response."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", text)
    if match:
        return json.loads(match.group(1))
    raise ValueError(f"Could not parse JSON from model output: {text[:300]}")


async def check_ollama(ollama_url: str, model: str) -> dict[str, Any]:
    url = ollama_url.rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{url}/api/tags")
            resp.raise_for_status()
            models = [m.get("name", "") for m in resp.json().get("models", [])]
        return {
            "online": True,
            "models": models,
            "active_model": model,
            "model_available": model in models,
        }
    except Exception as exc:
        return {
            "online": False,
            "models": [],
            "active_model": model,
            "model_available": False,
            "error": str(exc),
        }


async def _chat(
    ollama_url: str,
    model: str,
    prompt: str,
    image_path: Path | None = None,
    system: str = "",
) -> str:
    url = f"{ollama_url.rstrip('/')}/api/chat"
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    user_msg: dict[str, Any] = {"role": "user", "content": prompt}
    if image_path is not None and image_path.exists():
        user_msg["images"] = [_encode_image(image_path)]
    messages.append(user_msg)

    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.4},
    }
    async with httpx.AsyncClient(timeout=180.0) as client:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return data.get("message", {}).get("content", "")


async def analyze_garment_image(
    ollama_url: str,
    model: str,
    image_path: Path,
    hint: str = "",
) -> dict[str, Any]:
    hint_line = f"\nUser hint about this item: {hint}" if hint.strip() else ""
    prompt = f"""Analyze this clothing/accessory photo carefully and return ONLY a JSON object.
If a person is wearing multiple layers (e.g., jacket over a t-shirt and trousers), focus on the MAIN hero piece — usually the OUTERMOST garment (jacket/coat/overshirt) unless the user hint specifies another piece.
Pay close attention to garment construction:
- Distinguish visible **contrast stitching / seam lines** on solid denim/canvas/leather jackets from a printed "grid" or "plaid" pattern.
- Look for jacket cues: metal snaps/buttons, flap chest pockets, boxy waist hem, heavy fabric worn open over a tee = outerwear (trucker/chore/denim jacket), NOT a shirt.
- Prefer concise, accurate web search terms like "men black denim trucker jacket white contrast stitch".

Return JSON with these exact keys:
{{
  "name": "concise descriptive name (e.g. Black Contrast-Stitch Denim Trucker Jacket)",
  "category": "one of: outerwear, top, bottom, shoes, accessory, fullbody",
  "subcategory": "specific type (e.g. denim trucker jacket, leather jacket, crewneck sweater, pleated trousers, loafers)",
  "primary_color": "color name (e.g. black, dark indigo, cognac brown)",
  "secondary_color": "optional accent color (e.g. white stitching) or empty string",
  "color_hex": "approximate hex code like #1A1D24",
  "undertone": "one of: warm, cool, neutral",
  "fit": "one of: slim, regular, relaxed, boxy, oversized, tailored",
  "fabric": "likely material (e.g. denim, suede, cotton twill, wool, leather)",
  "pattern": "one of: solid, striped, plaid, floral, graphic, textured, patterned",
  "warmth": integer 1 to 5 (1=very airy/summer, 5=heavy winter),
  "formality": integer 1 to 5 (1=loungewear/gym, 3=smart casual, 5=formal),
  "weather_tags": array of applicable strings from ["sunny", "mild", "cold", "windy", "rain-safe", "breathable"],
  "style_tags": array of 2-4 style tags like ["casual", "smart casual", "streetwear", "minimalist", "old money", "workwear", "vintage"],
  "brand": "visible brand if any, else empty string",
  "notes": "short styling/fit observation",
  "search_query": "best concise web image search query (4-7 words) to find this exact or very similar product model online"
}}{hint_line}"""

    raw = await _chat(ollama_url, model, prompt, image_path=image_path)
    parsed = _extract_json(raw)
    if not isinstance(parsed, dict):
        raise ValueError("Model did not return a JSON object for garment analysis.")
    return parsed


async def generate_outfits(
    ollama_url: str,
    model: str,
    wardrobe: list[dict[str, Any]],
    anchor_item: dict[str, Any] | None,
    style: str,
    mood: str,
    occasion: str,
    dress_level: int,
    weather: dict[str, Any],
    extra_notes: str = "",
) -> dict[str, Any]:
    compact_items = [
        {
            "id": i["id"],
            "name": i["name"],
            "category": i["category"],
            "subcategory": i.get("subcategory", ""),
            "color": i.get("primary_color", ""),
            "undertone": i.get("undertone", "neutral"),
            "fit": i.get("fit", "regular"),
            "fabric": i.get("fabric", ""),
            "warmth": i.get("warmth", 3),
            "formality": i.get("formality", 3),
            "weather_tags": i.get("weather_tags", []),
            "style_tags": i.get("style_tags", []),
            "notes": i.get("notes", ""),
        }
        for i in wardrobe
    ]

    anchor_block = (
        f"MUST INCLUDE anchor item ID {anchor_item['id']} ({anchor_item['name']}, {anchor_item.get('primary_color', '')}, {anchor_item.get('fit', '')} fit)."
        if anchor_item
        else "No required anchor item; build balanced outfits freely from the wardrobe."
    )
    anchor_color = anchor_item.get("primary_color", "") if anchor_item else ""
    ref_block = style_refs.build_stylist_reference_block(style, anchor_color)

    prompt = f"""You are a sharp personal stylist. Build 2 to 3 complete outfit combinations strictly using item IDs from the user's wardrobe below.

Context:
- Anchor item: {anchor_block}
- Desired style: {style}
- Mood / vibe: {mood}
- Occasion / destination: {occasion}
- Dress-up level: {dress_level}/5 (1=very relaxed, 5=fully dressed up)
- Weather window: {weather.get('summary', 'Mild weather')}
- Extra user notes: {extra_notes or 'None'}

{ref_block}

Wardrobe items (JSON):
{json.dumps(compact_items, ensure_ascii=False)}

Rules:
- Only use valid IDs from the wardrobe list above.
- Consider color harmony (undertones, contrast, neutral balance), proportion/fit balance, layering for temperature swings, and rain/wind suitability.
- If the wardrobe is small and lacks a category (like shoes or outerwear), still build the best combo with what exists and mention the missing piece in "missing_suggestions".
- Return ONLY a JSON object with this exact shape:
{{
  "outfits": [
    {{
      "title": "short catchy outfit name",
      "item_ids": [1, 2, 3],
      "why_it_works": "2-3 concise sentences explaining color harmony, fit/proportion, mood, and weather readiness",
      "layering_tip": "how to adapt from departure to return",
      "color_palette": ["#hex1", "#hex2", "#hex3"],
      "pinterest_query": "clean 4-7 word search query for matching outfit inspo photos on Pinterest"
    }}
  ],
  "wardrobe_gap": "1 optional item to buy that would unlock better combos for this context"
}}"""

    raw = await _chat(ollama_url, model, prompt)
    parsed = _extract_json(raw)
    if not isinstance(parsed, dict) or "outfits" not in parsed:
        raise ValueError("Model returned invalid outfit JSON.")
    return parsed


async def steal_this_look(
    ollama_url: str,
    model: str,
    image_path: Path,
    wardrobe: list[dict[str, Any]],
) -> dict[str, Any]:
    compact_items = [
        {
            "id": i["id"],
            "name": i["name"],
            "category": i["category"],
            "subcategory": i.get("subcategory", ""),
            "color": i.get("primary_color", ""),
            "fit": i.get("fit", "regular"),
            "fabric": i.get("fabric", ""),
            "style_tags": i.get("style_tags", []),
        }
        for i in wardrobe
    ]

    prompt = f"""Break down the outfit shown in this inspiration photo piece by piece, then match each piece to the closest item ID in the user's wardrobe (if a reasonably close substitute exists).

User's wardrobe (JSON):
{json.dumps(compact_items, ensure_ascii=False)}

Return ONLY a JSON object with this exact shape:
{{
  "vibe_summary": "1-2 sentences describing the style, silhouette, and color story of the reference outfit",
  "pieces": [
    {{
      "slot": "outerwear | top | bottom | shoes | accessory",
      "detected_item": "description of the piece in the photo",
      "color": "color name",
      "fit": "silhouette/fit",
      "matched_item_id": integer ID from wardrobe or null if missing,
      "match_reason": "why this closet item substitutes well, or what is missing"
    }}
  ],
  "missing_items": ["list of any key pieces the user doesn't own to complete this look"],
  "pinterest_query": "short query for similar outfits on Pinterest"
}}"""

    raw = await _chat(ollama_url, model, prompt, image_path=image_path)
    parsed = _extract_json(raw)
    if not isinstance(parsed, dict):
        raise ValueError("Model did not return a JSON object for Steal This Look.")
    return parsed
