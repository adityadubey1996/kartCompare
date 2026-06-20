# Graph Report - .  (2026-06-20)

## Corpus Check
- 38 files · ~32,442 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 206 nodes · 326 edges · 15 communities detected
- Extraction: 79% EXTRACTED · 21% INFERRED · 0% AMBIGUOUS · INFERRED: 68 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## God Nodes (most connected - your core abstractions)
1. `Base` - 17 edges
2. `JobStatus` - 12 edges
3. `Job` - 10 edges
4. `CompareRequest` - 9 edges
5. `PlatformResult` - 8 edges
6. `PlatformCoverage` - 8 edges
7. `ItemRow` - 8 edges
8. `CartTotals` - 8 edges
9. `CompareResult` - 8 edges
10. `Async job queue + in-memory job store for KartCompare scrape jobs.` - 7 edges

## Surprising Connections (you probably didn't know these)
- `Alembic migration environment for KartCompare (async-aware).  Reads DATABASE_URL` --uses--> `Base`  [INFERRED]
  alembic/env.py → backend/db/session.py
- `Run migrations in 'offline' mode (emit SQL without a DBAPI connection).` --uses--> `Base`  [INFERRED]
  alembic/env.py → backend/db/session.py
- `Configure context with a live connection and run the migrations.` --uses--> `Base`  [INFERRED]
  alembic/env.py → backend/db/session.py
- `Create an async engine and run migrations within an async context.` --uses--> `Base`  [INFERRED]
  alembic/env.py → backend/db/session.py
- `Entry point for 'online' migrations using the async engine.` --uses--> `Base`  [INFERRED]
  alembic/env.py → backend/db/session.py

## Communities

### Community 0 - "Community 0"
Cohesion: 0.09
Nodes (31): connect_steel(), dedup(), desktop_context(), mobile_context(), Shared browser context helpers and types., Connect Playwright to Steel Browser over CDP, working around Steel's     port-le, iPhone 14 context with geolocation., Desktop Chrome context. (+23 more)

### Community 1 - "Community 1"
Cohesion: 0.1
Nodes (6): getConsent(), getJob(), getLegal(), json(), postConsent(), submitCompare()

### Community 2 - "Community 2"
Cohesion: 0.19
Nodes (25): BaseModel, Enum, KartCompare FastAPI application., WebSocket stream — sends status updates until the job completes or fails., Submit a Blinkit share link + location for price comparison.      Requires a pri, CartTotals, CompareResult, ItemRow (+17 more)

### Community 3 - "Community 3"
Cohesion: 0.1
Nodes (18): build_comparison(), _guarded(), parse_blinkit_cart(), _platform_entry(), Coordinator — runs platform scrapers in parallel, matches results to cart items., Build per-item rows. Savings only when ≥2 platforms have confident prices., Compute coverage-aware cart totals and savings.      A platform total is only co, Run a scraper coroutine under the shared semaphore. (+10 more)

### Community 4 - "Community 4"
Cohesion: 0.12
Nodes (13): BaseHTTPMiddleware, BaseSettings, App configuration loaded from environment variables., Settings, submit_compare(), ws_job_status(), anonymise_ip(), _extract_client_ip() (+5 more)

### Community 5 - "Community 5"
Cohesion: 0.21
Nodes (13): complete_compare_request(), create_compare_request(), get_latest_consent(), _new_id(), Persistence helpers bridging request context and the DB models.  All functions t, Mark the compare request for ``job_id`` finished (done/failed).      Returns the, Append an immutable consent record for the guest., Return the most recent consent record for the guest, if any. (+5 more)

### Community 6 - "Community 6"
Cohesion: 0.24
Nodes (10): match_score(), _parse_pack_tokens(), parse_price(), pick_best_match(), Product matching heuristics for cart-item → search-result alignment., Extract pack-size hints like 500ml, 1l, 250g from cart quantity text., Score how well a search result matches the Blinkit cart line item (0–1)., Return the best product match and its confidence score. (+2 more)

### Community 7 - "Community 7"
Cohesion: 0.28
Nodes (8): get_privacy(), get_terms(), get_versions(), Legal document endpoints — serve Terms & Privacy markdown + versions.  Markdown, Return the Terms of Service markdown + its version., Return the Privacy Policy markdown + its version., Return the current legal document versions for consent checks., _read_legal()

### Community 8 - "Community 8"
Cohesion: 0.28
Nodes (7): _extract_cart_items(), parse_cart(), Blinkit scraper — product search + cart parsing from share link., Search Blinkit for a product query at the given location., Pull item list from assist_waiting_for_payment response objects., Load a Blinkit share link and return the list of cart items.      Each item: {na, search()

### Community 9 - "Community 9"
Cohesion: 0.32
Nodes (7): ConsentIn, ConsentStatus, get_consent(), post_consent(), Consent endpoints (DPDP).  ``POST /api/consent`` records the guest's accept/decl, Record a consent decision for the current guest., Return the latest consent status for the current guest.

### Community 10 - "Community 10"
Cohesion: 0.4
Nodes (5): _parse_cards(), Swiggy Instamart scraper — search/v2 API., Extract products from Swiggy search/v2 card tree.      cards[].card.card is Grid, Search Swiggy Instamart. Uses desktop UA — mobile triggers app redirect., search()

### Community 11 - "Community 11"
Cohesion: 0.4
Nodes (3): Zepto scraper — bff-gateway search API., Search Zepto for a product query., search()

### Community 12 - "Community 12"
Cohesion: 0.4
Nodes (3): BigBasket BB Now scraper — listing-svc/v2/products API., Search BigBasket BB Now for a product query., search()

### Community 13 - "Community 13"
Cohesion: 0.5
Nodes (1): initial schema  Revision ID: e08d405b8ba5 Revises:  Create Date: 2026-06-20 08:2

### Community 14 - "Community 14"
Cohesion: 1.0
Nodes (0): 

## Knowledge Gaps
- **50 isolated node(s):** `App configuration loaded from environment variables.`, `Guest-context middleware for KartCompare.  On every request this middleware:   *`, `Coarsen an IP: zero the last IPv4 octet or the last 80 bits of IPv6.      Return`, `Attach guest identity + (anonymised) network context to each request.`, `Legal document endpoints — serve Terms & Privacy markdown + versions.  Markdown` (+45 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 14`** (1 nodes): `vite.config.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CompareRequest` connect `Community 0` to `Community 2`?**
  _High betweenness centrality (0.175) - this node is a cross-community bridge._
- **Why does `Base` connect `Community 0` to `Community 3`?**
  _High betweenness centrality (0.116) - this node is a cross-community bridge._
- **Why does `Guest` connect `Community 0` to `Community 2`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `Base` (e.g. with `Guest` and `CompareRequest`) actually correct?**
  _`Base` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `JobStatus` (e.g. with `Job` and `Async job queue + in-memory job store for KartCompare scrape jobs.`) actually correct?**
  _`JobStatus` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 6 inferred relationships involving `Job` (e.g. with `CartTotals` and `CompareResult`) actually correct?**
  _`Job` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Are the 5 inferred relationships involving `CompareRequest` (e.g. with `KartCompare FastAPI application.` and `Submit a Blinkit share link + location for price comparison.      Requires a pri`) actually correct?**
  _`CompareRequest` has 5 INFERRED edges - model-reasoned connections that need verification._