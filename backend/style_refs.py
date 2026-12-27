"""Curated style, aesthetic, creator/blogger archetype, and Sanzo Wada-inspired color references.

Used to ground local LLM outfit suggestions in real-world color harmony, proportion rules,
and recognizable style blueprints instead of generic fashion advice.
"""

from __future__ import annotations

from typing import Any

# Inspired by Sanzo Wada's "A Dictionary of Color Combinations" (Vol. 1 & 2)
# Representative hex palettes paired with garment-friendly color names.
WADA_PALETTES: list[dict[str, Any]] = [
    {
        "id": "wada_cognac_ivory",
        "name": "Cognac & Raw Ivory",
        "source": "Sanzo Wada inspired — Warm Earth",
        "colors": ["cognac brown", "cream", "warm charcoal"],
        "hex": ["#7B4B2A", "#F1E9D8", "#3B3936"],
        "best_for": ["brown", "tan", "camel", "suede", "leather"],
        "vibe": "Rich, effortless warmth with crisp light contrast.",
    },
    {
        "id": "wada_olive_oat",
        "name": "Olive & Oatmeal",
        "source": "Sanzo Wada inspired — Botanical Neutral",
        "colors": ["olive green", "oatmeal", "espresso brown"],
        "hex": ["#555B3D", "#DDD2BE", "#3D2B1F"],
        "best_for": ["olive", "green", "brown", "khaki", "beige"],
        "vibe": "Grounded utility palette with soft texture balance.",
    },
    {
        "id": "wada_navy_ochre",
        "name": "Deep Indigo & Ochre",
        "source": "Sanzo Wada inspired — Heritage Contrast",
        "colors": ["navy", "warm brown", "off-white"],
        "hex": ["#1F2A44", "#8C5832", "#EFECE4"],
        "best_for": ["navy", "indigo", "denim", "blue", "brown"],
        "vibe": "Classic complementary pairing (warm brown vs. cool indigo).",
    },
    {
        "id": "wada_espresso_sage",
        "name": "Espresso & Muted Sage",
        "source": "Sanzo Wada inspired — Quiet Luxury",
        "colors": ["espresso", "sage grey", "stone"],
        "hex": ["#3C281E", "#8D968A", "#C9C2B6"],
        "best_for": ["brown", "espresso", "grey", "sage", "stone"],
        "vibe": "Understated tonal harmony for minimalist & smart casual looks.",
    },
    {
        "id": "wada_charcoal_ecru",
        "name": "Charcoal, Ecru & Ink",
        "source": "Sanzo Wada inspired — Architectural Monochrome",
        "colors": ["charcoal", "ecru", "black"],
        "hex": ["#363636", "#EAE4D3", "#161616"],
        "best_for": ["black", "grey", "charcoal", "white", "ecru"],
        "vibe": "Sharp, gallery-ready monochrome with soft off-white lift.",
    },
    {
        "id": "wada_camel_burgundy",
        "name": "Camel & Oxblood",
        "source": "Sanzo Wada inspired — Autumn Tailoring",
        "colors": ["camel", "burgundy", "dark slate"],
        "hex": ["#B0895A", "#5E2129", "#2F353B"],
        "best_for": ["camel", "burgundy", "maroon", "brown", "tan"],
        "vibe": "Elevated evening warmth with tailored depth.",
    },
    {
        "id": "wada_sand_slate",
        "name": "Warm Sand & Slate Blue",
        "source": "Sanzo Wada inspired — Coastal Smart Casual",
        "colors": ["sand", "slate blue", "dark brown"],
        "hex": ["#C8B59B", "#4F6478", "#4A3525"],
        "best_for": ["beige", "sand", "light blue", "slate", "blue"],
        "vibe": "Relaxed daytime brightness anchored by brown leather.",
    },
    {
        "id": "wada_forest_cream",
        "name": "Forest & Cream",
        "source": "Sanzo Wada inspired — Ivy Heritage",
        "colors": ["forest green", "cream", "walnut brown"],
        "hex": ["#264234", "#F2ECDE", "#5C3D28"],
        "best_for": ["green", "forest", "cream", "brown"],
        "vibe": "Classic Ivy/prep richness that looks intentional in any season.",
    },
]

