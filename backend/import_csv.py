"""Import items from wardrobe_catalog.csv into the local SQLite wardrobe DB."""

from __future__ import annotations

import csv
import sys
from pathlib import Path

from . import db
from .config import ROOT_DIR

COLOR_MAP: dict[str, tuple[str, str]] = {
    "white": ("#F5F4F0", "neutral"),
    "off-white": ("#EFECE4", "warm"),
    "cream": ("#F1E9D8", "warm"),
    "stone": ("#C9C2B6", "neutral"),
    "beige": ("#D4C3A8", "warm"),
    "tan": ("#BFA07A", "warm"),
    "khaki": ("#B3A07C", "warm"),
    "sand": ("#C8B59B", "warm"),
    "grey": ("#808285", "cool"),
    "gray": ("#808285", "cool"),
    "melange grey": ("#8F9296", "neutral"),
    "medium grey": ("#6E7175", "neutral"),
    "charcoal": ("#363636", "cool"),
    "black": ("#1B1B1B", "neutral"),
    "navy": ("#1F2A44", "cool"),
    "light blue": ("#9BB7D4", "cool"),
    "denim": ("#3B526E", "cool"),
    "light denim": ("#7C98B6", "cool"),
    "sage": ("#8D968A", "cool"),
    "olive": ("#555B3D", "warm"),
    "olive green": ("#4E5739", "warm"),
    "green": ("#3D5A45", "warm"),
    "sepia": ("#6E5A44", "warm"),
    "brown": ("#6F4A2F", "warm"),
    "dark brown": ("#472E1E", "warm"),
    "espresso": ("#3C281E", "warm"),
    "dark chocolate": ("#3B231A", "warm"),
    "burgundy": ("#5E2129", "warm"),
}

CAT_MAP = {
    "tops": "top",
    "bottoms": "bottom",
    "outerwear": "outerwear",
    "shoes": "shoes",
    "accessories": "accessory",
    "sets": "top",
}


def _color_meta(color_text: str) -> tuple[str, str]:
    low = color_text.lower()
    # Try longest key match first
    for key in sorted(COLOR_MAP.keys(), key=len, reverse=True):
        if key in low:
            return COLOR_MAP[key]
    return ("#888888", "neutral")


def _infer_fit(details: str) -> str:
    low = details.lower()
    if "boxy" in low:
        return "boxy"
    if "oversized" in low:
        return "oversized"
    if "relaxed" in low:
        return "relaxed"
    if "fitted" in low or "slim" in low:
        return "slim"
    return "regular"


def _infer_fabric(item: str, details: str) -> str:
    blob = f"{item} {details}".lower()
    for fab in ("suede", "leather", "denim", "linen", "oxford", "wool", "cotton", "heavyweight", "knit"):
        if fab in blob:
            return fab if fab != "heavyweight" else "heavyweight cotton"
    return ""


def _infer_warmth_formality(cat: str, item: str, details: str) -> tuple[int, int]:
    blob = f"{item} {details}".lower()
    warmth = 3
    formality = 3

    if cat == "outerwear":
        warmth = 5 if "puffer" in blob or "winter" in blob else 4
        formality = 3 if "suede" in blob else 2
    elif cat == "shoes":
        warmth = 3
        if "loafer" in blob:
            formality = 4
        elif "boot" in blob:
            formality = 3
        elif "sneaker" in blob or "campus" in blob:
            formality = 2
        else:
            formality = 3
    elif cat == "bottom":
        warmth = 3
        if "pleated" in blob:
            formality = 4
        elif "jogger" in blob:
            formality = 1
        elif "jeans" in blob:
            formality = 2
        else:
            formality = 3
    elif cat == "accessory":
        warmth = 1
        formality = 3
    else:  # top
        if "dress shirt" in blob:
            warmth, formality = 2, 5
        elif "oxford" in blob or "knitted polo" in blob:
            warmth, formality = 2, 4
        elif "sweater" in blob or "knit" in blob or "half-zip" in blob or "crewneck" in blob:
            warmth, formality = 4, 3
        elif "hoodie" in blob:
            warmth, formality = 4, 1
        elif "overshirt" in blob:
            warmth, formality = 3, 3
        elif "linen" in blob or "short sleeve" in blob:
            warmth, formality = 1, 3
        elif "t-shirt" in blob or "graphic" in blob:
            warmth, formality = 2, 2
        elif "polo" in blob:
            warmth, formality = 2, 3
        else:
            warmth, formality = 2, 3

    return warmth, formality


