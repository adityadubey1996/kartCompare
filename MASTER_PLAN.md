# KartCompare — Master Plan

**Last updated:** 2026-06-20
**Status:** Backend + DB + legal templates + consent layer landed this pass. Frontend rebuild is the main remaining build. **Do not launch** — see DECISIONS and the Legal Risk Register (`legal/LEGAL_RISK_REGISTER.md`).

This document is the single source of truth tying together the work of the backend, legal, and frontend-integration agents. It cites real files. Where agents' outputs disagree, see the **FIXLIST**.

---

## 1. End-to-end architecture

```
 Browser (FE — to be rebuilt: Next.js/Vite + TS + Tailwind)
   │  fetch(credentials:'include')  +  WebSocket
   ▼
 FastAPI app  (backend/main.py)
   ├─ GuestContextMiddleware (backend/middleware.py)
   │     mints/reads signed kc_guest cookie; extracts client IP;
   │     derives ip_anon (/24 v4, /48 v6); stashes on request.state
   ├─ CORSMiddleware (origins from settings.cors_origins)
   ├─ Routers:
   │     /api/legal/*   (backend/routers/legal.py)   → serves legal/*.md + versions
   │     /api/consent   (backend/routers/consent.py) → record/read DPDP consent
   ├─ POST /api/compare → consent gate → create_job → enqueue → persist request row
   ├─ GET  /api/jobs/{id}   (poll)
   └─ WS   /ws/jobs/{id}    (1 Hz status stream until done/failed)
   │
   ▼
 In-process asyncio queue + N workers  (backend/queue.py)
   │   _process(job): parse cart → search all platforms → build comparison
   ▼
 Scraper coordinator (backend/scrapers/coordinator.py)
   │   Playwright connect_over_cdp(CDP_URL) → Steel Browser
   │   parse_blinkit_cart(share_url) ; search_all(query,lat,lon) over 4 platforms
   ▼
 Steel Browser (CDP @ 127.0.0.1:9423) → blinkit/zepto/swiggy/bigbasket scrapers
   │
   ▼
 DB (SQLAlchemy 2.0 async; sqlite dev / postgres prod)  (backend/db/*)
       guests · compare_requests · consent_records
```

### Request lifecycle (with consent + logging)
1. **First contact.** Any request hits `GuestContextMiddleware` (`backend/middleware.py`), which reads the signed `kc_guest` cookie or mints a new guest UUID, computes `client_ip`/`client_ip_anon`/`user_agent`, and writes them to `request.state`. New guests get a `Set-Cookie` (httpOnly, SameSite=Lax, 2-year).
2. **Consent.** FE calls `GET /api/consent` (also mints the cookie) and, on accept, `POST /api/consent` (`backend/routers/consent.py`) → `logging_service.upsert_guest` + `record_consent` writes an append-only `ConsentRecord` with `policy_version`/`terms_version`. Commit.
3. **Compare submit.** `POST /api/compare` (`backend/main.py`) reads `guest_id`, calls `logging_service.get_latest_consent`; if absent or `consent_given == False` → **403 `{detail:{code:"consent_required"}}`**. Otherwise `create_job` (in-memory `Job`), `enqueue` (raises `503` if queue full), `upsert_guest` + `create_compare_request(status="pending")`, commit, returns **202** `{job_id,...}`.
4. **Worker.** A background `worker()` pulls the job; `_process` sets status `parsing → searching → done/failed`, parses the Blinkit cart, runs `search_all` per item across 4 platforms via Steel Browser, builds the comparison, computes totals/cheapest/savings.
5. **Streaming.** FE subscribes to `WS /ws/jobs/{id}`; the server emits `JobStatusResponse` JSON every ~1s until terminal.
6. **Completion logging.** `_persist_completion` opens its own DB session and `complete_compare_request` writes `status/item_count/cheapest_platform/total_savings/result_json/error/completed_at`. DB failures here are logged and swallowed (never crash the worker).

---

## 2. Phased implementation roadmap