# Style, aesthetic, and recognizable creator/blogger archetypes
STYLE_REFERENCES: dict[str, dict[str, Any]] = {
    "Smart Casual": {
        "references": "Permanent Style, Derek Guy (@dieworkwear), Alan Flusser",
        "silhouette": "Structured or relaxed jacket paired with straight/tapered trousers or clean dark denim; breathable knit or Oxford base.",
        "color_strategy": "60% neutral base (trousers/coat), 30% mid-tone knit/shirt, 10% warm leather/metal accent.",
        "key_rules": [
            "Balance textures (e.g., suede or wool over crisp cotton or smooth merino).",
            "Match leather tones (shoes and belt) when tucked in.",
            "Avoid overly loud graphics; let fabric drape and fit carry the outfit.",
        ],
    },
    "Minimalist": {
        "references": "Daniel Simmons, Tim Dessaint, COS / Lemaire lookbooks",
        "silhouette": "Clean architectural lines: cropped/boxy outerwear + relaxed straight or lightly pleated trousers + substantial minimal footwear.",
        "color_strategy": "Tonal neutrals (black, charcoal, ecru, espresso, taupe, warm stone) with max 2–3 colors.",
        "key_rules": [
            "Apply the Rule of Thirds: cropped jacket/tucked top creates longer leg lines.",
            "Keep branding invisible; rely on silhouette, fabric weight, and clean hem breaks.",
            "Use subtle tonal contrast (e.g., espresso jacket + ecru tee + charcoal trousers).",
        ],
    },
    "Daniel Simmons": {
        "references": "Daniel Simmons (UK menswear minimalist creator)",
        "silhouette": "Boxy cropped jackets or tailored overcoats layered over fitted tees/tanks/knits, paired with wide/relaxed high-waisted trousers and chunky loafers or minimal sneakers.",
        "color_strategy": "Muted earth & monochrome palette (chocolate brown, ecru, off-white, washed black, olive, stone).",
        "key_rules": [
            "Always play with cropped top + wide/straight bottom proportion.",
            "Layer an open boxy outer layer over a slightly tucked or clean-hemmed white/ecru base.",
            "Keep accessories minimal (silver rings, clean leather belt, sunglasses).",
        ],
    },
    "Old Money": {
        "references": "Ralph Lauren, Loro Piana, Brunello Cucinelli, Alan Flusser",
        "silhouette": "Timeless relaxed tailoring: knit polos, pleated chinos/trousers, suede blousons or blazers, loafers or clean leather trainers.",
        "color_strategy": "Soft luxury earth & heritage tones (cream, navy, camel, forest green, taupe, cognac suede).",
        "key_rules": [
            "Prioritize natural fabrics (wool, linen, cashmere, suede, cotton twill).",
            "No loud logos — quiet drape and tonal harmony signal polish.",
            "Keep collars crisp and layers removable for indoor/outdoor transitions.",
        ],
    },
    "Streetwear": {
        "references": "Aimé Leon Dore (Teddy Santis), Kith, Japanese archive street",
        "silhouette": "Volume play: boxy or slightly oversized tops/jackets with relaxed/wide bottoms and statement or retro sneakers.",
        "color_strategy": "Grounded neutral base with one deliberate rich pop (forest, rust, navy, or cream).",
        "key_rules": [
            "Anchor loud pieces with clean neutrals.",
            "Respect shoe-to-hem interaction (straight/wide pants should sit cleanly on the sneaker).",
            "Layer textures like heavyweight cotton, nylon, denim, and suede.",
        ],
    },
    "Workwear": {
        "references": "Carhartt WIP, Ametora (W. David Marx), heritage Americana",
        "silhouette": "Durable boxy chore/trucker jackets, heavyweight tees or flannels, straight-leg denim or double-knee/fatigue pants, boots or rugged derbies.",
        "color_strategy": "Utility earth tones (brown duck canvas, olive, indigo denim, ecru, charcoal).",
        "key_rules": [
            "Embrace structured, heavyweight fabrics that hold their shape.",
            "Mix warm browns and olives with faded indigo for authentic contrast.",
            "Keep proportions sturdy and functional, never overly skinny.",
        ],
    },
    "POPEYE City Boy": {
        "references": "POPEYE Magazine (Tokyo), Ametora, Japanese relaxed Ivy",
        "silhouette": "Easy oversized layering: Oxford shirt or hoodie under a roomy jacket, paired with wide pleated chinos/shorts, crisp socks, and loafers or retro runners.",
        "color_strategy": "Preppy neutrals mixed with gentle vintage accents (navy, heather grey, olive, khaki, white, warm brown).",
        "key_rules": [
            "Slightly oversized everywhere — looks comfortable, intentional, and effortless.",
            "Show a peeking layer at collar or hem (e.g., white tee under sweatshirt or Oxford).",
            "Blend Ivy staples (loafer/Oxford) with casual street elements (cap/runner/hoodie).",
        ],
    },
    "Vintage": {
        "references": "70s/90s Americana & European archive, Derek Guy vintage guides",
        "silhouette": "Relaxed mid/high-rise trousers or vintage-wash denim, cropped leather/suede jackets, tucked knits or camp-collar shirts, loafers or boots.",
        "color_strategy": "Faded, sun-warmed tones (cognac, rust, faded indigo, mustard/ochre, cream, espresso).",
        "key_rules": [
            "Lean on worn textures: suede, brushed cotton, washed denim, leather patina.",
            "Use high-rise bottoms with tucked or cropped tops for classic proportions.",
            "Limit modern tech fabrics so the whole look shares one era.",
        ],
    },
    "Sharp / Tailored": {
        "references": "Savile Row modern drape, Permanent Style, Pitti Uomo",
        "silhouette": "Clean shoulder lines, well-proportioned trouser drape with slight break, structured knitwear or crisp shirting, dress shoes/loafers/Chelsea boots.",
        "color_strategy": "Refined low-to-medium contrast (charcoal, navy, espresso, camel, crisp white/ecru).",
        "key_rules": [
            "Respect formality consistency — avoid pairing very rugged sneakers with crisp dress trousers.",
            "Keep collar framing clean under outerwear.",
            "Use 60-30-10 color restraint with deliberate accent tones.",
        ],
    },
    "Casual": {
        "references": "Everyday elevated basics, Tim Dessaint off-duty",
        "silhouette": "Comfortable regular or relaxed fits that feel easy to walk and commute in all day.",
        "color_strategy": "Easy neutral-first pairing with 1 warm/cool anchor tone.",
        "key_rules": [
            "Prioritize comfort + cohesion over fuss.",
            "One elevated piece (like a suede jacket or clean boot) upgrades an otherwise simple tee + jeans.",
            "Keep layers light enough to carry or tie comfortably.",
        ],
    },
}

