"""Swiggy Instamart scraper — search/v2 API."""
import asyncio
import logging

from playwright.async_api import Browser

from .base import Product, dedup, desktop_context, run_search

logger = logging.getLogger(__name__)


def _is_search(response) -> bool:
    return (
        "swiggy.com" in response.url
        and response.status == 200
        and "/instamart/search/" in response.url
        and "json" in response.headers.get("content-type", "")
    )


def _parse_cards(data: dict) -> list[Product]:
    """Extract products from Swiggy search/v2 card tree.

    cards[].card.card is GridWidget or OOSItemCollectionCard.
    GridWidget: .gridElements.infoWithStyle.items[].variations[]
    OOSItemCollectionCard: .items.items[].variations[]
    Prices in rupees (not paise) in price.offerPrice.units.
    """
    cards = data.get("data", {}).get("cards", [])
    products = []
    for card in cards:
        inner = card.get("card", {}).get("card", {})
        card_type = inner.get("@type", "")
        if "GridWidget" in card_type:
            items = inner.get("gridElements", {}).get("infoWithStyle", {}).get("items", [])
        elif "OOSItemCollectionCard" in card_type:
            items = inner.get("items", {}).get("items", [])
        else:
            continue
        for item in items:
            if not isinstance(item, dict):
                continue
            for v in item.get("variations", []):
                name = item.get("displayName", "")
                sku = v.get("skuId", "")
                if not name or not sku:
                    continue
                price = v.get("price", {}).get("offerPrice", {}).get("units", "0")
                mrp = v.get("price", {}).get("mrp", {}).get("units", "0")
                products.append({
                    "id":       sku,
                    "name":     name,
                    "brand":    item.get("brand", ""),
                    "price":    f"₹{price}",
                    "mrp":      f"₹{mrp}",
                    "quantity": v.get("quantityDescription", ""),
                    "in_stock": item.get("inStock", False),
                    "platform": "swiggy",
                })
    return products


async def search(browser: Browser, query: str, lat: float, lon: float) -> list[Product]:
    """Search Swiggy Instamart. Uses desktop UA — mobile triggers app redirect."""
    context = await desktop_context(browser)
    await context.add_cookies([
        {"name": "lat", "value": str(lat), "domain": ".swiggy.com", "path": "/"},
        {"name": "lng", "value": str(lon), "domain": ".swiggy.com", "path": "/"},
    ])
    page = await context.new_page()
    search_responses: list[dict] = []

    async def on_resp(response):
        try:
            if not _is_search(response):
                return
            search_responses.append(await response.json())
        except Exception:
            pass

    page.on("response", on_resp)

    try:
        seen = await run_search(
            page,
            warmup_url="https://www.swiggy.com/instamart",
            search_url=(
                f"https://www.swiggy.com/instamart/search?custom_back=true&query={query.replace(' ', '+')}"
            ),
            is_search=_is_search,
            settle=1.5,
        )
        if not seen:
            logger.warning("swiggy '%s': search API never responded", query)
    except Exception as e:
        logger.warning("swiggy search error: %s", e)
    finally:
        await context.close()

    products: list[Product] = []
    for data in search_responses:
        products.extend(_parse_cards(data))

    result = dedup(products)
    logger.info("swiggy '%s' → %d products", query, len(result))
    return result
