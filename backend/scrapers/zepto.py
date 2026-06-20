"""Zepto scraper — bff-gateway search API."""
import asyncio
import logging

from playwright.async_api import Browser

from .base import Product, dedup, mobile_context, run_search

logger = logging.getLogger(__name__)


def _is_search(response) -> bool:
    url = response.url
    return (
        "bff-gateway.zepto.com" in url
        and "search" in url
        and "json" in response.headers.get("content-type", "")
    )


def _parse_layout(layout: list) -> list[Product]:
    products = []
    for widget in layout:
        try:
            items = widget["data"]["resolver"]["data"]["items"]
        except (KeyError, TypeError):
            continue
        for item in items:
            pr = item.get("productResponse", {})
            product = pr.get("product", {})
            pv = pr.get("productVariant", {})
            name = product.get("name", "")
            pid = pr.get("id", "")
            if not name or not pid:
                continue
            products.append({
                "id":       pid,
                "name":     name,
                "brand":    product.get("brand", ""),
                "price":    f"₹{round(pr.get('discountedSellingPrice', 0) / 100)}",
                "mrp":      f"₹{round(pv.get('mrp', 0) / 100)}",
                "quantity": pv.get("formattedPacksize", ""),
                "in_stock": not pr.get("outOfStock", False),
                "platform": "zepto",
            })
    return products


async def search(browser: Browser, query: str, lat: float, lon: float) -> list[Product]:
    """Search Zepto for a product query."""
    context = await mobile_context(browser, lat, lon)
    page = await context.new_page()
    products: list[Product] = []

    async def on_resp(response):
        try:
            if not _is_search(response):
                return
            data = await response.json()
            layout = data.get("layout", [])
            if layout:
                products.extend(_parse_layout(layout))
        except Exception:
            pass

    page.on("response", on_resp)

    try:
        seen = await run_search(
            page,
            warmup_url="https://www.zepto.com/",
            search_url=f"https://www.zeptonow.com/search?query={query.replace(' ', '+')}",
            is_search=_is_search,
        )
        if not seen:
            logger.warning("zepto '%s': search API never responded", query)
    except Exception as e:
        logger.warning("zepto search error: %s", e)
    finally:
        await context.close()

    result = dedup(products)
    logger.info("zepto '%s' → %d products", query, len(result))
    return result