CORE_PROPORTION_RULES = [
    "Rule of Thirds: Prefer a 1/3 top to 2/3 bottom ratio (cropped jacket or tucked top + higher waist) over an even 50/50 split.",
    "60-30-10 Color Rule: 60% dominant base, 30% secondary support, 10% accent.",
    "Volume Contrast: Pair boxy/oversized outerwear with straight/relaxed bottoms (avoid skinny-on-boxy mismatches unless intentional).",
    "Undertone Cohesion: Keep warm anchors (cognac, camel, olive, cream) together or pair intentionally with cool neutrals (indigo, slate, crisp white).",
]


def get_matching_wada_palettes(color_hint: str = "", limit: int = 3) -> list[dict[str, Any]]:
    """Return Wada-inspired color palettes relevant to the anchor item's color."""
    if not color_hint.strip():
        return WADA_PALETTES[:limit]
    needle = color_hint.lower()
    scored = []
    for pal in WADA_PALETTES:
        score = sum(1 for kw in pal["best_for"] if kw in needle)
        scored.append((score, pal))
    scored.sort(key=lambda x: x[0], reverse=True)
    matched = [p for s, p in scored if s > 0][:limit]
    return matched if matched else WADA_PALETTES[:limit]


def get_style_reference(style: str) -> dict[str, Any]:
    if style in STYLE_REFERENCES:
        return STYLE_REFERENCES[style]
    needle = style.lower()
    for name, ref in STYLE_REFERENCES.items():
        if name.lower() in needle or needle in name.lower():
            return ref
    return STYLE_REFERENCES["Smart Casual"]


def build_stylist_reference_block(style: str, anchor_color: str = "") -> str:
    ref = get_style_reference(style)
    palettes = get_matching_wada_palettes(anchor_color, limit=2)
    pal_lines = [
        f"- {p['name']} ({', '.join(p['colors'])} | {', '.join(p['hex'])}) — {p['vibe']}"
        for p in palettes
    ]
    rules_lines = [f"- {r}" for r in ref["key_rules"]]
    return (
        f"Reference Style Blueprint ({style} — inspired by {ref['references']}):\n"
        f"- Silhouette: {ref['silhouette']}\n"
        f"- Color Strategy: {ref['color_strategy']}\n"
        f"{chr(10).join(rules_lines)}\n\n"
        f"Sanzo Wada-Inspired Color Harmony Reference:\n"
        f"{chr(10).join(pal_lines)}\n\n"
        f"Core Proportion & Color Rules:\n"
        + "\n".join(f"- {r}" for r in CORE_PROPORTION_RULES)
    )


def list_all_references() -> dict[str, Any]:
    return {
        "styles": STYLE_REFERENCES,
        "wada_palettes": WADA_PALETTES,
        "core_rules": CORE_PROPORTION_RULES,
    }
