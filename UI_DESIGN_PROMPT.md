# KartCompare — UI Design Prompt for Claude Design / v0 / Gamma

## Product Overview

**KartCompare** is a price comparison web app for Indian quick commerce platforms. The user pastes a Blinkit "Share Cart" link and their location, and within seconds sees a premium side-by-side breakdown of what the exact same cart would cost on Blinkit, Zepto, Swiggy Instamart, and BigBasket — per item and total.

**The UI is the entire product moat.** This must feel like a premium fintech or neobank app, not a comparison site.

---

## Visual Identity

**Design language:** Clean glassmorphism meets fintech precision. Think Revolut meets Zomato Pro. Dark-first.

**Color palette:**
- Background: `#0D0F14` (near-black)
- Surface cards: `#14171F` with white 5% opacity glass border
- Primary accent: `#22C55E` (money-green — used for savings, cheapest highlights, CTAs)
- Secondary accent: `#F97316` (warm orange — used for Blinkit branding touches)
- Text primary: `#F1F5F9`
- Text muted: `#64748B`
- Danger/OOS: `#EF4444`
- Gold/Winner highlight: Linear gradient `#F59E0B → #EAB308`

**Platform brand colors (use as accent chips/badges only):**
- Blinkit: `#F9E000` (yellow)
- Zepto: `#8B5CF6` (purple)
- Swiggy Instamart: `#FC8019` (orange)
- BigBasket: `#84CC16` (green)

**Typography:**
- Display headings: `Inter` or `Plus Jakarta Sans` — Bold, tight tracking
- Body: `Inter` — Regular, 14-15px
- Prices: `JetBrains Mono` or `Fira Code` — monospaced numbers for precise alignment
- All monetary values must be monospaced to prevent column-width jumping

**Borders/Glass:**
- Cards: `border: 1px solid rgba(255,255,255,0.06)`, `border-radius: 16px`, `backdrop-filter: blur(12px)`
- Interactive states: border brightens to `rgba(34,197,94,0.3)` on hover

---

## App Structure (3 states)

### State 1 — Landing / Input Screen

Full-viewport hero. Centered, clean, confident.

**Layout:**
```
[Logo + wordmark top-left]

[Hero section — vertically centered in 60vh]
  ├─ Headline: "Your cart. Every price. One glance."
  ├─ Sub: "Paste your Blinkit share cart link. We'll find the cheapest platform in seconds."
  ├─ [Input: Blinkit share URL]  ← full-width, prominent, pill-shaped
  ├─ [Location row]: 📍 auto-detect button  OR  manual lat/lon entry (collapsed by default)
  └─ [CTA button]: "Compare Prices →"  ← green, full-width, bold

[Social proof strip below fold]:
  "Compared 12,430 carts · ₹847 avg saved per order · Updated live"
```

**Input field design:**
- Height: 56px
- Background: `rgba(255,255,255,0.04)`
- Left icon: Blinkit logo (yellow B)
- Placeholder: "https://link.blinkit.com/..."
- On focus: green glow border `box-shadow: 0 0 0 2px rgba(34,197,94,0.4)`
- Paste detection: auto-submit if a valid blinkit URL is pasted

**CTA button:** Full-width pill, `#22C55E`, bold white text, subtle shine shimmer animation on hover.

**Background:** Very subtle animated gradient mesh — 3-4 colored blobs slowly drifting at 0.05 opacity. Brands feel alive, not static.

---

### State 2 — Loading / Progress Screen

Replaces the landing screen. Animated, reassuring.

**Layout:**
```
[Header with back arrow]

[Central loading card — 480px wide, centered]:
  ├─ "Scanning 4 platforms for 6 items" ← dynamic count
  ├─ [Progress bar — animated, green fill]  38%
  ├─ [Platform status grid — 4 rows]:
  │   Blinkit    [●●●○○○○○○○] Searching…
  │   Zepto      [●●●●●○○○○○] Found 30 results
  │   Swiggy     [●●○○○○○○○○] Searching…
  │   BigBasket  [Waiting…]
  └─ "This usually takes 8-12 seconds"

[Animated item chips scrolling horizontally at bottom]:
  "Amul Butter" "Red Bull 250ml" "Eggs 12pk" "Maggi 70g" ...
```

Each platform row has a pulsing dot (if searching) or a green checkmark (if found).

---

### State 3 — Results Screen

This is the crown jewel. Two sections:

---

#### 3A — Summary Banner (sticky top)

```
┌─────────────────────────────────────────────────────────────────┐
│  🏆  Cheapest: Zepto             Save ₹184 vs Blinkit          │
│  Your cart of 6 items            Compared: Blinkit · Zepto ·   │
│                                  Swiggy · BigBasket             │
└─────────────────────────────────────────────────────────────────┘
```

**4-column cart total pills** below the banner:

```
 ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐
 │  Blinkit   │  │   Zepto    │  │  Swiggy    │  │ BigBasket  │
 │  ₹ 1,247   │  │  ₹ 1,063  │  │  ₹ 1,189  │  │  ₹ 1,199  │
 │            │  │ 🏆 Cheapest│  │            │  │ 10 min ETA │
 └────────────┘  └────────────┘  └────────────┘  └────────────┘
```

- Winner card gets gold gradient border + "🏆 Cheapest" badge
- Prices in large monospaced font, different sizes to create hierarchy (winner = larger)
- ETA shown for BigBasket only (unique data point)

