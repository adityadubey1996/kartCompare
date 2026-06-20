"""Guest-context middleware for KartCompare.

On every request this middleware:
  * reads/mints a signed ``kc_guest`` cookie holding a stable guest UUID,
  * extracts the client IP (honouring ``X-Forwarded-For`` only when
    ``settings.trust_proxy`` is set),
  * derives a coarsened ``ip_anon`` (zeroed last IPv4 octet / last 80 bits of
    IPv6) so the raw IP never has to be used for analytics,
  * stashes ``guest_id``/``client_ip``/``client_ip_anon``/``user_agent`` on
    ``request.state`` for downstream handlers.

Privacy-by-design (DPDP): the raw IP is kept distinct from the anonymised one;
handlers decide which to persist. Only a signed opaque UUID lives in the cookie.
"""
from __future__ import annotations

import ipaddress
import uuid

from itsdangerous import BadSignature, URLSafeSerializer
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from .config import settings

GUEST_COOKIE_NAME = "kc_guest"
# ~2 years in seconds.
GUEST_COOKIE_MAX_AGE = 2 * 365 * 24 * 60 * 60
# Namespace/salt for the signed cookie payload.
_COOKIE_SALT = "kc-guest-cookie"


def _serializer() -> URLSafeSerializer:
    return URLSafeSerializer(settings.secret_key, salt=_COOKIE_SALT)


def anonymise_ip(ip: str | None) -> str | None:
    """Coarsen an IP: zero the last IPv4 octet or the last 80 bits of IPv6.

    Returns ``None`` when the input is missing or unparseable.
    """
    if not ip:
        return None
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return None
    if isinstance(addr, ipaddress.IPv4Address):
        network = ipaddress.ip_network(f"{addr}/24", strict=False)
        return str(network.network_address)
    # IPv6: keep the top 48 bits, zero the remaining 80.
    network = ipaddress.ip_network(f"{addr}/48", strict=False)
    return str(network.network_address)


def _extract_client_ip(request: Request) -> str | None:
    if settings.trust_proxy:
        xff = request.headers.get("x-forwarded-for")
        if xff:
            # Leftmost entry is the originating client.
            first = xff.split(",")[0].strip()
            if first:
                return first
    if request.client:
        return request.client.host
    return None


class GuestContextMiddleware(BaseHTTPMiddleware):
    """Attach guest identity + (anonymised) network context to each request."""

    async def dispatch(self, request: Request, call_next):
        serializer = _serializer()
        guest_id: str | None = None
        set_cookie = False

        raw_cookie = request.cookies.get(GUEST_COOKIE_NAME)
        if raw_cookie:
            try:
                guest_id = serializer.loads(raw_cookie)
            except BadSignature:
                guest_id = None

        if not guest_id:
            guest_id = str(uuid.uuid4())
            set_cookie = True

        client_ip = _extract_client_ip(request)

        request.state.guest_id = guest_id
        request.state.client_ip = client_ip
        request.state.client_ip_anon = anonymise_ip(client_ip)
        request.state.user_agent = request.headers.get("user-agent")

        response: Response = await call_next(request)

        if set_cookie:
            response.set_cookie(
                key=GUEST_COOKIE_NAME,
                value=serializer.dumps(guest_id),
                max_age=GUEST_COOKIE_MAX_AGE,
                httponly=True,
                samesite="lax",
                secure=settings.cookie_secure,
                path="/",
            )

        return response
