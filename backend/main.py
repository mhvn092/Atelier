"""FastAPI backend for the local-first Outfit Picker."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import db, ollama_client, search, style_refs, weather
from .config import ROOT_DIR, UPLOADS_DIR

db.init_db()

app = FastAPI(title="Outfit Picker Local API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")


def _save_upload(upload: UploadFile) -> tuple[str, Path]:
    ext = Path(upload.filename or "photo.jpg").suffix.lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        ext = ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    dest = UPLOADS_DIR / filename
    content = upload.file.read()
    dest.write_bytes(content)
    return filename, dest


# ---------- Health & Settings ----------


@app.get("/api/health")
async def health() -> dict[str, Any]:
    settings = db.get_settings()
    ollama_status = await ollama_client.check_ollama(
        settings["ollama_url"], settings["ollama_model"]
    )
    return {
        "status": "ok",
        "ollama": ollama_status,
        "item_count": len(db.list_items()),
    }


@app.get("/api/settings")
def get_settings() -> dict[str, str]:
    return db.get_settings()


class SettingsUpdate(BaseModel):
    ollama_url: str | None = None
    ollama_model: str | None = None
    serpapi_key: str | None = None
    default_city: str | None = None


@app.put("/api/settings")
def put_settings(body: SettingsUpdate) -> dict[str, str]:
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    return db.update_settings(updates)


# ---------- Wardrobe CRUD ----------


@app.get("/api/items")
def list_items(category: str | None = None, status: str | None = None) -> list[dict[str, Any]]:
    return db.list_items(category=category, status=status)


@app.post("/api/items")
def create_item(item: dict[str, Any]) -> dict[str, Any]:
    return db.create_item(item)


@app.put("/api/items/{item_id}")
def update_item(item_id: int, item: dict[str, Any]) -> dict[str, Any]:
    updated = db.update_item(item_id, item)
    if not updated:
        raise HTTPException(status_code=404, detail="Item not found")
    return updated


@app.delete("/api/items/{item_id}")
def delete_item(item_id: int) -> dict[str, bool]:
    existing = db.get_item(item_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete_item(item_id)
    img = existing.get("image_path")
    if img:
        fname = Path(img).name
        p = UPLOADS_DIR / fname
        if p.exists():
            try:
                p.unlink()
            except OSError:
                pass
    return {"deleted": True}


@app.post("/api/items/{item_id}/photo")
async def upload_item_photo(
    item_id: int,
    file: UploadFile = File(...),
) -> dict[str, Any]:
    existing = db.get_item(item_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Item not found")
    filename, _ = _save_upload(file)
    old_img = existing.get("image_path")
    if old_img:
        old_path = UPLOADS_DIR / Path(old_img).name
        if old_path.exists():
            try:
                old_path.unlink()
            except OSError:
                pass
    updated = db.update_item(item_id, {"image_path": f"/uploads/{filename}"})
    return updated  # type: ignore[return-value]


# ---------- Upload + AI Vision Auto-Tag ----------


@app.post("/api/items/analyze")
async def analyze_item(
    file: UploadFile = File(...),
    hint: str = Form(""),
) -> dict[str, Any]:
    filename, dest = _save_upload(file)
    settings = db.get_settings()
    analysis: dict[str, Any] = {}
    ai_error = ""
    try:
        analysis = await ollama_client.analyze_garment_image(
            settings["ollama_url"], settings["ollama_model"], dest, hint=hint
        )
    except Exception as exc:
        ai_error = str(exc)
        analysis = {
            "name": hint.strip() or "New Garment",
            "category": "top",
            "subcategory": "",
            "primary_color": "",
            "secondary_color": "",
            "color_hex": "#7B4B2A",
            "undertone": "neutral",
            "fit": "regular",
            "fabric": "",
            "pattern": "solid",
            "warmth": 3,
            "formality": 3,
            "weather_tags": ["mild"],
            "style_tags": ["casual"],
            "brand": "",
            "notes": "",
            "search_query": hint.strip(),
        }

    search_q = (analysis.get("search_query") or hint or analysis.get("name") or "").strip()
    candidates = await search.search_garment_candidates(
        query=search_q,
        max_results=6,
        serpapi_key=settings.get("serpapi_key", ""),
    )

    return {
        "image_path": f"/uploads/{filename}",
        "analysis": analysis,
        "candidates": candidates,
        "ai_error": ai_error,
    }


@app.get("/api/search/candidates")
async def search_candidates(query: str, max_results: int = 6) -> dict[str, Any]:
    settings = db.get_settings()
    return await search.search_garment_candidates(
        query=query,
        max_results=max_results,
        serpapi_key=settings.get("serpapi_key", ""),
    )


@app.get("/api/search/pinterest")
async def pinterest_search(query: str, max_results: int = 8) -> dict[str, Any]:
    return await search.search_pinterest_inspo(query=query, max_results=max_results)


@app.get("/api/references")
def get_style_references() -> dict[str, Any]:
    return style_refs.list_all_references()


# ---------- Weather ----------


@app.get("/api/weather")
async def weather_lookup(
    city: str | None = None,
    start_hour: int = 8,
    end_hour: int = 20,
    day_offset: int = 0,
) -> dict[str, Any]:
    target_city = city or db.get_settings().get("default_city", "London")
    return await weather.get_weather_window(
        city=target_city,
        start_hour=start_hour,
        end_hour=end_hour,
        day_offset=day_offset,
    )


# ---------- Outfit Picker ----------


class PickRequest(BaseModel):
    anchor_item_id: int | None = None
    style: str = "Smart Casual"
    mood: str = "Confident"
    occasion: str = "Work / City"
    dress_level: int = Field(default=3, ge=1, le=5)
    city: str = ""
    start_hour: int = Field(default=8, ge=0, le=23)
    end_hour: int = Field(default=20, ge=0, le=23)
    day_offset: int = Field(default=0, ge=0, le=5)
    extra_notes: str = ""
    include_laundry: bool = False


@app.post("/api/outfits/pick")
async def pick_outfits(req: PickRequest) -> dict[str, Any]:
    settings = db.get_settings()
    all_items = db.list_items()
    if req.include_laundry:
        eligible = all_items
    else:
        eligible = [i for i in all_items if i.get("status", "clean") == "clean"]

    if not eligible:
        raise HTTPException(
            status_code=400,
            detail="Your wardrobe has no clean items yet. Add a few items first!",
        )

    anchor_item = db.get_item(req.anchor_item_id) if req.anchor_item_id else None
    if anchor_item and all(i["id"] != anchor_item["id"] for i in eligible):
        eligible.insert(0, anchor_item)

    target_city = req.city.strip() or settings.get("default_city", "London")
    weather_info = await weather.get_weather_window(
        city=target_city,
        start_hour=req.start_hour,
        end_hour=req.end_hour,
        day_offset=req.day_offset,
    )

    result = await ollama_client.generate_outfits(
        ollama_url=settings["ollama_url"],
        model=settings["ollama_model"],
        wardrobe=eligible,
        anchor_item=anchor_item,
        style=req.style,
        mood=req.mood,
        occasion=req.occasion,
        dress_level=req.dress_level,
        weather=weather_info,
        extra_notes=req.extra_notes,
    )

    item_map = {i["id"]: i for i in all_items}
    enriched_outfits = []
    for o in result.get("outfits", []):
        ids = [int(x) for x in o.get("item_ids", []) if int(x) in item_map]
        if anchor_item and anchor_item["id"] not in ids:
            ids.insert(0, anchor_item["id"])
        p_query = o.get("pinterest_query") or f"{req.style} {anchor_item['name'] if anchor_item else ''} outfit".strip()
        inspo = await search.search_pinterest_inspo(p_query, max_results=6)
        enriched_outfits.append(
            {
                "title": o.get("title", "Outfit Combo"),
                "item_ids": ids,
                "items": [item_map[i] for i in ids],
                "why_it_works": o.get("why_it_works", ""),
                "layering_tip": o.get("layering_tip", ""),
                "color_palette": o.get("color_palette", []),
                "pinterest_query": p_query,
                "pinterest_inspo": inspo,
            }
        )

    return {
        "weather": weather_info,
        "outfits": enriched_outfits,
        "wardrobe_gap": result.get("wardrobe_gap", ""),
    }


@app.post("/api/outfits/save")
def save_outfit(body: dict[str, Any]) -> dict[str, Any]:
    return db.save_outfit(body)


@app.get("/api/outfits/history")
def outfit_history() -> list[dict[str, Any]]:
    return db.list_outfits()


# ---------- Steal This Look ----------


@app.post("/api/steal-look")
async def steal_look(file: UploadFile = File(...)) -> dict[str, Any]:
    filename, dest = _save_upload(file)
    settings = db.get_settings()
    wardrobe = db.list_items()
    if not wardrobe:
        raise HTTPException(
            status_code=400,
            detail="Add some items to your wardrobe first so I can match the look.",
        )

    result = await ollama_client.steal_this_look(
        ollama_url=settings["ollama_url"],
        model=settings["ollama_model"],
        image_path=dest,
        wardrobe=wardrobe,
    )

    item_map = {i["id"]: i for i in wardrobe}
    for piece in result.get("pieces", []):
        mid = piece.get("matched_item_id")
        if mid is not None and int(mid) in item_map:
            piece["matched_item"] = item_map[int(mid)]
        else:
            piece["matched_item"] = None

    p_query = result.get("pinterest_query", "")
    inspo = await search.search_pinterest_inspo(p_query, max_results=6) if p_query else None

    return {
        "reference_image": f"/uploads/{filename}",
        "vibe_summary": result.get("vibe_summary", ""),
        "pieces": result.get("pieces", []),
        "missing_items": result.get("missing_items", []),
        "pinterest_inspo": inspo,
    }


# ---------- Serve built frontend if present ----------

FRONTEND_DIST = ROOT_DIR / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str) -> FileResponse:
        candidate = FRONTEND_DIST / full_path
        if full_path and candidate.exists() and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(FRONTEND_DIST / "index.html"))
