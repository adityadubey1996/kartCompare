"""Coordinator — runs platform scrapers in parallel, matches results to cart items."""
import asyncio
import logging
from typing import Any

from playwright.async_api import async_playwright

from . import blinkit, zepto, swiggy, bigbasket
from .base import connect_steel
from .matching import CONFIDENT_MATCH_SCORE, parse_price, pick_best_match

logger = logging.getLogger(__name__)

CDP_URL = "http://127.0.0.1:9423"
PLATFORMS = ["blinkit", "zepto", "swiggy", "bigbasket"]

# Max concurrent browser contexts across all platform scrapers per item.
_SEMAPHORE = asyncio.Semaphore(6)


async def _guarded(coro):
    """Run a scraper coroutine under the shared semaphore."""
    async with _SEMAPHORE:
        return await coro


async def search_all(
    query: str,
    lat: float,
    lon: float,
    cdp_url: str = CDP_URL,
) -> dict[str, list[dict]]:
    """Search one query across all 4 platforms in parallel."""
    async with async_playwright() as p:
        browser = await connect_steel(p, cdp_url)
        try:
            results = await asyncio.gather(
                _guarded(blinkit.search(browser, query, lat, lon)),
                _guarded(zepto.search(browser, query, lat, lon)),
                _guarded(swiggy.search(browser, query, lat, lon)),
                _guarded(bigbasket.search(browser, query, lat, lon)),
                return_exceptions=True,
            )
        finally:
            await browser.close()

    bl, ze, sw, bb = results
    return {
        "blinkit":   bl if not isinstance(bl, Exception) else [],
        "zepto":     ze if not isinstance(ze, Exception) else [],
        "swiggy":    sw if not isinstance(sw, Exception) else [],
        "bigbasket": bb if not isinstance(bb, Exception) else [],
    }


async def parse_blinkit_cart(share_url: str, cdp_url: str = CDP_URL) -> list[dict]:
    """Load a Blinkit share link and return cart items [{name, quantity_desc, qty}]."""
    async with async_playwright() as p:
        browser = await connect_steel(p, cdp_url)
        try:
            items = await blinkit.parse_cart(browser, share_url)
        finally:
            await browser.close()
    return items


def _platform_entry(
    match: dict[str, Any] | None,
    score: float,
    *,
    platform: str,
    had_results: bool,
) -> dict[str, Any] | None:
    """Build a price cell with an explicit fetch/match status."""
    if match is None:
        if had_results:
            return {
                "name": "", "price": "", "mrp": "", "quantity": "",
                "in_stock": False, "eta": "", "platform": platform,
                "match_confidence": round(score, 2),
                "status": "uncertain",
            }
        return None

    unit_price = parse_price(match.get("price", ""))
    if not match.get("in_stock", False):
        return {
            "name": match.get("name", ""),
            "price": match.get("price", ""),
            "mrp": match.get("mrp", ""),
            "quantity": match.get("quantity", ""),
            "in_stock": False,
            "eta": match.get("eta", ""),
            "platform": platform,
            "match_confidence": round(score, 2),
            "status": "out_of_stock",
        }
    if unit_price is None:
        return {
            "name": match.get("name", ""),
            "price": match.get("price", ""),
            "mrp": match.get("mrp", ""),
            "quantity": match.get("quantity", ""),
            "in_stock": True,
            "eta": match.get("eta", ""),
            "platform": platform,
            "match_confidence": round(score, 2),
            "status": "no_price",
        }

    # A priced, in-stock match — but only trust it as "ok" when confident.
    # Borderline name matches surface as "uncertain" (shown, excluded from savings).
    return {
        "name": match.get("name", ""),
        "price": match.get("price", ""),
        "mrp": match.get("mrp", ""),
        "quantity": match.get("quantity", ""),
        "in_stock": True,
        "eta": match.get("eta", ""),
        "platform": platform,
        "match_confidence": round(score, 2),
        "status": "ok" if score >= CONFIDENT_MATCH_SCORE else "uncertain",
    }


def build_comparison(
    cart_items: list[dict],
    results_by_item: list[dict[str, list[dict]]],
) -> list[dict[str, Any]]:
    """Build per-item rows. Savings only when ≥2 platforms have confident prices."""
    rows = []

    for cart_item, platform_results in zip(cart_items, results_by_item):
        prices: dict[str, dict | None] = {}
        comparable: dict[str, float] = {}

        for platform in PLATFORMS:
            products = platform_results.get(platform, [])
            match, score = pick_best_match(
                cart_item["name"],
                products,
                cart_item.get("quantity_desc", ""),
            )
            entry = _platform_entry(match, score, platform=platform, had_results=bool(products))
            prices[platform] = entry

            if entry and entry["status"] == "ok":
                unit = parse_price(entry["price"])
                if unit is not None:
                    comparable[platform] = unit * cart_item.get("qty", 1)

        cheapest = None
        savings = 0.0
        if len(comparable) >= 2:
            cheapest = min(comparable, key=comparable.get)
            savings = round(max(comparable.values()) - min(comparable.values()), 2)

        rows.append({
            "item_name":     cart_item["name"],
            "quantity_desc": cart_item.get("quantity_desc", ""),
            "qty":           cart_item.get("qty", 1),
            "prices":        prices,
            "cheapest":      cheapest,
            "savings":       savings,
        })

    return rows


def summarize_cart(
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute coverage-aware cart totals and savings.

    A platform total is only comparable when we priced every cart item on it.
    Savings / winner are only reported when at least two platforms have full
    coverage — otherwise we'd be lying by comparing partial carts.
    """
    total_items = len(rows)
    coverage: dict[str, dict[str, Any]] = {}
    totals: dict[str, float | None] = {p: None for p in PLATFORMS}

    for platform in PLATFORMS:
        priced = 0
        total = 0.0
        for row in rows:
            entry = row["prices"].get(platform)
            if entry and entry.get("status") == "ok":
                unit = parse_price(entry.get("price", ""))
                if unit is not None:
                    priced += 1
                    total += unit * row.get("qty", 1)
        coverage[platform] = {
            "priced_items": priced,
            "total_items": total_items,
            "complete": priced == total_items and total_items > 0,
        }
        if priced == total_items and total_items > 0:
            totals[platform] = round(total, 2)

    comparable = {p: v for p, v in totals.items() if v is not None}
    savings_reliable = len(comparable) >= 2

    cheapest_platform = None
    total_savings = 0.0
    if savings_reliable:
        cheapest_platform = min(comparable, key=comparable.get)
        total_savings = round(max(comparable.values()) - min(comparable.values()), 2)

    return {
        "totals": totals,
        "coverage": coverage,
        "cheapest_platform": cheapest_platform,
        "total_savings": total_savings,
        "savings_reliable": savings_reliable,
    }
