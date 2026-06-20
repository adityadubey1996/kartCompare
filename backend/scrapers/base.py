"""Shared browser context helpers and types."""
import asyncio
import json
import logging
import urllib.request
from typing import Any, Callable
from urllib.parse import urlparse

from playwright.async_api import Browser, Page, Playwright, Response

logger = logging.getLogger(__name__)

Product = dict[str, Any]


async def run_search(
    page: Page,
    *,
    search_url: str,
    is_search: Callable[[Response], bool],
    warmup_url: str | None = None,
    settle: float = 1.0,
    attempts: int = 2,
    nav_timeout: int = 45_000,
    response_timeout: int = 20_000,
    warmup_until: str = "domcontentloaded",
    search_until: str = "domcontentloaded",
) -> bool:
    """Navigate to a search page and deterministically WAIT for the platform's
    search API response instead of sleeping a fixed amount.

    The caller registers its own ``page.on("response", ...)`` harvester first;
    this just guarantees we don't return before the search XHR has landed (and
    retries if it doesn't). Returns True if a search response was observed.

    ``is_search`` must be a cheap, non-throwing predicate over a Response.
    """
    if warmup_url:
        try:
            await page.goto(warmup_url, wait_until=warmup_until, timeout=nav_timeout)
            await asyncio.sleep(0.4)
        except Exception as exc:  # noqa: BLE001 — warmup is best-effort
            logger.debug("warmup nav failed (%s): %s", warmup_url, exc)

    for attempt in range(1, attempts + 1):
        try:
            async with page.expect_response(is_search, timeout=response_timeout):
                await page.goto(search_url, wait_until=search_until, timeout=nav_timeout)
            # Search XHR seen — let pagination / extra widgets settle briefly.
            await asyncio.sleep(settle)
            return True
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "search response not seen (attempt %d/%d) for %s: %s",
                attempt, attempts, search_url, type(exc).__name__,
            )
            await asyncio.sleep(0.4)

    logger.warning("gave up waiting for search response: %s", search_url)
    return False


async def connect_steel(p: Playwright, cdp_url: str) -> Browser:
    """Connect Playwright to Steel Browser over CDP, working around Steel's
    port-less WebSocket URL bug.

    Steel's ``/json/version`` returns ``webSocketDebuggerUrl`` as
    ``ws://127.0.0.1/devtools/browser/<id>`` — no port — so Playwright's own
    ``connect_over_cdp(http_url)`` introspection tries port 80 and fails. We
    fetch the URL ourselves, inject the host:port from ``cdp_url``, and hand
    Playwright the explicit ``ws://`` endpoint (which skips introspection).
    """
    netloc = urlparse(cdp_url).netloc  # e.g. 127.0.0.1:9423

    def _fetch_ws() -> str | None:
        try:
            with urllib.request.urlopen(f"{cdp_url.rstrip('/')}/json/version", timeout=8) as r:
                data = json.load(r)
            ws = data.get("webSocketDebuggerUrl", "")
            for bad in ("ws://127.0.0.1/", "ws://localhost/", "ws://0.0.0.0/"):
                if ws.startswith(bad):
                    return ws.replace(bad, f"ws://{netloc}/")
            return ws or None
        except Exception as exc:  # noqa: BLE001
            logger.warning("could not fetch CDP ws url from %s: %s", cdp_url, exc)
            return None

    ws_url = await asyncio.to_thread(_fetch_ws)
    if ws_url:
        return await p.chromium.connect_over_cdp(ws_url)
    # Fallback: let Playwright try the http endpoint directly.
    return await p.chromium.connect_over_cdp(cdp_url)

IPHONE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) "
    "Version/17.0 Mobile/15E148 Safari/604.1"
)
DESKTOP_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)


async def mobile_context(browser: Browser, lat: float, lon: float):
    """iPhone 14 context with geolocation."""
    return await browser.new_context(
        viewport={"width": 390, "height": 844},
        user_agent=IPHONE_UA,
        is_mobile=True,
        has_touch=True,
        device_scale_factor=3,
        locale="en-IN",
        timezone_id="Asia/Kolkata",
        geolocation={"latitude": lat, "longitude": lon},
        permissions=["geolocation"],
    )


async def desktop_context(browser: Browser):
    """Desktop Chrome context."""
    return await browser.new_context(
        viewport={"width": 1280, "height": 800},
        user_agent=DESKTOP_UA,
        locale="en-IN",
        timezone_id="Asia/Kolkata",
    )


def dedup(products: list[Product]) -> list[Product]:
    """Remove duplicates by id, preserving order."""
    seen: set[str] = set()
    out: list[Product] = []
    for p in products:
        k = str(p.get("id", ""))
        if k and k not in seen:
            seen.add(k)
            out.append(p)
    return out
