# KartCompare — Frontend Integration Plan

Turning the approved Claude Design mockup (`/tmp/kartcompare_template.html`, 3 screens: landing / loading / results) into a real, deployable frontend wired to the existing FastAPI backend.

This doc is the build plan. It preserves the exact visual styling from the mockup (the inline styles port over verbatim), wires the screens to the real `POST /api/compare` → `job_id` → WebSocket flow, and adds the consent gate, geolocation, mobile layout, and honest copy that the mockup lacks.

---

## 1. Why the Claude Design runtime can't ship as-is

The decoded mockup is **not deployable HTML**. It is a Claude Design artifact that depends on a proprietary client runtime:

- **`<x-dc>` / `<sc-if>` / `<sc-for>` custom elements** — these are not standard HTML or web components. They are interpreted by a runtime loaded from `<script src="d79f7956-104b-4da5-9a26-c7c7ab95fcf4">` (an opaque, non-public bundle). Without that bundle, `sc-if`/`sc-for` render nothing.
- **`{{ ... }}` mustache bindings** — every dynamic value (`{{ url }}`, `{{ progressBarStyle }}`, `{{ platformCards }}`) is resolved by the runtime's template layer, not by the browser. They are literal text to a normal browser.
- **`class Component extends DCLogic`** in `<script type="text/x-dc">` — `DCLogic` is the runtime's base class (React-like `setState`, `renderVals`, lifecycle). It is never defined in the file; it ships inside the opaque bundle. The script `type="text/x-dc"` means the browser does not execute it at all.
- **Fonts and the runtime are referenced by UUID placeholders** (`url("c8d86dbb-...")`, `<script src="d79f...">`) — these are asset IDs internal to Claude Design's CDN, not real URLs. They 404 anywhere else.
- **All data is hardcoded** — `ITEMS`, `TOTALS`, `CHEAPEST`, `SAVINGS`, and the fake loading schedule (`sched`) are mock constants. There is no network layer; the "loading" is a scripted `setTimeout` timeline, not a real job.

**What we keep:** the visual design — the inline CSS, color tokens, the `<style>` block (keyframes `blobFloat*`, `pulse`, `confettiFall`, `chipScroll`, `shimmerMove`, `winnerPop`, `fadeSlideUp`), the layout, the three-screen structure, and the interaction logic in `DCLogic` (count-up animation, staggered row reveal, confetti, copy button). All of this translates 1:1 into React components.

**What we rebuild:** the `<x-dc>`/`<sc-*>`/`{{ }}` runtime → real JSX with `useState`/conditional rendering/`.map()`; the hardcoded `ITEMS`/scripted `sched` → real API + WebSocket data; the placeholder fonts → Google Fonts (`Inter`, `Plus Jakarta Sans`, `JetBrains Mono`) loaded normally.

---

## 2. Recommended stack — Next.js (App Router, TypeScript, Tailwind)

**Recommendation: Next.js 14+ (App Router) + TypeScript + Tailwind CSS.**

Rationale:
- **App Router routes map cleanly to the pages we need**: `/` (landing+loading+results SPA flow), `/terms`, `/privacy`. The legal pages are static-ish content rendered from backend markdown — Next server components fetch and render them with zero client JS.
- **TypeScript** lets us mirror the Pydantic v2 schemas (`CompareResult`, `ItemRow`, `PlatformResult`, `JobStatusResponse`) as exact types, so the WS payload and result rendering are type-checked against the real contract.
- **Tailwind** — the mockup is heavily inline-styled with a fixed token set (bg `#0D0F14`, accent `#22C55E`, etc.). We lift those into `tailwind.config.ts` theme tokens once, then the per-element styles port either as Tailwind classes or as inline `style={{}}` (inline is fine — it preserves the design verbatim with zero risk of drift). Tailwind also gives us the `md:` breakpoint for the required mobile card layout.
- **Cookies/consent work out of the box** — the backend sets an httpOnly `kc_guest` cookie. With `fetch(..., { credentials: 'include' })` from the browser, Next handles this natively; no SSR cookie forwarding is needed because all consent/compare calls are client-side.
- **Deploy target**: Vercel (first-class Next host) or any Node host / static export + separate Node for the few server routes. The app is mostly a client SPA, so even a static export behind a CDN works if we drop the server-rendered legal pages in favor of client fetch.

