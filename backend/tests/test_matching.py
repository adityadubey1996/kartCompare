"""Unit tests for the pack-aware product matcher.

The headline guarantee: a single-unit listing must NOT be accepted for a
multipack cart line (the real "Magnum 5 x 70 ml → single 70 ml ₹36" bug).
"""
import pytest

from backend.scrapers.matching import (
    MIN_MATCH_SCORE,
    _packs_compatible,
    _parse_pack,
    match_score,
    parse_price,
    pick_best_match,
)


def prod(name, quantity="", price="", in_stock=True):
    return {"name": name, "quantity": quantity, "price": price, "in_stock": in_stock}


# ── pack parsing ──────────────────────────────────────────────────────────────

@pytest.mark.parametrize("text,kind,count,total", [
    ("5 x 70 ml", "volume", 5, 350.0),
    ("5x70ml", "volume", 5, 350.0),
    ("5 × 70 ml", "volume", 5, 350.0),
    ("70 ml", "volume", 1, 70.0),
    ("70 ml x 5", "volume", 5, 350.0),
    ("100 g x 4", "weight", 4, 400.0),
    ("3x100 g", "weight", 3, 300.0),
    ("1 kg", "weight", 1, 1000.0),
    ("1 l", "volume", 1, 1000.0),
    ("500 ml", "volume", 1, 500.0),
    ("pack of 6", "count", 6, 6.0),
    ("12 pcs", "count", 12, 12.0),
])
def test_parse_pack(text, kind, count, total):
    p = _parse_pack(text)
    assert p is not None, text
    assert p["kind"] == kind
    assert p["count"] == count
    assert p["total"] == pytest.approx(total)


def test_parse_pack_none_for_plain_text():
    assert _parse_pack("Kwality Wall's Magnum Truffle") is None


def test_packs_compatible():
    single = _parse_pack("70 ml")
    five = _parse_pack("5 x 70 ml")
    assert _packs_compatible(five, single) is False           # 350 vs 70 → incompatible
    assert _packs_compatible(five, _parse_pack("350 ml")) is True
    assert _packs_compatible(_parse_pack("500 g"), _parse_pack("1 kg")) is False
    # volume vs weight → not comparable
    assert _packs_compatible(_parse_pack("70 ml"), _parse_pack("70 g")) is None


# ── the Magnum failure ────────────────────────────────────────────────────────

def test_magnum_multipack_rejects_single_unit():
    cart = "Kwality Wall's Magnum Chocolate Truffle"
    qd = "5 x 70 ml"
    single = prod("Kwality Wall's Magnum Chocolate Truffle 70 ml", "70 ml", "₹36")
    # The single unit must be hard-rejected for a 5-pack line.
    assert match_score(cart, single, qd) < MIN_MATCH_SCORE


def test_magnum_picks_the_real_multipack_when_present():
    cart = "Kwality Wall's Magnum Chocolate Truffle"
    qd = "5 x 70 ml"
    products = [
        prod("Kwality Wall's Magnum Chocolate Truffle 70 ml", "70 ml", "₹36"),       # single
        prod("Kwality Wall's Magnum Chocolate Truffle (Pack of 5)", "5 x 70 ml", "₹350"),  # 5-pack
    ]
    match, score = pick_best_match(cart, products, qd)
    assert match is not None
    assert "Pack of 5" in match["name"]
    assert score >= MIN_MATCH_SCORE


def test_magnum_only_single_available_returns_uncertain():
    cart = "Kwality Wall's Magnum Chocolate Truffle"
    qd = "5 x 70 ml"
    products = [prod("Magnum Chocolate Truffle 70 ml", "70 ml", "₹36")]
    match, score = pick_best_match(cart, products, qd)
    assert match is None                  # → coordinator renders this cell "uncertain"


# ── Doritos wrong-variant / weight mismatch ──────────────────────────────────

def test_doritos_weight_mismatch_rejected():
    cart = "Doritos Cheese Nachos"
    qd = "71 g"
    wrong = prod("Doritos Nacho Cheese", "20 g", "₹20")     # tiny 20 g pack
    assert match_score(cart, wrong, qd) < MIN_MATCH_SCORE


def test_doritos_same_pack_matches():
    cart = "Doritos Cheese Nachos"
    qd = "71 g"
    right = prod("Doritos Cheese Nachos", "70 g", "₹35")    # 70 g ≈ 71 g (within tolerance)
    assert match_score(cart, right, qd) >= MIN_MATCH_SCORE


# ── true positives still pass / unknown-pack fallback ────────────────────────

def test_same_sku_same_pack_matches():
    cart = "Amul Salted Butter"
    qd = "500 g"
    p = prod("Amul Salted Butter", "500 g", "₹305")
    assert match_score(cart, p, qd) >= MIN_MATCH_SCORE


def test_unknown_pack_falls_back_to_name_score():
    # No parseable quantity on either side → name match still works.
    cart = "Tata Salt"
    p = prod("Tata Salt", "", "₹28")
    assert match_score(cart, p, "") >= MIN_MATCH_SCORE


def test_pack_of_n_counts_as_multipack():
    cart = "Lay's Classic Salted"
    qd = "pack of 6"
    single = prod("Lay's Classic Salted Potato Chips", "52 g", "₹20")  # single, count-kind vs weight
    # count vs weight is not comparable → fall through to name match (not a hard reject)
    assert match_score(cart, single, qd) >= MIN_MATCH_SCORE


# ── parse_price ──────────────────────────────────────────────────────────────

@pytest.mark.parametrize("raw,expected", [
    ("₹36", 36.0),
    ("₹1,099", 1099.0),
    ("₹ 305", 305.0),
    ("", None),
    ("N/A", None),
    ("₹0", None),
])
def test_parse_price(raw, expected):
    assert parse_price(raw) == expected
