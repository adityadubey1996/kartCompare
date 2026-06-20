"""BigBasket BB Now scraper — listing-svc/v2/products API."""
import asyncio
import logging

from playwright.async_api import Browser

from .base import Product, dedup, desktop_context, run_search

logger = logging.getLogger(__name__)


def _is_search(response) -> bool:
    return (
        "bigbasket.com" in response.url
        and response.status == 200
        and "listing-svc/v2/products" in response.url
        and "json" in response.headers.get("content-type", "")
    )


def _parse_products(raw: list) -> list[Product]:
    products = []
    for p in raw:
        brand_obj = p.get("brand", {})
        brand = brand_obj.get("name", "") if isinstance(brand_obj, dict) else str(brand_obj)
        pricing = p.get("pricing", {})
        discount = pricing.get("discount", {})
        price = discount.get("prim_price", {}).get("sp", "")
        mrp = discount.get("mrp", "")
        avail = p.get("availability", {})
        in_stock = avail.get("avail_status", "") == "001"
        eta = avail.get("short_eta", "")
        name = p.get("desc", "")
        pid = str(p.get("id", ""))
        if not name or not pid:
            continue
        products.append({
            "id":       pid,
            "name":     name,
            "brand":    brand,
            "price":    f"₹{price}" if price else "",
            "mrp":      f"₹{mrp}" if mrp else "",
            "quantity": p.get("w", ""),
            "in_stock": in_stock,
            "eta":      eta,
            "platform": "bigbasket",
        })
    return products


async def search(browser: Browser, query: str, lat: float, lon: float) -> list[Product]:
    """Search BigBasket BB Now for a product query."""
    context = await desktop_context(browser)
    await context.add_cookies([
        {"name": "bb_lat", "value": str(lat), "domain": ".bigbasket.com", "path": "/"},
        {"name": "bb_lon", "value": str(lon), "domain": ".bigbasket.com", "path": "/"},
    ])
    page = await context.new_page()
    products: list[Product] = []

    async def on_resp(response):
        try:
            if not _is_search(response):
                return
            data = await response.json()
            tabs = data.get("tabs", [])
            if tabs:
                raw = tabs[0].get("product_info", {}).get("products", [])
                products.extend(_parse_products(raw))
        except Exception:
            pass

    page.on("response", on_resp)

    try:
        seen = await run_search(
            page,
            warmup_url="https://www.bigbasket.com/",
            search_url=f"https://www.bigbasket.com/ps/?q={query.replace(' ', '+')}",
            is_search=_is_search,
        )
        if not seen:
            logger.warning("bigbasket '%s': search API never responded", query)
    except Exception as e:
        logger.warning("bigbasket search error: %s", e)
    finally:
        await context.close()

    result = dedup(products)
    logger.info("bigbasket '%s' → %d products", query, len(result))
    return result