**Alternative (lightweight): Vite + React + TypeScript + Tailwind.**
- Pick this if you want a pure SPA with no Node server in production (deploy as static files to S3/CloudFront/Netlify/GitHub Pages).
- Trade-off: no server components, so `/terms` and `/privacy` fetch the backend markdown **client-side** (a brief spinner) instead of being server-rendered. SEO on legal pages is weaker, but for a utility app that is acceptable.
- Everything else (component tree, API client, WS handling, consent gate, geolocation) is identical between the two stacks — only routing and the legal-page fetch location differ.
- Use `react-router-dom` for `/`, `/terms`, `/privacy`; use `import.meta.env.VITE_*` instead of `process.env.NEXT_PUBLIC_*`.

The rest of this doc is written for the Next.js option, calling out Vite differences where they matter.

---

## 3. Component tree (mockup → real components)

Preserve the exact styling: each component below carries over the inline styles from the corresponding mockup section. Color tokens go into `tailwind.config.ts` and a shared `tokens.ts`.

```
app/
  layout.tsx                 # <html>/<body> bg #0D0F14, font links, <AmbientBlobs/>, <ConsentGate/>
  page.tsx                   # the SPA: owns `screen` state ('landing'|'loading'|'results')
  terms/page.tsx             # renders GET /api/legal/terms markdown
  privacy/page.tsx           # renders GET /api/legal/privacy markdown

components/
  AmbientBlobs.tsx           # the 3 fixed radial-gradient blobs (mockup lines 584-589) — pure CSS, always on
  ConsentGate.tsx            # blocking consent banner (see §6); gates the Compare CTA

  landing/
    Landing.tsx              # nav + hero wrapper (mockup LANDING SCREEN, lines 591-696)
    Navbar.tsx               # logo "K" + wordmark + "LIVE · 4 PLATFORMS" pill (596-605)
    PlatformChips.tsx        # 4 brand chips Blinkit/Zepto/Swiggy/BigBasket (611-628)
    Hero.tsx                 # headline + subcopy (630-639)
    ShareInput.tsx           # URL input w/ Blinkit "B" icon + focus glow + paste-autosubmit (642-650, inputStyle 1283-1296)
    LocationPicker.tsx       # 📍 toggle + collapsed lat/lon row + "Auto" geo button (652-666) — see §5
    CompareButton.tsx        # shimmer CTA (668-671) — disabled until consent (see §6)
    SocialProofStrip.tsx     # bottom strip — REWRITE for honesty (see §8) (680-693)

  loading/
    Loading.tsx              # loading card wrapper + back button (698-776)
    OverallProgress.tsx      # green progress bar + "{progress}%" (712-719) ← real job.progress
    PlatformProgressRow.tsx  # one row per platform: badge, bar, dot, status label (724-762)
    ItemChipMarquee.tsx      # scrolling item chips at bottom (770-773, makeChipsEl 1181-1195)

  results/
    Results.tsx              # results wrapper (778-953)
    WinnerBanner.tsx         # sticky top banner: 🏆 cheapest, ₹savings, LIVE, New cart, Share (782-807)
    CartTotalCard.tsx        # one of 4 platform total cards; winner gets gold border (812-836, makePlatformCards 1221-1242)
    ItemTable.tsx            # desktop: sticky header + grid rows (839-936) — see §7 for mobile
    ItemTableHeader.tsx      # sticky 5-col header (842-861)
    ItemRow.tsx              # one item: name/emoji/qty + 4 PriceCells + saving chip (864-934, makeItemRows 1244-1278)
    ItemCardMobile.tsx       # <768px card-per-item replacement (see §7)
    PriceCell.tsx            # price + cheapest underline + OOS badge (one platform cell)
    SavingsChip.tsx          # "Save ₹X on Platform" green chip (874-878)
    Confetti.tsx             # confetti burst when savings ≥ 100 (947-950, makeConfettiEl 1197-1219)
    Footer.tsx               # "Prices verified live…" note (938-943) — REWRITE for honesty (see §8)

hooks/
  useCompareJob.ts           # orchestrates POST → WS → result; owns screen transitions (see §4)
  useGeolocation.ts          # browser Geolocation API → {lat, lon} (see §5)
  useConsent.ts              # GET/POST /api/consent (see §6)

lib/
  api.ts                     # typed API client (see §4)
  types.ts                   # TS mirror of Pydantic schemas
  tokens.ts                  # color/spacing tokens lifted from the mockup
  platforms.ts               # P_NAMES/P_COLORS/P_TEXT/P_INIT maps (mockup 1027-1030)
```

