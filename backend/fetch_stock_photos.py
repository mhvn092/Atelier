"""Fetch stock product cover photos for wardrobe items missing reference_image."""

from __future__ import annotations

import asyncio
import time
from typing import Any

from . import db, search


def _build_query(item: dict[str, Any]) -> str:
    name = (item.get("name") or "").strip()
    brand = (item.get("brand") or "").strip()
    cat = (item.get("category") or "").strip().lower()
    sub = (item.get("subcategory") or "").strip()
    color = (item.get("primary_color") or "").strip()

    if "various" in color.lower() or "various" in name.lower():
        return f"men {sub or name} flatlay product"

    base = f"{brand} {name}".strip() if brand and brand.lower() not in name.lower() else name
    if cat == "shoes":
        return f"{base} men shoe product photo"
    if cat == "accessory":
        return f"{base} men leather product photo"
    return f"men {base} product photo"


async def fetch_missing_stock_photos(limit: int | None = None, delay_s: float = 0.35) -> dict[str, int]:
    db.init_db()
    items = [i for i in db.list_items() if not (i.get("reference_image") or "").strip()]
    if limit is not None:
        items = items[:limit]

    updated = 0
    missed = 0
    for idx, item in enumerate(items, start=1):
        query = _build_query(item)
        res = await search.search_garment_candidates(query=query, max_results=4)
        results = res.get("results") or []
        if results:
            pick = results[0]
            img = pick.get("thumbnail_url") or pick.get("image_url") or ""
            url = pick.get("source_url") or pick.get("image_url") or ""
            title = pick.get("title") or ""
            if img:
                db.update_item(
                    item["id"],
                    {
                        "reference_image": img,
                        "reference_url": item.get("reference_url") or url,
                        "reference_title": item.get("reference_title") or title,
                    },
                )
                updated += 1
                print(f"[{idx}/{len(items)}] OK  #{item['id']} {item['name']} -> {img[:65]}", flush=True)
            else:
                missed += 1
                print(f"[{idx}/{len(items)}] MISS #{item['id']} {item['name']} (no image url)", flush=True)
        else:
            missed += 1
            print(f"[{idx}/{len(items)}] MISS #{item['id']} {item['name']} ({res.get('error', 'empty')})", flush=True)

        if delay_s > 0:
            time.sleep(delay_s)

    return {"updated": updated, "missed": missed, "total_checked": len(items)}


if __name__ == "__main__":
    stats = asyncio.run(fetch_missing_stock_photos())
    print(f"STOCK_FETCH_DONE: updated={stats['updated']}, missed={stats['missed']}, checked={stats['total_checked']}")