---

#### 3B — Per-Item Comparison Table

**Table headers (sticky):**
```
Item                 Blinkit     Zepto       Swiggy      BigBasket
```

**Each item row:**
```
┌─────────────────────────────────────────────────────────────────────┐
│ 🧈 Amul Butter 500g × 2        │ ₹114   │ ₹ 109  │ ₹118   │ ₹112 │
│    "Save ₹9 on Zepto"           │ [Buy]  │ [Buy]✓ │ [Buy]  │ [Buy] │
└─────────────────────────────────────────────────────────────────────┘
```

**Row design rules:**
- Item name: bold, 15px. Quantity description: muted 13px below
- Prices: monospaced. Cheapest price in green, underlined or with a subtle green pill bg
- Out-of-stock: shown as "—" in red or "OOS" badge, that cell is dimmed
- "Save ₹X on Platform" savings tag: small green chip, shown only if savings > ₹5
- Each platform cell shows the matched product name on hover (tooltip)
- Alternating row subtle bg tint for readability

**Mobile layout (< 768px):**
- Switch from table to card-per-item layout
- Each item card shows 4 platform prices stacked vertically
- Cheapest is highlighted at the top

---

## Micro-interactions & Delight

1. **Number counter animation** — cart totals count up from 0 when results appear (200ms ease-out)
2. **Platform pulse** — the winning platform card pulses once on reveal
3. **Row reveal** — items stagger into view (50ms delay between rows) with a subtle slide-up + fade
4. **Copy link button** — "Share results" copies a shareable URL (shows "Copied!" with a checkmark for 2s)
5. **Savings confetti** — if total savings > ₹100, 1.5s confetti burst of green particles on result load
6. **Hover tooltip on prices** — shows matched product name + pack size on the platform
7. **OOS item** — entire cell grays out with a diagonal stripe pattern, "Out of Stock" badge

---

## Component Inventory

```
Components needed:
- <PlatformBadge platform="zepto" />          ← colored dot + name
- <PriceCell price="₹109" cheapest={true} />  ← highlights cheapest
- <SavingsChip amount={9} platform="Zepto" /> ← "Save ₹9"
- <CartTotalCard platform="zepto" total={1063} winner={true} />
- <ItemRow item={...} />
- <ProgressRow platform="blinkit" status="searching" found={24} />
- <ShareInput />                               ← Blinkit URL input
- <LocationPicker />                           ← lat/lon + auto-detect
- <WinnerBanner cheapest="zepto" saves={184} />
```

---

## Responsive Breakpoints

- **Desktop (≥1024px):** Full table layout, 4 platform columns
- **Tablet (768-1023px):** Scrollable horizontal table with sticky item column
- **Mobile (<768px):** Card-per-item, platform chips as tabs (Blinkit | Zepto | Swiggy | BB)

---

## Data Shape (for design mockup use)

```json
{
  "items": [
    {
      "item_name": "Amul Butter",
      "quantity_desc": "500g",
      "qty": 2,
      "cheapest": "zepto",
      "savings": 9.0,
      "prices": {
        "blinkit":   { "price": "₹114", "mrp": "₹120", "in_stock": true,  "quantity": "500g" },
        "zepto":     { "price": "₹109", "mrp": "₹120", "in_stock": true,  "quantity": "500g" },
        "swiggy":    { "price": "₹118", "mrp": "₹120", "in_stock": true,  "quantity": "500g" },
        "bigbasket": { "price": "₹112", "mrp": "₹120", "in_stock": false, "quantity": "500g", "eta": "10 min" }
      }
    },
    {
      "item_name": "Red Bull Energy Drink",
      "quantity_desc": "250ml",
      "qty": 4,
      "cheapest": "swiggy",
      "savings": 40.0,
      "prices": {
        "blinkit":   { "price": "₹145", "mrp": "₹155", "in_stock": true,  "quantity": "250ml" },
        "zepto":     { "price": "₹150", "mrp": "₹155", "in_stock": true,  "quantity": "250ml" },
        "swiggy":    { "price": "₹135", "mrp": "₹155", "in_stock": true,  "quantity": "250ml" },
        "bigbasket": { "price": "₹140", "mrp": "₹155", "in_stock": true,  "quantity": "250ml", "eta": "12 min" }
      }
    }
  ],
  "totals": {
    "blinkit": 1247.0,
    "zepto": 1063.0,
    "swiggy": 1189.0,
    "bigbasket": 1199.0
  },
  "cheapest_platform": "zepto",
  "total_savings": 184.0
}
```

---

## Tone of Voice

- **Headline:** Confident, direct. "Your cart. Every price. One glance."
- **Sub-copy:** Helpful, no fluff. "We search 4 platforms so you don't have to."
- **Savings messaging:** Celebratory but calm. "Save ₹184 on Zepto" not "HUGE SAVINGS!!!"
- **Loading messages:** Witty reassurance. "Zepto is running. Literally." / "Asking Swiggy nicely…"

---

## What NOT to Do

- No white backgrounds — this is a dark-first product
- No rainbow gradients — green is the hero color, period
- No cluttered tables — each cell should breathe
- No feature-bloat — one purpose, one flow
- No fake ratings or ads — this is a utility, trust is everything
- Don't show platform logos as large images — small colored pills only