**State ownership** (replaces `DCLogic.state`): `page.tsx` holds `screen`; `useCompareJob` holds `progress`, `status`, `message`, `result`, `error`. The mockup's `animatedTotals`, `revealedItems`, `showConfetti`, `copied` become local component state in `Results`/`CartTotalCard`/`ItemRow` (the count-up, stagger, confetti, copy logic from `showResults()` lines 1127-1158 port directly into `useEffect`s).

**Platform maps** (`lib/platforms.ts`) — lift verbatim from mockup lines 1027-1030:
```ts
export const P_NAMES = { blinkit:'Blinkit', zepto:'Zepto', swiggy:'Swiggy', bigbasket:'BigBasket' } as const;
export const P_COLORS = { blinkit:'#F9E000', zepto:'#8B5CF6', swiggy:'#FC8019', bigbasket:'#84CC16' } as const;
export const P_TEXT  = { blinkit:'#1a1a1a', zepto:'#fff', swiggy:'#fff', bigbasket:'#1a1a1a' } as const;
export const P_INIT  = { blinkit:'B', zepto:'Z', swiggy:'S', bigbasket:'BB' } as const;
export const PLATFORM_ORDER = ['blinkit','zepto','swiggy','bigbasket'] as const;
```

---

## 4. Real data flow: POST → job_id → WS → render

### Backend contract (verified against `backend/main.py` + `backend/models.py`)

- `POST /api/compare` body `{ share_url: string, lat: number, lon: number }` → **202** `{ job_id, status, message }` (`JobResponse`). After the BE consent change: **403** `{ detail: { code: 'consent_required' } }` if no prior accepted consent. **503** if the queue is full.
- `GET /api/jobs/{job_id}` → `JobStatusResponse` (poll fallback).
- `WS /ws/jobs/{job_id}` → repeatedly sends **`JobStatusResponse` as JSON** every ~1s until `status` is `done` or `failed`, then closes. If the job id is unknown it sends `{ "error": "Job not found" }` and closes.

**`JobStatusResponse` shape (the WS message):**
```ts
{
  job_id: string;
  status: 'pending' | 'parsing' | 'searching' | 'done' | 'failed';
  progress: number;          // 0-100, OVERALL only
  message: string;           // human status line — drives the loading subtitle
  result: CompareResult | null;  // populated only when status === 'done'
  error: string | null;          // populated when status === 'failed'
}
```

**`CompareResult`:**
```ts
{
  items: ItemRow[];
  totals: { blinkit: number|null; zepto: number|null; swiggy: number|null; bigbasket: number|null };
  cheapest_platform: string | null;
  total_savings: number;
}
// ItemRow: { item_name, quantity_desc, qty, prices: Record<platform, PlatformResult|null>, cheapest: string|null, savings: number }
// PlatformResult: { name, price: string, mrp: string, quantity: string, in_stock: boolean, eta: string, platform: string }
```

> ⚠️ **Critical schema mismatch vs the mockup.** The mockup's mock data uses numeric prices (`price: 114`) and a per-item `emoji`. The real `PlatformResult.price` / `.mrp` are **strings** (e.g. `"₹114"`, already currency-formatted by the scraper) and there is **no `emoji` field**. The frontend must:
> - render `prices[p].price` as-is (string), not prepend `₹` (it may already contain it — normalize defensively);
> - derive the emoji client-side (a name→emoji lookup or a generic 🛒 fallback), since the backend doesn't supply one;
> - treat `prices[p]` as possibly `null` (item not found on that platform) → render as OOS/`—`, distinct from `in_stock: false`.

