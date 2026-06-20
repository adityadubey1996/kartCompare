# KartCompare

Compare your Blinkit cart across **Blinkit, Zepto, Swiggy Instamart & BigBasket** — per item and in total.

Paste a Blinkit share-cart link, share your location, and KartCompare finds the same (or closest matching) products on each platform so you can see where your basket is cheapest.

## How it works

1. You paste a Blinkit **share-cart** link and allow location access.
2. KartCompare reads the items in your Blinkit cart.
3. It searches each platform for matching products near you.
4. You get a side-by-side breakdown — price per item, cart total, and estimated savings.

Live progress streams over WebSocket while the comparison runs. Items without a confident match are marked **"No confident match"** and left out of totals rather than guessed.

```
React frontend  ──►  FastAPI backend  ──►  platform scrapers (Blinkit, Zepto, Swiggy, BigBasket)
       ▲                      │
       └── WebSocket progress ┘
```

## Stack

| Layer | Tech |
|---|---|
| Frontend | Vite + React + TypeScript |
| Backend | FastAPI, asyncio job queue, Playwright scrapers |
| Infra | Docker Compose for local dev |

## Quick start

**1. Browser service** (needed for live price lookups)

```bash
docker compose up -d
```

**2. Backend**

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
uvicorn backend.main:app --reload --port 8000
```

**3. Frontend**

```bash
cd frontend
npm install
npm run dev                    # http://localhost:5173
```

Open **http://localhost:5173**, paste a Blinkit share link, allow location, and hit compare.

> Different backend port: `BACKEND_URL=http://127.0.0.1:8011 npm run dev`

## Production

Build the frontend and serve everything from FastAPI on one port:

```bash
cd frontend && npm run build
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Or run the full stack in Docker:

```bash
cd frontend && npm run build && cd ..
docker compose --profile full up -d --build   # API on :8011
```

## API

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/compare` | Submit `{share_url, lat, lon}` → `{job_id}` |
| `GET` | `/api/jobs/{id}` | Poll job status + result |
| `WS` | `/ws/jobs/{id}` | Live progress stream |
| `GET`/`POST` | `/api/consent` | Consent status |
| `GET` | `/api/legal/{terms,privacy,versions}` | Terms & privacy |

## Environment

Copy `.env.example` → `.env`. Key variables:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Cookie signing secret — change in production |
| `COOKIE_SECURE` | Set `true` behind HTTPS |
| `TRUST_PROXY` | Enable when behind a reverse proxy |
| `CORS_ORIGINS` | Comma-separated allowed origins |

## Tests

```bash
python3 -m pytest backend/tests
```

The matcher rejects wrong-pack matches (e.g. a single 70 ml unit won't match a `5 x 70 ml` cart line).
