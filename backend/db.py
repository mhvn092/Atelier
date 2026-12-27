"""SQLite persistence for wardrobe items, saved outfits, and app settings."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from .config import DB_PATH, DEFAULT_SETTINGS


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                primary_color TEXT DEFAULT '',
                secondary_color TEXT DEFAULT '',
                color_hex TEXT DEFAULT '#888888',
                undertone TEXT DEFAULT 'neutral',
                fit TEXT DEFAULT 'regular',
                fabric TEXT DEFAULT '',
                pattern TEXT DEFAULT 'solid',
                warmth INTEGER DEFAULT 3,
                formality INTEGER DEFAULT 3,
                weather_tags TEXT DEFAULT '[]',
                style_tags TEXT DEFAULT '[]',
                brand TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                status TEXT DEFAULT 'clean',
                image_path TEXT DEFAULT '',
                reference_url TEXT DEFAULT '',
                reference_title TEXT DEFAULT '',
                reference_image TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
            """
        )
        # Lightweight migration for existing databases
        cols = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(items)").fetchall()
        }
        if "reference_image" not in cols:
            conn.execute("ALTER TABLE items ADD COLUMN reference_image TEXT DEFAULT ''")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS outfits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                item_ids TEXT NOT NULL,
                style TEXT DEFAULT '',
                mood TEXT DEFAULT '',
                occasion TEXT DEFAULT '',
                weather_summary TEXT DEFAULT '',
                reasoning TEXT DEFAULT '',
                liked INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        for k, v in DEFAULT_SETTINGS.items():
            conn.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                (k, v),
            )
        conn.commit()


def get_settings() -> dict[str, str]:
    with _connect() as conn:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
    merged = dict(DEFAULT_SETTINGS)
    for row in rows:
        merged[row["key"]] = row["value"]
    return merged


def update_settings(updates: dict[str, str]) -> dict[str, str]:
    with _connect() as conn:
        for k, v in updates.items():
            if k in DEFAULT_SETTINGS:
                conn.execute(
                    "INSERT INTO settings (key, value) VALUES (?, ?) "
                    "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (k, str(v).strip()),
                )
        conn.commit()
    return get_settings()


def _row_to_item(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    for field in ("weather_tags", "style_tags"):
        try:
            d[field] = json.loads(d[field] or "[]")
        except Exception:
            d[field] = []
    return d


def list_items(category: str | None = None, status: str | None = None) -> list[dict[str, Any]]:
    query = "SELECT * FROM items"
    clauses = []
    params: list[Any] = []
    if category:
        clauses.append("category = ?")
        params.append(category)
    if status:
        clauses.append("status = ?")
        params.append(status)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY id DESC"
    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_item(r) for r in rows]


def get_item(item_id: int) -> dict[str, Any] | None:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    return _row_to_item(row) if row else None


def create_item(data: dict[str, Any]) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO items (
                name, category, subcategory, primary_color, secondary_color,
                color_hex, undertone, fit, fabric, pattern, warmth, formality,
                weather_tags, style_tags, brand, notes, status, image_path,
                reference_url, reference_title, reference_image, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.get("name", "Untitled item"),
                data.get("category", "top"),
                data.get("subcategory", ""),
                data.get("primary_color", ""),
                data.get("secondary_color", ""),
                data.get("color_hex", "#888888"),
                data.get("undertone", "neutral"),
                data.get("fit", "regular"),
                data.get("fabric", ""),
                data.get("pattern", "solid"),
                int(data.get("warmth", 3)),
                int(data.get("formality", 3)),
                json.dumps(data.get("weather_tags", [])),
                json.dumps(data.get("style_tags", [])),
                data.get("brand", ""),
                data.get("notes", ""),
                data.get("status", "clean"),
                data.get("image_path", ""),
                data.get("reference_url", ""),
                data.get("reference_title", ""),
                data.get("reference_image", ""),
                now,
            ),
        )
        conn.commit()
        item_id = cur.lastrowid
    return get_item(item_id)  # type: ignore[return-value]


def update_item(item_id: int, data: dict[str, Any]) -> dict[str, Any] | None:
    allowed = {
        "name",
        "category",
        "subcategory",
        "primary_color",
        "secondary_color",
        "color_hex",
        "undertone",
        "fit",
        "fabric",
        "pattern",
        "warmth",
        "formality",
        "weather_tags",
        "style_tags",
        "brand",
        "notes",
        "status",
        "image_path",
        "reference_url",
        "reference_title",
        "reference_image",
    }
    sets = []
    params: list[Any] = []
    for k, v in data.items():
        if k not in allowed:
            continue
        if k in ("weather_tags", "style_tags"):
            v = json.dumps(v if isinstance(v, list) else [])
        elif k in ("warmth", "formality"):
            v = int(v)
        sets.append(f"{k} = ?")
        params.append(v)
    if not sets:
        return get_item(item_id)
    params.append(item_id)
    with _connect() as conn:
        conn.execute(f"UPDATE items SET {', '.join(sets)} WHERE id = ?", params)
        conn.commit()
    return get_item(item_id)


def delete_item(item_id: int) -> bool:
    with _connect() as conn:
        cur = conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        conn.commit()
        return cur.rowcount > 0


def save_outfit(data: dict[str, Any]) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO outfits (
                title, item_ids, style, mood, occasion,
                weather_summary, reasoning, liked, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.get("title", "Saved Outfit"),
                json.dumps(data.get("item_ids", [])),
                data.get("style", ""),
                data.get("mood", ""),
                data.get("occasion", ""),
                data.get("weather_summary", ""),
                data.get("reasoning", ""),
                int(data.get("liked", 1)),
                now,
            ),
        )
        conn.commit()
        oid = cur.lastrowid
        row = conn.execute("SELECT * FROM outfits WHERE id = ?", (oid,)).fetchone()
    d = dict(row)
    d["item_ids"] = json.loads(d["item_ids"])
    return d


def list_outfits() -> list[dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM outfits ORDER BY id DESC LIMIT 50").fetchall()
    out = []
    for r in rows:
        d = dict(r)
        try:
            d["item_ids"] = json.loads(d["item_ids"])
        except Exception:
            d["item_ids"] = []
        out.append(d)
    return out