def import_csv(csv_path: Path) -> dict[str, int]:
    db.init_db()
    existing_names = {i["name"].strip().lower() for i in db.list_items()}
    added = 0
    skipped = 0

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_cat = (row.get("category") or "").strip().lower()
            raw_item = (row.get("item") or "").strip()
            raw_color = (row.get("color") or "").strip()
            raw_details = (row.get("style/material/details") or "").strip()
            confidence = (row.get("ownership confidence") or "").strip()
            notes = (row.get("notes") or "").strip()

            if not raw_item:
                continue

            cat = CAT_MAP.get(raw_cat, "top")
            if raw_color and raw_color.lower() not in {"various"}:
                name = f"{raw_color} {raw_item}"
            else:
                name = raw_item

            if name.strip().lower() in existing_names:
                skipped += 1
                continue

            color_hex, undertone = _color_meta(raw_color)
            fit = _infer_fit(raw_details)
            fabric = _infer_fabric(raw_item, raw_details)
            warmth, formality = _infer_warmth_formality(cat, raw_item, raw_details)

            weather_tags = ["mild"]
            if warmth >= 4:
                weather_tags = ["cold", "mild"]
            elif warmth <= 2:
                weather_tags = ["sunny", "mild", "breathable"]
            if "puffer" in raw_item.lower() or "winter" in raw_details.lower():
                weather_tags = ["cold", "windy"]

            style_tags = ["casual"]
            if formality >= 4:
                style_tags = ["smart casual", "old money", "minimalist"]
            elif "denim" in f"{raw_item} {raw_details}".lower() or "detroit" in raw_details.lower() or "utility" in raw_details.lower():
                style_tags = ["workwear", "casual", "streetwear"]
            elif "suede" in raw_details.lower() or "pleated" in raw_item.lower():
                style_tags = ["smart casual", "minimalist", "daniel simmons"]
            elif "heavyweight" in raw_details.lower() or "boxy" in raw_details.lower():
                style_tags = ["minimalist", "streetwear", "daniel simmons"]

            combined_notes_parts = []
            if confidence:
                combined_notes_parts.append(f"[{confidence}]")
            if raw_details and raw_details.lower() != "details unspecified":
                combined_notes_parts.append(raw_details)
            if notes:
                combined_notes_parts.append(notes)

            db.create_item(
                {
                    "name": name,
                    "category": cat,
                    "subcategory": raw_item.lower(),
                    "primary_color": raw_color.lower(),
                    "color_hex": color_hex,
                    "undertone": undertone,
                    "fit": fit,
                    "fabric": fabric,
                    "pattern": "plaid" if "plaid" in raw_item.lower() else ("graphic" if "graphic" in raw_item.lower() else "solid"),
                    "warmth": warmth,
                    "formality": formality,
                    "weather_tags": weather_tags,
                    "style_tags": style_tags,
                    "brand": "Adidas" if "adidas" in raw_details.lower() else "",
                    "notes": " · ".join(combined_notes_parts),
                    "status": "clean",
                }
            )
            existing_names.add(name.strip().lower())
            added += 1

    return {"added": added, "skipped": skipped, "total": len(db.list_items())}


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT_DIR / "wardrobe_catalog.csv"
    stats = import_csv(target)
    print(f"IMPORT_DONE: added={stats['added']}, skipped={stats['skipped']}, total={stats['total']}")
