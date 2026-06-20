"""Product matching heuristics for cart-item → search-result alignment.

The core risk this guards against: a single-unit listing being matched to a
multipack cart line (e.g. a single 70 ml Magnum matched to a "5 x 70 ml" cart
item). We parse a *pack fingerprint* (count × unit-size → total quantity) from
both sides and HARD-REJECT a candidate whose pack is known and incompatible,
rather than letting a close name match through.
"""
from __future__ import annotations

import re
from typing import Any

# Minimum score to treat a search hit as the same SKU at all.
MIN_MATCH_SCORE = 0.42
# Above this, a match is "ok"; between MIN and this it's surfaced as "uncertain".
CONFIDENT_MATCH_SCORE = 0.55
# Two known packs are compatible when their total quantities are within ±18%
# (absorbs rounding / labelling differences like "70 ml" vs "70ml").
PACK_TOLERANCE = 1.18

_STOPWORDS = frozenset({
    "a", "an", "the", "and", "or", "with", "for", "of", "in", "on", "by",
    "pack", "pcs", "pc", "piece", "pieces", "combo", "fresh",
})

# Unit → multiplier into a base unit (ml for volume, g for weight).
# Longer aliases first so "ml" isn't read as "l", "kg" not as "g", etc.
_VOLUME = {"ml": 1.0, "ltr": 1000.0, "litre": 1000.0, "liter": 1000.0, "l": 1000.0}
_WEIGHT = {"kg": 1000.0, "gms": 1.0, "gm": 1.0, "mg": 0.001, "g": 1.0}
_UNIT_ALT = "ml|ltr|litre|liter|kg|gms|gm|mg|l|g"
_X = r"[x×\*]"


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if w not in _STOPWORDS and len(w) > 1}


def _to_base(value: float, unit: str) -> tuple[str, float] | None:
    unit = unit.lower()
    if unit in _VOLUME:
        return "volume", value * _VOLUME[unit]
    if unit in _WEIGHT:
        return "weight", value * _WEIGHT[unit]
    return None


def _parse_pack(text: str) -> dict[str, Any] | None:
    """Parse a pack fingerprint from quantity/name text.

    Returns ``{"kind": volume|weight|count, "count": int, "unit_size": float,
    "total": float}`` in base units (ml / g / each), or ``None`` if no pack can
    be read. Examples:
        "5 x 70 ml"        -> volume, count 5, total 350
        "70 ml"            -> volume, count 1, total 70
        "70 ml x 5"        -> volume, count 5, total 350
        "Magnum (pack of 5) 70 ml" -> volume, count 5, total 350
        "12 pcs"           -> count,  count 12, total 12
    """
    t = text.lower()

    # 1. multipack "N x M unit"  (5 x 70 ml, 5x70ml, 5 × 70 ml)
    m = re.search(rf"(\d+)\s*{_X}\s*(\d+(?:\.\d+)?)\s*({_UNIT_ALT})\b", t)
    if m:
        base = _to_base(float(m.group(2)), m.group(3))
        if base:
            kind, size = base
            count = int(m.group(1))
            return {"kind": kind, "count": count, "unit_size": size, "total": count * size}

    # 2. "M unit x N"  (70 ml x 5, 100 g x 4)
    m = re.search(rf"(\d+(?:\.\d+)?)\s*({_UNIT_ALT})\s*{_X}\s*(\d+)\b", t)
    if m:
        base = _to_base(float(m.group(1)), m.group(2))
        if base:
            kind, size = base
            count = int(m.group(3))
            return {"kind": kind, "count": count, "unit_size": size, "total": count * size}

    # 3. explicit count ("pack of N", "N pcs/pieces/pack/sachets/units") + a unit
    count: int | None = None
    cm = re.search(r"pack\s+of\s+(\d+)", t) or re.search(
        r"(\d+)\s*(?:pcs|pc|pieces|piece|packs|pack|sachets|sachet|units|unit)\b", t
    )
    if cm:
        count = int(cm.group(1))

    um = re.search(rf"(\d+(?:\.\d+)?)\s*({_UNIT_ALT})\b", t)
    if um:
        base = _to_base(float(um.group(1)), um.group(2))
        if base:
            kind, size = base
            c = count or 1
            return {"kind": kind, "count": c, "unit_size": size, "total": c * size}

    # 4. count-only ("12 eggs", "pack of 6") — no unit size available
    if count:
        return {"kind": "count", "count": count, "unit_size": 1.0, "total": float(count)}

    return None


def _packs_compatible(a: dict[str, Any], b: dict[str, Any]) -> bool | None:
    """True if two packs are equivalent, False if incompatible, None if not
    comparable (different kinds, e.g. volume vs count)."""
    if a["kind"] != b["kind"]:
        return None
    lo, hi = sorted((a["total"], b["total"]))
    if lo <= 0:
        return None
    return (hi / lo) <= PACK_TOLERANCE


def match_score(cart_name: str, product: dict[str, Any], quantity_desc: str = "") -> float:
    """Score how well a search result matches the cart line item (0–1).

    A known, incompatible pack is a hard disqualifier (returns a sub-threshold
    score) so a single unit can never stand in for a multipack.
    """
    product_name = product.get("name", "")
    if not cart_name or not product_name:
        return 0.0

    # Pack gate first — overrides name/substring reasoning when both packs known.
    cart_pack = _parse_pack(quantity_desc)
    prod_pack = _parse_pack(f"{product.get('quantity', '')} {product_name}")
    pack_cmp = _packs_compatible(cart_pack, prod_pack) if (cart_pack and prod_pack) else None
    if pack_cmp is False:
        return 0.05  # below MIN_MATCH_SCORE → rejected, bypasses substring floor

    cart_t = _tokens(cart_name)
    prod_t = _tokens(product_name)
    if not cart_t or not prod_t:
        return 0.0

    overlap = cart_t & prod_t
    if not overlap:
        return 0.0

    jaccard = len(overlap) / len(cart_t | prod_t)
    recall = len(overlap) / len(cart_t)
    length_penalty = min(1.0, len(cart_t) / max(len(prod_t), 1))
    score = 0.45 * jaccard + 0.45 * recall + 0.10 * length_penalty

    if pack_cmp is True:
        score += 0.12

    # Substring containment is a strong signal — but only when the pack hasn't
    # been contradicted (pack_cmp is False already returned above).
    cn, pn = cart_name.lower(), product_name.lower()
    if cn in pn or pn in cn:
        score = max(score, 0.65)

    return min(max(score, 0.0), 1.0)


def pick_best_match(
    cart_name: str,
    products: list[dict[str, Any]],
    quantity_desc: str = "",
) -> tuple[dict[str, Any] | None, float]:
    """Return the best product match and its confidence score.

    Returns ``(None, score)`` when the best candidate is below MIN_MATCH_SCORE
    (e.g. only wrong-pack candidates exist) — the caller surfaces that as
    "uncertain".
    """
    if not products:
        return None, 0.0

    best = max(products, key=lambda p: match_score(cart_name, p, quantity_desc))
    score = match_score(cart_name, best, quantity_desc)
    if score < MIN_MATCH_SCORE:
        return None, score
    return best, score


def parse_price(raw: str) -> float | None:
    """Parse ₹109-style strings into a float."""
    if not raw:
        return None
    cleaned = re.sub(r"[^\d.]", "", raw.replace(",", ""))
    if not cleaned:
        return None
    try:
        value = float(cleaned)
    except ValueError:
        return None
    return value if value > 0 else None