### `lib/types.ts` (TS mirror)

```ts
export type Platform = 'blinkit' | 'zepto' | 'swiggy' | 'bigbasket';
export type JobStatus = 'pending' | 'parsing' | 'searching' | 'done' | 'failed';

export interface PlatformResult {
  name: string; price: string; mrp: string; quantity: string;
  in_stock: boolean; eta: string; platform: string;
}
export interface ItemRow {
  item_name: string; quantity_desc: string; qty: number;
  prices: Partial<Record<Platform, PlatformResult | null>>;
  cheapest: string | null; savings: number;
}
export interface CompareResult {
  items: ItemRow[];
  totals: Record<Platform, number | null>;
  cheapest_platform: string | null;
  total_savings: number;
}
export interface JobStatusResponse {
  job_id: string; status: JobStatus; progress: number; message: string;
  result: CompareResult | null; error: string | null;
}
export interface CompareSubmit { share_url: string; lat: number; lon: number; }
export interface JobResponse { job_id: string; status: JobStatus; message: string; }
export interface ConsentStatus { accepted: boolean; policy_version?: string; terms_version?: string; }
```

### `lib/api.ts` (typed client sketch)

```ts
const BASE = process.env.NEXT_PUBLIC_API_BASE_URL!;   // e.g. https://api.kartcompare.app
const WS_BASE = process.env.NEXT_PUBLIC_WS_BASE_URL!;  // e.g. wss://api.kartcompare.app

// credentials:'include' on EVERY call so the kc_guest cookie is sent/received.
const opts = (init: RequestInit = {}): RequestInit => ({
  credentials: 'include',
  headers: { 'Content-Type': 'application/json', ...(init.headers ?? {}) },
  ...init,
});

export class ConsentRequiredError extends Error { code = 'consent_required'; }

export async function submitCompare(body: CompareSubmit): Promise<JobResponse> {
  const r = await fetch(`${BASE}/api/compare`, opts({ method: 'POST', body: JSON.stringify(body) }));
  if (r.status === 403) {
    const d = await r.json().catch(() => ({}));
    if (d?.detail?.code === 'consent_required' || d?.code === 'consent_required') throw new ConsentRequiredError('Consent required');
  }
  if (r.status === 503) throw new Error('Server busy — please retry');
  if (!r.ok) throw new Error(`compare failed: ${r.status}`);
  return r.json();
}

export async function getConsent(): Promise<ConsentStatus> {
  const r = await fetch(`${BASE}/api/consent`, opts());
  if (!r.ok) return { accepted: false };
  return r.json();
}

export async function postConsent(accepted: boolean): Promise<void> {
  const r = await fetch(`${BASE}/api/consent`, opts({ method: 'POST', body: JSON.stringify({ accepted }) }));
  if (!r.ok) throw new Error(`consent failed: ${r.status}`);
}

export async function getLegal(kind: 'terms' | 'privacy'): Promise<string> {
  const r = await fetch(`${BASE}/api/legal/${kind}`, opts());   // returns markdown
  return r.text();
}
```

### `hooks/useCompareJob.ts` (POST → WS → result orchestration)

```ts
export function useCompareJob() {
  const [screen, setScreen] = useState<'landing'|'loading'|'results'>('landing');
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState<JobStatus>('pending');
  const [message, setMessage] = useState('');
  const [result, setResult] = useState<CompareResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const wsRef = useRef<WebSocket | null>(null);

  const start = useCallback(async (body: CompareSubmit) => {
    setScreen('loading'); setProgress(0); setStatus('pending'); setError(null); setResult(null);
    let job: JobResponse;
    try { job = await submitCompare(body); }
    catch (e) {
      if (e instanceof ConsentRequiredError) { /* surface consent gate */ setScreen('landing'); throw e; }
      setError((e as Error).message); setStatus('failed'); return;
    }

    const ws = new WebSocket(`${WS_BASE}/ws/jobs/${job.id}`);
    wsRef.current = ws;
    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.error) { setError(msg.error); setStatus('failed'); ws.close(); return; }
      const p = msg as JobStatusResponse;
      setProgress(p.progress); setStatus(p.status); setMessage(p.message);
      if (p.status === 'done') { setResult(p.result); setScreen('results'); ws.close(); }
      if (p.status === 'failed') { setError(p.error ?? 'Comparison failed'); ws.close(); }
    };
    ws.onerror = () => startPollingFallback(job.id);   // see note below
    ws.onclose = () => { wsRef.current = null; };
  }, []);

  const reset = useCallback(() => { wsRef.current?.close(); setScreen('landing'); /* clear state */ }, []);
  useEffect(() => () => wsRef.current?.close(), []);   // cleanup on unmount

  return { screen, progress, status, message, result, error, start, reset };
}
```

