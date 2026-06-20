"""Blinkit scraper — product search + cart parsing from share link."""
import asyncio
import logging
import re
from urllib.parse import parse_qs, urlparse

from playwright.async_api import Browser

from .base import Product, dedup, mobile_context, desktop_context, run_search

logger = logging.getLogger(__name__)


def _is_search(response) -> bool:
    return (
        "blinkit.com" in response.url
        and response.status == 200
        and "/v1/layout/search" in response.url
        and "json" in response.headers.get("content-type", "")
    )


def _parse_response(data: dict) -> list[Product]:
    snippets = data.get("response", {}).get("snippets", [])
    products = []
    for s in snippets:
        d = s.get("data", {})
        pid = d.get("identity", {}).get("id", "")
        name = d.get("name", {})
        if not pid or not name:
            continue
        products.append({
            "id":       str(pid),
            "name":     name.get("text", "") if isinstance(name, dict) else str(name),
            "brand":    (d.get("brand_name") or {}).get("text", ""),
            "price":    (d.get("normal_price") or {}).get("text", ""),
            "mrp":      (d.get("mrp") or {}).get("text", ""),
            "quantity": (d.get("variant") or {}).get("text", ""),
            "in_stock": not d.get("is_sold_out", False),
            "platform": "blinkit",
        })
    return products


async def search(browser: Browser, query: str, lat: float, lon: float) -> list[Product]:
    """Search Blinkit for a product query at the given location."""
    context = await mobile_context(browser, lat, lon)
    await context.add_cookies([
        {"name": "gr_1_lat",      "value": str(lat),    "domain": ".blinkit.com", "path": "/"},
        {"name": "gr_1_lon",      "value": str(lon),    "domain": ".blinkit.com", "path": "/"},
        {"name": "gr_1_locality", "value": "India",     "domain": ".blinkit.com", "path": "/"},
    ])
    page = await context.new_page()
    products: list[Product] = []

    async def on_resp(response):
        try:
            if not _is_search(response):
                return
            products.extend(_parse_response(await response.json()))
        except Exception:
            pass

    page.on("response", on_resp)
    try:
        seen = await run_search(
            page,
            search_url=f"https://blinkit.com/s/?q={query.replace(' ', '+')}",
            is_search=_is_search,
            settle=1.5,  # Blinkit paginates a second /v1/layout/search?offset= call
        )
        if not seen:
            logger.warning("blinkit '%s': search API never responded", query)
    except Exception as e:
        logger.warning("blinkit search error: %s", e)
    finally:
        await context.close()

    result = dedup(products)
    logger.info("blinkit '%s' → %d products", query, len(result))
    return result


# ── Cart parser ──────────────────────────────────────────────────────────────

def _extract_cart_items(objects: list) -> list[dict]:
    """Pull item list from assist_waiting_for_payment response objects."""
    items = []
    for obj in objects:
        snippet = obj.get("data", {}).get("image_text_tag_snippet", {})
        for item in snippet.get("items", []):
            title = item.get("title", {})
            name = title.get("text", "") if isinstance(title, dict) else ""
            subtitle = item.get("subtitle", {})
            quantity_text = subtitle.get("text", "") if isinstance(subtitle, dict) else ""
            qty = item.get("quantity", 1)
            if name:
                items.append({"name": name, "quantity_desc": quantity_text, "qty": qty})
    return items


async def parse_cart(browser: Browser, share_url: str) -> list[dict]:
    """Load a Blinkit share link and return the list of cart items.

    Each item: {name, quantity_desc, qty}
    """
    context = await desktop_context(browser)
    page = await context.new_page()
    cart_data: dict = {}

    async def on_resp(response):
        try:
            if "assist_waiting_for_payment" not in response.url:
                return
            if response.status != 200:
                return
            data = await response.json()
            cart_data.update(data)
        except Exception:
            pass

    page.on("response", on_resp)

    try:
        await page.goto(share_url, wait_until="networkidle", timeout=30_000)
    except Exception:
        pass  # timeout is expected — networkidle never fires on branch links

    await asyncio.sleep(4)

    # Extract shared_cart_id from redirect URL if cart_data is empty
    if not cart_data:
        current_url = page.url
        logger.info("blinkit share redirected to: %s", current_url)
        parsed = urlparse(current_url)
        deep_link_raw = parse_qs(parsed.query).get("deep_link_value", [""])[0]
        match = re.search(r"shared_cart_id=([a-f0-9\-]+)", deep_link_raw)
        if match:
            shared_cart_id = match.group(1)
            logger.info("extracted shared_cart_id=%s", shared_cart_id)
            cart_url = (
                f"https://blinkit.com/layout/assist_waiting_for_payment"
                f"?cart_type=product&shared_cart_id={shared_cart_id}"
            )
            await page.goto(cart_url, wait_until="domcontentloaded", timeout=20_000)
            await asyncio.sleep(3)

    await context.close()

    objects = cart_data.get("objects", [])
    items = _extract_cart_items(objects)
    logger.info("blinkit cart parsed: %d items", len(items))
    return items
