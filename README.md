# KartCompare

Paste a Blinkit **share-cart** link + your location → see the same cart priced
across **Blinkit, Zepto, Swiggy Instamart & BigBasket**, per item and total.

```
Browser (React/Vite)  ──►  FastAPI  ──►  asyncio queue  ──►  Steel Browser scrapers
      ▲  consent gate         │  guest cookie + IP + geo + consent (DPDP)
      └── live WS progress     ▼
                            SQLite / Postgres  (every request logged)
```

## Stack
- **Frontend** — Vite + React + TypeScript (`frontend/`). Premium dark UI, real
  geolocation, live WebSocket progress, mobile card layout, consent gate.
- **Backend** — FastAPI (`backend/`): job queue, 4 platform scrapers, guest
  middleware, consent + legal routers, request logging.
- **DB** — SQLAlchemy 2.0 async + Alembic. SQLite by default, Postgres in prod.
- **Scraping** — Steel Browser (headless Chrome) over CDP at `127.0.0.1:9423`.

## Run it (development)

**1. Steel Browser** (needed only for live scraping)
```bash
docker compose up -d steel     # KartCompare-only Steel; CDP redirect on :9423
```

**2. Backend**
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
alembic upgrade head           # or just run — init_db() auto-creates tables in dev
uvicorn backend.main:app --reload --port 8000
```

**3. Frontend**
```bash
cd frontend
npm install
npm run dev                    # http://localhost:5173  (proxies /api + /ws → :8000)
```
> Point the proxy elsewhere with `BACKEND_URL=http://127.0.0.1:8011 npm run dev`.

## Run it (production, single origin)
```bash
cd frontend && npm run build   # emits frontend/dist
uvicorn backend.main:app --port 8000
```
FastAPI serves `frontend/dist` at `/` — same origin as the API, so the signed
`kc_guest` cookie and WebSocket work without CORS gymnastics.

## API
| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/compare` | `{share_url, lat, lon}` → `{job_id}` (403 if no consent) |
| `GET`  | `/api/jobs/{id}` | poll job status + result |
| `WS`   | `/ws/jobs/{id}` | live progress stream |
| `GET`/`POST` | `/api/consent` | read / record consent (DPDP gate) |
| `GET`  | `/api/legal/{terms,privacy,versions}` | legal docs |

## What gets logged per request
Guest id (signed cookie), latitude/longitude, IP (raw + anonymised), user-agent,
share URL, and the comparison result — see `backend/db/models.py`. Retention,
purpose and rights are documented in `legal/PRIVACY_POLICY.md`.

> ⚠️ The legal docs are **templates** — have an Indian lawyer review before public
> launch. See `legal/LEGAL_RISK_REGISTER.md` for the real exposures (scraping &
> DPDP) that code alone can't resolve.

## Tests & validation
```bash
python3 -m pytest backend/tests        # matcher unit tests (multipack/variant guards)
```
The matcher rejects wrong-pack matches (e.g. a single 70 ml unit can't stand in
for a `5 x 70 ml` cart line). On a live compare, watch the logs for:
- `"<platform> '<query>' → N products"` — N should be non-zero for in-area items
- `"<platform> '<query>': search API never responded"` — a missed/blocked search
A cell with no equivalent pack shows **"No confident match"** (status `uncertain`)
and is excluded from the cart total + savings rather than faked.

## Env (`.env`)
`DATABASE_URL`, `SECRET_KEY` (signs the guest cookie — change in prod),
`COOKIE_SECURE`, `TRUST_PROXY`, `CDP_URL`, `CORS_ORIGINS`. See `.env.example`.