**Per-platform progress note.** The backend WS emits **only overall `progress` (0-100) + a coarse `status` enum + a `message` string** — it does NOT send per-platform percentages or "found N items" counts. The mockup's 4 animated platform rows (`platformStatuses`) are pure fiction driven by `sched`. Two honest options:

- **Recommended:** derive each `PlatformProgressRow` state from `status` + `progress`: all rows show "Waiting" while `pending`/`parsing`, flip to "Searching…" (animated dot) during `searching`, and flip to "✓ Done" when `status === 'done'` (or read the per-platform presence from `result.totals[p] != null` at the end). Keep the visual treatment; just stop pretending we know per-platform timing.
- **Or extend the backend** (separate task): have `Job` carry a `platform_status` dict and emit it in `to_dict()`. Out of scope for the frontend task — flag to the BE agent if real per-platform progress is desired.

**WS reconnect / fallback.** If the WS fails to open or drops before `done`, fall back to polling `GET /api/jobs/{job_id}` every 1.5s until terminal. Implement `startPollingFallback(job_id)` for resilience (mobile networks, proxies that kill idle sockets).

**Paste-autosubmit** (mockup `onPaste`, lines 1312-1318): on paste of a string containing `blinkit`, set the URL and call `start()` after geolocation resolves — but only if consent is already granted; otherwise open the consent gate first.

---

## 5. Geolocation capture → lat/lon

The backend requires `lat`/`lon` on every compare. The mockup already has a **manual fallback** (collapsible lat/lon inputs + "Auto" button, lines 660-666). Wire it to the real browser API.

`hooks/useGeolocation.ts`:
```ts
export function useGeolocation() {
  const [coords, setCoords] = useState<{lat:number; lon:number} | null>(null);
  const [state, setState] = useState<'idle'|'prompting'|'granted'|'denied'|'unavailable'>('idle');

  const request = useCallback(() => new Promise<{lat:number;lon:number}>((resolve, reject) => {
    if (!('geolocation' in navigator)) { setState('unavailable'); return reject(new Error('no geolocation')); }
    setState('prompting');
    navigator.geolocation.getCurrentPosition(
      (pos) => { const c = { lat: pos.coords.latitude, lon: pos.coords.longitude };
                 setCoords(c); setState('granted'); resolve(c); },
      (err) => { setState(err.code === err.PERMISSION_DENIED ? 'denied' : 'unavailable'); reject(err); },
      { enableHighAccuracy: false, timeout: 8000, maximumAge: 300000 }
    );
  }), []);

  return { coords, state, request };
}
```