### DONE in this pass
- **FastAPI app + lifecycle** — `backend/main.py`: lifespan starts `init_db()` + N workers; CORS + guest middleware; `/health`, `/api/compare`, `/api/jobs/{id}`, `WS /ws/jobs/{id}`.
- **Consent gate (DPDP)** — enforced in `POST /api/compare`; `/api/consent` GET/POST router; append-only `consent_records` ledger.
- **Guest context / privacy-by-design middleware** — `backend/middleware.py`: signed cookie + raw-vs-anonymised IP split.
- **Async job queue + workers** — `backend/queue.py`: in-memory `Job` store, bounded queue, comparison/totals math, completion persistence.
- **DB layer** — `backend/db/session.py` (async engine, `get_session`, `init_db`), `backend/db/models.py` (`Guest`, `CompareRequest`, `ConsentRecord`), `backend/db/__init__.py` re-exports.
- **Persistence service** — `backend/services/logging_service.py`: `upsert_guest`, `create/complete_compare_request`, `record_consent`, `get_latest_consent`.
- **Migrations** — `alembic.ini`, `alembic/env.py` (async, reads `DATABASE_URL`), `alembic/versions/20260620_...initial_schema.py` (all 3 tables + indexes).
- **Legal endpoints + documents** — `backend/routers/legal.py` serves `legal/PRIVACY_POLICY.md`, `legal/TERMS_OF_SERVICE.md`, plus `/versions`. Templates + `legal/LEGAL_RISK_REGISTER.md` authored.
- **Pydantic API schemas** — `backend/models.py`.
- **Scraper coordinator + 4 platform scrapers** — `backend/scrapers/*` (Playwright over Steel Browser CDP).
- **Config / packaging** — `backend/config.py`, `requirements.txt`, `.env.example`, `Dockerfile`, `docker-compose.yml`.
- **Frontend integration plan** — `docs/FRONTEND_INTEGRATION.md` (the build spec for the rebuild).

### TODO (next passes)
- **FRONTEND REBUILD — the main remaining build.** The mockup runtime is non-deployable; rebuild per `docs/FRONTEND_INTEGRATION.md` (component tree, `useCompareJob`/`useGeolocation`/`useConsent`, consent gate, mobile card layout, honest copy). A `frontend/` skeleton exists (`package.json`, `vite.config.ts`, `tsconfig.json`) — **no source yet**.
- **CORS/cookie hardening for the credentialed flow** (FIX-1, FIX-2) — required before the cookie/consent flow works in any real deploy.
- **Derived `city`/`country`** — DB columns + Privacy Policy §2 promise this; nothing currently populates it (FIX-3).
- **Price-freshness / "as-fetched" timestamps + stale suppression** (Risk R8/R10) — not built.
- **DPDP rights endpoints** — access/summary, correction, erasure, withdrawal, nomination, retention-sweep job (`data_retention_days`) — not built.
- **Honest stats endpoint** `GET /api/stats` to replace fabricated social proof (FE §8).
- **Wire `settings.scraper_concurrency` + `settings.cdp_url`** into the coordinator (currently hardcoded — FIX-4).
- **Lawyer review + e-commerce/consumer build** (Risk R1–R11) — gating, see DECISIONS.

---

## 3. Cross-file consistency checks (verified)

- **DB model names ↔ backend imports.** `Guest`, `CompareRequest`, `ConsentRecord` defined in `backend/db/models.py`, re-exported by `backend/db/__init__.py`, imported by `backend/services/logging_service.py` and `alembic/env.py`. ✅ Consistent.
- **ORM columns ↔ Alembic migration.** Every column in `models.py` (guests: `id, created_at, last_seen_at, first_ip, first_ip_anon, user_agent, country, city`; compare_requests + consent_records) is present with matching types/indexes in `alembic/versions/20260620_...initial_schema.py`. ✅ Consistent.
- **Privacy Policy data inventory ↔ what is actually stored.** `legal/PRIVACY_POLICY.md` §2 lists `kc_guest`, `lat`, `lon`, `ip`, `ip_anon`, `user_agent`, `share_url`, `result_json`, `city`. Middleware produces guest_id/ip/ip_anon/user_agent; `create_compare_request` stores `share_url/lat/lon/ip/ip_anon/user_agent/city`; `result_json` stored on completion. ✅ Every declared field has a real home — **except `city`, which is declared as "derived" but never derived/populated** (see FIX-3).
- **Consent gate present.** `POST /api/compare` calls `get_latest_consent` and 403s on absence/decline; `consent_records` is append-only; versions sourced from `settings.policy_version`/`terms_version`. ✅ Present and wired.
- **Consent versions ↔ legal versions.** `config.py` `policy_version`/`terms_version` = `2026-06-20`; both legal docs declare the same version; `/api/legal/versions` serves them. ✅ Consistent.
- **Legal filename resolution.** `routers/legal.py` accepts `TERMS_OF_SERVICE.md`/`terms.md` and `PRIVACY_POLICY.md`/`privacy.md`; actual files are the long names. ✅ Resolves (FE doc text is stale — FIX-6).
- **API schema ↔ FE type mirror.** `JobStatusResponse`/`CompareResult`/`ItemRow`/`PlatformResult` in `backend/models.py` match the TS mirror in `docs/FRONTEND_INTEGRATION.md` §4, including the **string-price / no-emoji** caveat. ✅ Consistent (caveat correctly documented).

