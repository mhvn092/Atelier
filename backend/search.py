"""Image search helpers: free zero-key ddgs search, optional SerpApi Google Lens, and Pinterest inspo."""

from __future__ import annotations

import asyncio
from typing import Any
from urllib.parse import quote_plus

import httpx


def _ddgs_images(query: str, max_results: int = 8) -> list[dict[str, Any]]:
    """Run ddgs image search synchronously (called via asyncio.to_thread)."""
    try:
        from ddgs import DDGS
    except ImportError:
        from duckduckgo_search import DDGS  # type: ignore[no-redef]

    results: list[dict[str, Any]] = []
    with DDGS() as ddgs:
        # In ddgs 9.x, backend="duckduckgo" avoids auto-backend failures/empty results
        try:
            raw_iter = ddgs.images(query, max_results=max_results, backend="duckduckgo")
        except TypeError:
            raw_iter = ddgs.images(query, max_results=max_results)
        for r in raw_iter:
            img = r.get("image") or r.get("thumbnail")
            if not img:
                continue
            results.append(
                {
                    "title": r.get("title", ""),
                    "image_url": img,
                    "thumbnail_url": r.get("thumbnail") or img,
                    "source_url": r.get("url", ""),
                    "source": r.get("source", ""),
                }
            )
    return results


async def search_garment_candidates(
    query: str,
    max_results: int = 6,
    serpapi_key: str = "",
    public_image_url: str = "",
) -> dict[str, Any]:
    """Find candidate matching garments online.

    Uses SerpApi Google Lens if a key and public URL are provided; otherwise falls back
    to free zero-key web image search via ddgs.
    """
    if serpapi_key and public_image_url:
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.get(
                    "https://serpapi.com/search.json",
                    params={
                        "engine": "google_lens",
                        "url": public_image_url,
                        "api_key": serpapi_key,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
            matches = data.get("visual_matches") or []
            items = [
                {
                    "title": m.get("title", ""),
                    "image_url": m.get("thumbnail", ""),
                    "thumbnail_url": m.get("thumbnail", ""),
                    "source_url": m.get("link", ""),
                    "source": m.get("source", "Google Lens"),
                }
                for m in matches[:max_results]
                if m.get("thumbnail")
            ]
            if items:
                return {"provider": "serpapi_google_lens", "query": query, "results": items}
        except Exception:
            pass

    if not query.strip():
        return {"provider": "ddgs", "query": query, "results": []}

    clean_q = query.strip()
    candidates = [clean_q]
    words = clean_q.split()
    if len(words) > 4:
        candidates.append(" ".join(words[:4]))
    if len(words) > 3:
        candidates.append(" ".join(words[-3:]))

    last_err = ""
    for attempt_q in candidates:
        try:
            items = await asyncio.to_thread(_ddgs_images, attempt_q, max_results)
            if items:
                return {"provider": "ddgs", "query": attempt_q, "results": items}
        except Exception as exc:
            last_err = str(exc)

    out: dict[str, Any] = {"provider": "ddgs", "query": clean_q, "results": []}
    if last_err:
        out["error"] = last_err
    return out


async def search_pinterest_inspo(query: str, max_results: int = 8) -> dict[str, Any]:
    """Fetch Pinterest outfit sample images via search scoped to pinterest.com."""
    clean_q = query.strip()
    if not clean_q:
        return {"query": "", "deep_link": "https://www.pinterest.com/search/pins/?q=outfit", "results": []}

    deep_link = f"https://www.pinterest.com/search/pins/?q={quote_plus(clean_q)}"
    scoped_query = f"site:pinterest.com {clean_q} outfit"
    results: list[dict[str, Any]] = []
    error_msg = ""

    try:
        results = await asyncio.to_thread(_ddgs_images, scoped_query, max_results)
    except Exception as exc:
        error_msg = str(exc)

    # Fallback broader query if site-scoped returns nothing
    if not results:
        try:
            results = await asyncio.to_thread(_ddgs_images, f"{clean_q} street style outfit pinterest", max_results)
        except Exception as exc:
            if not error_msg:
                error_msg = str(exc)

    out: dict[str, Any] = {
        "query": clean_q,
        "deep_link": deep_link,
        "results": results,
    }
    if error_msg and not results:
        out["error"] = error_msg
    return out