Flow in `LocationPicker`:
1. On "Compare" (or the 📍 "Auto" button), call `request()`.
2. **Granted** → use returned `{lat, lon}`; show "Detected: Delhi NCR" style label (the mockup's "Auto-detecting" pill).
3. **Denied / unavailable** → auto-expand the manual lat/lon row (mockup `locationExpanded`) and require the user to enter coordinates (validate: lat −90..90, lon −180..180). The "Auto" button retries `request()`.
4. Don't block the landing render on geolocation — request it lazily at compare time so we don't trigger a permission prompt on first paint.

> Privacy: geolocation is collected only to run the comparison (region-specific pricing/availability). This purpose must be stated in the consent copy and privacy policy (§6, DPDP alignment). Do not persist precise coords in the browser; pass them to `/api/compare` and forget them.

---

## 6. Consent gate (blocking) + legal pages

The backend now **requires a prior accepted consent** before `POST /api/compare` (else 403 `consent_required`), and records a `ConsentRecord` with `policy_version`/`terms_version`. The frontend must gate compare behind consent.

`hooks/useConsent.ts` + `ConsentGate.tsx`:
1. On app mount, call `GET /api/consent`. (This also mints the `kc_guest` cookie via `GuestContextMiddleware` if absent — so the very first call establishes the guest identity. Must use `credentials:'include'`.)
2. If `accepted === false` (or versions don't match current), render a **blocking banner** (bottom sheet on mobile, anchored bar on desktop) over the landing screen:
   - Short plain-language summary of what's collected and why: *"To compare prices we process your location (lat/lon), a randomly-assigned guest ID stored in a cookie, your IP address, and the cart link you paste. We keep comparison records for up to 180 days."*
   - Links to **`/terms`** and **`/privacy`** (open in same tab or modal).
   - **"Accept & continue"** button → `POST /api/consent { accepted: true }` → on success, dismiss banner and enable the Compare CTA.
   - A "Decline" path leaves the CTA disabled (compare cannot proceed); explain why.
3. **The Compare button is disabled / intercepts clicks until consent is granted.** Belt-and-suspenders: even if the UI is bypassed, the backend returns 403 and the client re-opens the gate (`ConsentRequiredError` in `submitCompare`).
4. Re-prompt if `policy_version`/`terms_version` from `GET /api/legal/versions` differs from what the user last accepted (returned by `GET /api/consent`).

**Legal pages** — `app/terms/page.tsx` and `app/privacy/page.tsx`:
- Next (recommended): **server component** fetches `GET /api/legal/terms` / `/privacy` (markdown) at request time and renders it with a markdown renderer (`react-markdown` or `marked` + sanitize). Style the prose to match the dark theme (`#0D0F14` bg, `#F1F5F9` text, `#22C55E` links).
- Vite alternative: fetch the markdown **client-side** in a `useEffect`, render with `react-markdown`.
- `GET /api/legal/versions` surfaces the current `policy_version`/`terms_version` for the consent re-prompt check and a small "Last updated" line on each page.

> The legal markdown lives at `/Users/aditya/kartcompare/legal/*.md` (currently **empty** — the BE/legal agent must populate `terms.md` and `privacy.md`). The privacy doc and the consent copy must agree on the DPDP data inventory: guest-id cookie, lat/lon, IP (raw + anonymized), user-agent, share URL, derived city, comparison results; purpose limitation; 180-day default retention; user rights.

---

## 7. Mobile responsive — card-per-item below 768px

The mockup uses a **fixed 5-column CSS grid** (`grid-template-columns:1fr 145px 145px 145px 145px`, lines 843 & 1249) for both the sticky header and every item row. That is `~1fr + 580px` — it overflows hard on phones. The design prompt explicitly requires a **card-per-item layout < 768px**.

Implementation:
- Keep the desktop grid (`ItemTable` + `ItemRow`) for `≥768px` (Tailwind `md:` and up).
- Render `ItemCardMobile` for `<768px` (default). Each card:
  - Item header: emoji + name + `quantity_desc × qty` (reuse the styling from mockup lines 868-873).
  - The cheapest platform pinned to the top of the card with the green treatment + the `SavingsChip`.
  - The remaining 3 platforms stacked vertically: `PlatformBadge` + price (monospaced) + OOS badge where `in_stock === false` or `prices[p] == null`.
  - Reuse `PriceCell`/`SavingsChip`/`PlatformBadge` — same tokens, different arrangement.
- The 4 `CartTotalCard`s: switch from `repeat(4,1fr)` to `grid-template-columns:1fr 1fr` (2×2) below 768px, or a horizontal scroll-snap row. The winner card keeps its gold border.
- `WinnerBanner`: collapse the horizontal detail row into a stacked compact layout (cheapest name + savings) below 768px; keep it sticky.
- Switch via Tailwind responsive classes (`hidden md:grid` / `md:hidden`) so both render paths share components and tokens, never CSS drift.

The design prompt also mentions a tablet (768–1023px) horizontal-scroll table with a sticky item column — optional polish; the `md:` desktop grid inside an `overflow-x-auto` wrapper covers it.

---

## 8. Remove / make honest the fake social proof

The mockup ships **fabricated trust numbers** that we must not ship as-is (the design prompt itself says "No fake ratings or ads — trust is everything"):

- **"12,430 carts compared"** (lines 683-684) — invented.
- **"₹847 avg saved per order"** (lines 686-688) — invented.
- **"LIVE · 4 PLATFORMS"** / **"Updated live"** (lines 603, 690-692) — implies real-time freshness we don't guarantee.
- Results footer **"Prices verified live · Delivery available across Delhi NCR from all 4 platforms"** (lines 940-943) — overclaims coverage/freshness.

Fix (`SocialProofStrip.tsx`, `Footer.tsx`, `Navbar.tsx`):
- **Option A (preferred): make them real.** If/when the DB logs comparisons (`CompareRequest` rows exist), add a backend `GET /api/stats` returning `{ carts_compared, avg_savings }` computed from real data, and render those. Until that endpoint exists, do **not** show the numbers.
- **Option B (until stats are real): replace with honest, non-numeric copy.** E.g. "Compares Blinkit, Zepto, Swiggy Instamart & BigBasket" / "Prices fetched at comparison time — not stored as a price feed" / "Coverage varies by location and platform availability." Keep the "4 platforms" factual badge (it's true) but drop "LIVE/Updated live" unless we genuinely re-fetch.
- Results footer: state the truth — "Prices fetched at the time of this comparison. Availability and delivery vary by location and platform." Remove the hardcoded "Delhi NCR / all 4 platforms" guarantee.

---

## 9. Env / CORS / deploy notes

**Frontend env vars:**
```
# Next.js (.env.local / Vercel env) — must be NEXT_PUBLIC_* to reach the browser
NEXT_PUBLIC_API_BASE_URL=https://api.kartcompare.app
NEXT_PUBLIC_WS_BASE_URL=wss://api.kartcompare.app
# Vite equivalent: VITE_API_BASE_URL / VITE_WS_BASE_URL
```
Derive `WS_BASE` from `API_BASE` if you prefer (`https→wss`, `http→ws`), but keep them explicit to support split hosting.

**CORS (backend `config.py` `cors_origins`, applied in `main.py` `CORSMiddleware`):**
- `cors_origins` currently defaults to `["*"]`. **`allow_origins=["*"]` is incompatible with `allow_credentials=True`** (browsers reject credentialed requests against a wildcard origin). Since we send the `kc_guest` cookie with `credentials:'include'`, the backend **must** set `cors_origins` to the **explicit frontend origin(s)**, e.g. `["https://kartcompare.app","http://localhost:3000"]`. Flag this to the BE agent — it's a hard blocker for the cookie flow.
- WebSocket connections are **not subject to CORS** the same way, but the WS host/scheme must match deployment (`wss://` behind TLS). Ensure the reverse proxy (nginx/Cloud Run/etc.) **forwards `Upgrade`/`Connection` headers** so `/ws/jobs/{id}` upgrades correctly.

**Cookie / SameSite implications (cross-origin):**
- The `kc_guest` cookie is httpOnly, `SameSite=Lax`, `secure=settings.cookie_secure`. **`SameSite=Lax` does NOT send the cookie on cross-site XHR/fetch.** If the frontend (`kartcompare.app`) and backend (`api.kartcompare.app`) are **different sites**, the consent/compare cookie won't be sent and consent will appear to never persist.
  - **Preferred fix: same site.** Serve the API under the **same registrable domain** (e.g. front at `kartcompare.app`, API at `api.kartcompare.app` — these are same-site, so `Lax` works and the cookie flows). A reverse proxy that mounts the API under `kartcompare.app/api` is even cleaner (truly same-origin, no CORS at all).
  - **If they must be cross-site** (different domains), the backend cookie needs **`SameSite=None; Secure`** (and HTTPS everywhere). That requires `cookie_secure=true` and a BE change to set `SameSite=None`. Flag to the BE agent. Note Safari/ITP may still partition or drop such cookies — same-site hosting avoids this class of bugs entirely.
- Always set `cookie_secure=true` (`COOKIE_SECURE=true`) and serve over HTTPS in production; keep `false` only for local `http://localhost` dev.

**Deploy shapes:**
- **Next.js → Vercel:** front on Vercel, FastAPI on Fly/Render/Cloud Run. Use a custom domain so API is same-site (`api.kartcompare.app`). Set `NEXT_PUBLIC_*` in Vercel env.
- **Same-origin reverse proxy (recommended for cookie simplicity):** one nginx/Caddy in front; `/` → Next/static, `/api` + `/ws` → FastAPI. No CORS, `SameSite=Lax` just works, WS upgrade handled by the proxy.
- **Vite static → CDN:** front on S3/CloudFront/Netlify; API separate. Same-site domain still required for the cookie.
- Set `trust_proxy=true` on the backend when behind a proxy (so `GuestContextMiddleware` reads the real client IP from `X-Forwarded-For`).

---

## 10. Phased build checklist

**Phase 0 — Scaffold & tokens**
- [ ] `create-next-app` (App Router, TS, Tailwind) — or Vite+React+TS+Tailwind.
- [ ] Lift color/spacing tokens + keyframes (`blobFloat*`, `pulse`, `confettiFall`, `chipScroll`, `shimmerMove`, `winnerPop`, `fadeSlideUp`) into `tailwind.config.ts` + `globals.css`.
- [ ] Load Google Fonts: Inter, Plus Jakarta Sans, JetBrains Mono.
- [ ] `lib/types.ts`, `lib/platforms.ts`, `lib/api.ts`, env wiring.

**Phase 1 — Static screens (no backend)**
- [ ] `AmbientBlobs`, `Navbar`, `Landing` (hero, chips, input, location, CTA) — port inline styles verbatim.
- [ ] `Loading` screen (card, overall progress, 4 platform rows, chip marquee).
- [ ] `Results` screen (winner banner, 4 total cards, item table) using mock data matching `CompareResult`.
- [ ] Port micro-interactions: count-up totals, staggered row reveal, confetti, copy button (from `showResults()`).

**Phase 2 — Live data flow**
- [ ] `useCompareJob`: POST `/api/compare` → open WS → drive screens from `JobStatusResponse`.
- [ ] Map real `CompareResult` into the table (handle string prices, null `prices[p]`, client-side emoji, OOS).
- [ ] WS error → polling fallback; loading subtitle from `message`; derive platform rows from `status`/`progress` (§4).
- [ ] `useGeolocation` wired into `LocationPicker` with manual fallback + validation.

**Phase 3 — Consent & legal**
- [ ] `GET /api/consent` on mount (mints `kc_guest`); blocking `ConsentGate`; disable CTA until accepted.
- [ ] `POST /api/consent` on accept; handle `403 consent_required` from compare by re-opening the gate.
- [ ] `/terms` + `/privacy` rendering backend markdown; version re-prompt via `/api/legal/versions`.

**Phase 4 — Mobile & honesty**
- [ ] `ItemCardMobile` + responsive total cards + responsive banner (`<768px`).
- [ ] Remove/replace fake social-proof numbers & overclaiming copy (§8).

**Phase 5 — Deploy hardening**
- [ ] Confirm backend `cors_origins` = explicit frontend origin (not `*`) — blocker for credentialed cookie.
- [ ] Same-site hosting (or `SameSite=None; Secure` if cross-site); `cookie_secure=true`; HTTPS; proxy WS upgrade; `trust_proxy=true`.
- [ ] `wss://` in prod; verify cookie round-trips and consent persists across reloads.

---

## Appendix — coordination flags for sibling agents

- **BE agent:** (1) `cors_origins` must become an explicit origin list, not `["*"]`, because we use credentialed cookies. (2) `403 consent_required` must carry a machine-readable code (`detail.code` or top-level `code`). (3) If cross-site hosting, cookie needs `SameSite=None; Secure`. (4) Optional: per-platform progress in `Job.to_dict()` and a `GET /api/stats` for honest social proof.
- **Legal agent:** populate `/Users/aditya/kartcompare/legal/terms.md` and `privacy.md`; keep the data inventory/retention/rights consistent with the consent banner copy (§6).