---

## 4. FIXLIST (inconsistencies between agents' outputs)

| # | Severity | Issue | Where | Suggested fix |
|---|----------|-------|-------|---------------|
| **FIX-1** | **Blocker** | `cors_origins` defaults to `["*"]` **with** `allow_credentials=True`. Browsers reject credentialed (`kc_guest` cookie) requests against a wildcard origin → consent never persists. | `backend/config.py:24`, `backend/main.py:46-52`, `.env.example` `CORS_ORIGINS=*` | Set explicit origin list (e.g. `["https://kartcompare.app","http://localhost:3000"]`) before any FE integration. FE doc §9 / Appendix already flags this. |
| **FIX-2** | **Blocker (cross-site)** | `kc_guest` cookie is `SameSite=Lax`; not sent on cross-site fetch. If FE and API are different sites, consent/compare cookie is dropped. | `backend/middleware.py:99-107` | Same-site host (`app` + `api.` on one registrable domain) OR add `SameSite=None; Secure` + `cookie_secure=true`. |
| **FIX-3** | **Medium (legal/data integrity)** | Privacy Policy §2 item 9 promises a **derived `city`**, and `guests.city`/`country`, `compare_requests.city` columns exist — but **nothing derives or writes them**. `upsert_guest`/`create_compare_request` accept `city`/`country` params that are never passed. | `legal/PRIVACY_POLICY.md` §2/§3; `backend/db/models.py`; `backend/services/logging_service.py`; callers in `main.py`/`consent.py` | Either implement geo/IP→city derivation and pass it, OR remove the `city`/`country` claim from the policy and drop unused columns. Don't promise data you don't collect. |
| **FIX-4** | **Low (dead config)** | `settings.scraper_concurrency` (6) and `settings.cdp_url` are **not used** by the coordinator — it hardcodes `asyncio.Semaphore(6)` and module-level `CDP_URL`. (`_process` does pass `settings.cdp_url` through `search_all`, but the coordinator's own `CDP_URL` default and semaphore ignore settings.) | `backend/config.py:15`; `backend/scrapers/coordinator.py:12-16` | Build the semaphore from `settings.scraper_concurrency`; drop the duplicate `CDP_URL` constant. Otherwise env tuning is silently ignored. |
| **FIX-5** | **Low (stale doc)** | FE doc §6/§9 says legal markdown is "currently **empty**" and references `legal/terms.md` / `privacy.md`. Files exist and are fully authored as `TERMS_OF_SERVICE.md` / `PRIVACY_POLICY.md`. | `docs/FRONTEND_INTEGRATION.md` §6, §9, Appendix | Update FE doc to point at the real filenames and note the docs are populated (template stage). |
| **FIX-6** | **Low (honesty/legal)** | FE mockup ships fabricated social-proof numbers ("12,430 carts", "₹847 avg saved", "LIVE/Updated live"). Risk register R8/R10 + FE §8 both flag these as must-remove. No `GET /api/stats` exists yet to back real numbers. | `docs/FRONTEND_INTEGRATION.md` §8; mockup | During rebuild, drop the numbers or add a real `/api/stats`. Tracked as TODO, not yet actioned. |
| **FIX-7** | **Low** | No per-platform progress from the backend (`Job.to_dict()` emits only overall `progress`+`status`+`message`); the mockup's 4 animated platform rows are fiction. | `backend/queue.py` `Job`; FE doc §4 | FE should derive rows from `status`/`progress` (FE §4 option 1), OR BE adds `platform_status` to `Job`. Decision needed. |

No contradictions found in DB schema, consent wiring, or the API↔FE type contract — those are mutually consistent.

---

## 5. Open product / legal DECISIONS for the founder

1. **Scraping model (existential).** Per `legal/LEGAL_RISK_REGISTER.md` R1–R4: hitting platform internal/mobile APIs via headless Steel Browser carries simultaneous criminal (IT Act s.66 cognizable — personal/founder arrest exposure; Copyright s.65A), contract (ToS), and database-copyright/injunction risk. **Engineering cannot make this lawful.** Decide: pivot to official partner/affiliate APIs or licensed feeds vs. proceed on counsel's written risk acceptance.
2. **Lawyer review before launch.** Both legal docs are **templates with `[SQUARE BRACKET]` placeholders** and a "NOT LEGAL ADVICE" banner. A qualified Indian advocate must review DPDP/CPA/IP and verify all section numbers/prescribed periods against MeitY text. **Hard gate.**
3. **No bot-protection circumvention rule.** Make "if a control blocks the bot, stop" an engineering hard rule (R2) — confirm scrapers comply.
4. **Hosting / data residency.** Prefer India-region hosting (R7/R13/s.16). Choose same-site front+API host to make the cookie flow work without `SameSite=None` (FIX-1/FIX-2). Fill `[HOSTING PROVIDER]`/`[BROWSER-AUTOMATION VENDOR]` in Privacy Policy §10 and sign DPAs.
5. **Retention.** `data_retention_days=180` is set but **no sweep job deletes/anonymises expired rows**. Reconcile 180-day app retention with any mandatory log-retention (R7) and build the eraser. Decide final periods with counsel.
6. **Keep BigBasket / ETA fields?** All 4 platforms (incl. BigBasket) are scraped and `PlatformResult.eta` exists. Decide whether ETA is reliable/worth displaying (stale ETAs feed the disparagement risk R10) and whether BigBasket coverage justifies inclusion.
7. **Entity / consumer obligations.** Likely an "e-commerce entity" (R9): appoint India-resident nodal person + consumer Grievance Officer, display legal name/address/contact, 48-hr ack. Founder + counsel decision.
8. **Trademark presentation.** Use plain monochrome word-marks only — no logos/brand colours (R10). The mockup's brand-colour chips (`P_COLORS`) need a decision vs. the risk register.
9. **Children / 18+ positioning** (R6) — confirm age-gate sufficiency with counsel.

---

## 6. How to run

**Prerequisites:** Python 3.11+, Steel Browser reachable at the CDP endpoint (default `http://127.0.0.1:9423`).

```bash
# 1. Install deps
pip install -r requirements.txt
playwright install chromium

# 2. Env (copy and edit)
cp backend/.env.example backend/.env      # or .env at repo root
#   key vars: DATABASE_URL, SECRET_KEY (CHANGE in prod), CDP_URL,
#   CORS_ORIGINS (set explicit origin — see FIX-1), COOKIE_SECURE, TRUST_PROXY,
#   POLICY_VERSION, TERMS_VERSION, DATA_RETENTION_DAYS, WORKER_COUNT, QUEUE_MAX_SIZE

# 3. Database
#   Dev: tables auto-create on startup via init_db() (sqlite).
#   Prod / migrations (recommended): Alembic reads DATABASE_URL from env.
export DATABASE_URL="sqlite+aiosqlite:///./kartcompare.db"   # or postgresql+asyncpg://...
alembic upgrade head

# 4. Start backend (lifespan inits DB + launches WORKER_COUNT workers)
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
#   Health: GET http://localhost:8000/health  → {"status":"ok"}

# Docker alternative
docker compose up   # see docker-compose.yml / Dockerfile
```

**Frontend:** not yet built. Scaffold per `docs/FRONTEND_INTEGRATION.md` (Next.js App Router or Vite+React; the `frontend/` dir has a Vite skeleton). Set `NEXT_PUBLIC_API_BASE_URL`/`NEXT_PUBLIC_WS_BASE_URL` (or `VITE_*`) and use `credentials:'include'` on every call.

> **Reminder:** `init_db()` (create_all) and `alembic upgrade head` both target the same `Base.metadata`. Use one consistently — prefer Alembic in prod; `init_db` is a dev convenience.
