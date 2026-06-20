# KartCompare — Internal Legal Risk Register

**Status:** INTERNAL / CONFIDENTIAL — for the founder and counsel only. Not user-facing.
**Last updated:** 2026-06-20
**Nature of this document:** This is an honest, self-critical risk assessment compiled from statutory text and secondary legal commentary. **It is legal INFORMATION, not legal advice.** Several risks here cannot be closed by engineering and require a qualified Indian advocate (IP/IT and consumer law) before public launch. Those are flagged explicitly in the section "Risks that REQUIRE a lawyer".

**One-line honest summary for the founder:** The scraping model — not the privacy policy — is the thing that can end this company or put your name on an FIR. Everything else is hard work; the scraping model is an existential, partly-unfixable-by-code legal bet.

---

## How to read this register

- **Likelihood** = probability the risk materialises into enforcement/litigation if we launch as currently designed (scraping internal/mobile APIs, logging IP + precise geolocation, comparing four named platforms).
- **Impact** = severity if it does materialise (injunction, criminal exposure, fines, shutdown, personal liability).
- **Current exposure** = candid statement of where we stand *today* with no mitigations applied.
- Mitigations are split into **Technical**, **Legal**, and **Product** so the founder can action them across the right teams.

---

## RISK SUMMARY TABLE

| # | Risk | Category | Likelihood | Impact | Net |
|---|------|----------|------------|--------|-----|
| R1 | Scraping = unauthorised access (IT Act s.43/s.66) + **personal/founder criminal exposure** | scraping | High | Critical | **CRITICAL** |
| R2 | Circumventing bot-protection establishes criminal intent + Copyright s.65A anti-circumvention | scraping | High | Critical | **CRITICAL** |
| R3 | Breach of target platforms' Terms of Service (clickwrap/browsewrap) | scraping | Med–High | High | **HIGH** |
| R4 | Database/compilation copyright infringement + injunction risk (OLX-style) | scraping | Medium | High | **HIGH** |
| R5 | DPDP non-compliance: notice, consent, withdrawal, rights | DPDP | High (if no build) | High | **HIGH** |
| R6 | DPDP children's data (under-18) — no verifiable parental consent | DPDP | Medium | High | **HIGH** |
| R7 | DPDP security safeguards + breach notification (IP+geo store) | DPDP | Medium | High | **HIGH** |
| R8 | CCPA misleading-advertisement / wrong-price exposure (disclaimers do NOT cure) | consumer | Med–High | High | **HIGH** |
| R9 | Consumer Protection (E-Commerce) Rules 2020 mandatory duties | consumer | Medium | Med–High | **MEDIUM–HIGH** |
| R10 | Trademark: logos/brand colours beyond nominative use; disparagement via stale prices | trademark | Medium | Medium | **MEDIUM** |
| R11 | Unenforceable limitation-of-liability / indemnity (CPA unfair-term void) | consumer | Medium | Medium | **MEDIUM** |
| R12 | "Share cart" link ingestion — ToS + embedded personal data, no precedent | scraping/DPDP | Low–Med | Medium | **MEDIUM** |
| R13 | DPDP processor / cross-border transfer (scraping vendor, cloud logs) | DPDP | Medium | Medium | **MEDIUM** |
| R14 | Significant Data Fiduciary (SDF) obligations on scale | DPDP | Low (now) | High (later) | **MEDIUM (scaling)** |

**HIGH-RISK ITEM COUNT (Net = HIGH or CRITICAL): 8** — R1, R2, R3, R4, R5, R6, R7, R8.

---

## CATEGORY A — SCRAPING (the core existential exposure)

> **Founder, read this first.** There is no Indian statute that expressly permits or prohibits scraping. Legality is assessed case-by-case under the IT Act 2000, Copyright Act 1957, and contract law. Our model — hitting Blinkit/Zepto/Swiggy Instamart/BigBasket internal/mobile APIs via headless browser, in violation of their ToS, likely bypassing bot-protection — sits in a genuine grey zone that combines criminal, contract, and IP exposure simultaneously. The only model that removes all three at once is **official partner/affiliate APIs or licensed data feeds.** Code cannot make scraping clearly legal.

### R1 — Unauthorised access/extraction under IT Act 2000 (s.43 + s.66) — with PERSONAL founder criminal exposure
- **Category:** scraping
- **Likelihood:** High · **Impact:** Critical
- **Current exposure:** Accessing a "computer resource" without the owner's permission is actionable under s.43(a)/(b) (civil compensation) read with **s.66 (criminal: up to 3 years imprisonment and/or fine up to ₹5 lakh)**. Hitting internal/mobile APIs, especially by bypassing access controls/rate limits/tokens, risks being characterised as access/extraction "without permission of the owner."
  - **This is NOT merely a corporate monetary risk.** Under **s.77B IT Act, an offence punishable with 3 years is COGNIZABLE** — police can register an FIR and **arrest the individuals operating KartCompare without a warrant** (it is bailable, but the arrest exposure is real). The founder and any technical operators face personal criminal exposure, not just company-level damages.
- **Mitigations:**
  - **Technical:** Do not bypass authentication. Do not create fake accounts to reach internal APIs. Respect robots.txt and published rate limits. Prefer public, anonymous endpoints over internal/mobile APIs. (Reduces but does NOT eliminate exposure.)
  - **Legal:** A real Indian IT/IP advocate must assess the access method before launch. Consider corporate structuring, but note structuring does not defeat s.77B personal exposure if operators directed the conduct.
  - **Product:** **Pivot to official partner/affiliate APIs or licensed feeds.** This is the only mitigation that actually removes the unauthorised-access characterisation.

### R2 — Circumventing bot-protection = criminal intent + Copyright Act s.65A anti-circumvention
- **Category:** scraping
- **Likelihood:** High · **Impact:** Critical
- **Current exposure:** The deliberate bypassing of bot-protection, tokens and rate limits is **not a neutral grey-zone fact** — it is precisely the conduct that supplies the "dishonestly or fraudulently" mens rea that converts a civil s.43 contravention into a **criminal s.66 offence**. Intentionally defeating technical access controls makes criminal liability *more probable* and destroys any good-faith defence. Separately, **Copyright Act 1957 s.65A** makes circumventing an effective technological protection measure (with intent to infringe) an **independent criminal offence (up to 2 years + fine)**. Bypassing anti-scraping measures that guard the platforms' price databases squarely implicates s.65A — a wholly separate head of liability from the IT Act.
- **Mitigations:**
  - **Technical:** Do **not** circumvent CAPTCHAs, bot-detection, token schemes, or device-fingerprint gates. If a control blocks the bot, treat that as a hard "no," not a puzzle to solve. This single engineering rule materially lowers both R1 and R2.
  - **Legal:** Counsel must confirm whether any current ingestion technique constitutes "circumvention of an effective technological measure."
  - **Product:** Partner/affiliate API path removes circumvention entirely.

### R3 — Breach of target platforms' Terms of Service
- **Category:** scraping
- **Likelihood:** Medium–High (depends on access method) · **Impact:** High
- **Current exposure:** Indian courts enforce electronic contracts, but enforceability **depends decisively on the access method**, and this distinction drives the risk level:
  - **Clickwrap (strong, enforceable):** If KartCompare creates accounts / logs in / uses credentials or tokens to reach internal APIs, the user affirmatively assented to ToS that almost certainly prohibit automated access — breach of contract is **strong**.
  - **Browsewrap (weak absent conspicuous notice/assent):** If KartCompare scrapes anonymous public pages without an account, the contract claim is **materially weaker** (no clear consensus ad idem).
  - We must decide and document which method we use; "authenticated access to internal APIs" is the worst of both worlds (strong ToS breach + clearer "without permission" under s.43).
- **Mitigations:**
  - **Technical:** Avoid account creation / authenticated internal-API access. If scraping at all, restrict to anonymous public pages.
  - **Legal:** Counsel to map each data source to clickwrap vs browsewrap and rate the contract exposure per source.
  - **Product:** Licensed feeds eliminate ToS breach.

### R4 — Database/compilation copyright + injunction risk
- **Category:** scraping
- **Likelihood:** Medium · **Impact:** High
- **Current exposure:** Compiled product/price data may be protected as an "original literary work" / database under Copyright Act 1957 ss.2(o), 13, 14 (originality = "skill and judgment" test, *Eastern Book Company v. D.B. Modak* (2008) 1 SCC 1). Copying substantial structured data can infringe under s.51; individual factual prices alone attract thinner protection. **Injunction risk is the real threat:** in the **OLX** matter the Delhi High Court restrained a defendant from scraping OLX's data on a "proprietary database / original literary work" argument. (Caveat: OLX is a single **interim/restraining order**, persuasive not binding, and turned on its specific pleading — but it shows the injunction route is live.) **ANI Media v. OpenAI** (Delhi HC) raises scraping + copyright claims and the **judgment is RESERVED as of late 2025** — a potentially influential ruling could land before or shortly after our launch. The environment is tightening, not loosening.
- **Mitigations:**
  - **Technical:** Store and display only the minimum factual data (price, availability, timestamp). Do not reproduce the platforms' structured database layout, descriptions, or curated copy.
  - **Legal:** Counsel to assess substantiality of what we copy and monitor the ANI v. OpenAI outcome before launch.
  - **Product:** Licensed/partner feeds carry a licence to use the data — removing the infringement question.

> **Honest note on the scraping model overall:** Aggressive scraping that loads target servers also founds "trespass-style" interference and unfair-competition theories and strengthens any injunction application. Respecting robots.txt, rate limits, and not circumventing protections *reduces* exposure but does not make scraping lawful. **The candid bottom line: our core business model is currently a legal grey-to-red zone, and the cleanest mitigation is a business-model change (partner/affiliate APIs), not an engineering fix.**

---

## CATEGORY B — DPDP (Digital Personal Data Protection Act 2023 + DPDP Rules 2025)

> We log a guest-id cookie, IP address, precise latitude/longitude, and user-agent per request. The conservative (and adopted) position is that all of these are **personal data under s.2(t)** (indirectly identifiable, especially in combination), making KartCompare a **Data Fiduciary (s.2(i))**. Note: consent (s.6) is our lawful basis; the s.7 "legitimate uses" grounds do **not** apply to discretionary geolocation/IP logging. DPDP Rules 2025 were notified **13 Nov 2025 with phased implementation**; exact prescribed periods (retention defaults, grievance-response window, breach-report mechanics) must be **confirmed against the official MeitY text at launch**.

### R5 — Notice, consent, withdrawal, and Data Principal rights
- **Category:** DPDP · **Likelihood:** High if not built · **Impact:** High
- **Current exposure (obligations we must satisfy):**
  - **Itemised notice** before/at consent (s.5 read with Rules 2025 **Rule 3**): standalone notice listing each item collected (cookie, IP, lat/long, user-agent, share URL, results), the specific purpose for each, how to exercise rights, how to withdraw, and how to complain to the Data Protection Board. Notice/consent request available in **English OR any one Eighth Schedule language at the principal's option** (s.5(3)/s.6(3)) — *not* all 22 languages on request.
  - **Consent (s.6(1)):** free, specific, informed, unconditional, unambiguous, by clear affirmative action; no pre-ticked boxes; explicit opt-in for geolocation and request logging *before the first comparison*; tied to the price-comparison purpose only (purpose limitation); minimised to what is necessary.
  - **Withdrawal:** as easy to withdraw as to give (**s.6(4)**); on withdrawal, cease processing within a reasonable time and cause processors to cease (**s.6(6)**); consequences/non-retroactivity borne per **s.6(5)**.
  - **Rights:** access/summary (**s.11**), correction/erasure (**s.12**), grievance redressal *right* (**s.13**), nomination (**s.14**). *(Correction vs prior draft: nomination is s.14, not s.13.)*
  - **Grievance mechanism (fiduciary obligation):** establish an effective grievance-redressal mechanism under **s.8(10)** (NOT the non-existent "s.13(3)"), and publish the business contact of a DPO / person who answers data questions under **s.8(9)**, with the notice communication-link per **Rule 3**.
  - **Data accuracy (s.8(3))** where data feeds a decision/disclosure, and **appropriate technical & organisational measures (s.8(4))** for effective compliance.
- **Mitigations:**
  - **Technical:** Consent-gate before first comparison; build access/correction/erasure/withdrawal endpoints; log consent records.
  - **Legal:** Counsel-reviewed privacy policy + notice mapped to the corrected section numbers above.
  - **Product:** In-UI consent flow and a one-click "withdraw consent" control as prominent as the opt-in.

### R6 — Children's data (under 18)
- **Category:** DPDP · **Likelihood:** Medium · **Impact:** High
- **Current exposure:** A "child" is anyone **under 18 (s.2(f))**. If the service is publicly accessible, we must obtain **verifiable parental/guardian consent (s.9(1))** before processing a child's data and must **NOT track, behaviourally monitor, or target ads at children (s.9(3))**. Logging lat/long + cookie of an under-18 without verifiable parental consent is non-compliant. Verifiable-consent mechanics sit in **Rules 2025 Rule 10**; note **Rule 11** provides exemptions for certain classes/purposes that *may* narrow these restrictions — confirm with counsel.
- **Mitigations:**
  - **Technical:** Age-gate / self-declared 18+ gate; suppress behavioural tracking globally where age is unconfirmed.
  - **Legal:** Counsel to advise whether Rule 11 exemptions apply and whether age-gating is sufficient.
  - **Product:** Position and design the service as 18+; do not direct it at children.

### R7 — Security safeguards + breach notification
- **Category:** DPDP · **Likelihood:** Medium · **Impact:** High
- **Current exposure:** We must implement **reasonable security safeguards (s.8(5))** for an inherently sensitive store (IP + precise geolocation), and notify breaches under **s.8(6) read with Rules 2025 Rule 7**. The breach timeline is **two-stage**, not a flat 72 hours: (a) on becoming aware, intimate the Board and affected Data Principals **without delay** with available particulars; (b) provide the Board a **detailed report within 72 hours** (circumstances, mitigation, cause findings, remedial measures; extendable on Board permission).
  - **Retention (corrected):** Under **s.8(7)** erase on withdrawal / when purpose no longer served, with the "deemed no longer served" trigger governed by **s.8(8)** (prescribed inactivity periods + Third Schedule defaults). **Caution:** the Rules impose **mandatory log/traffic-data retention (commonly cited as a one-year minimum)** — so the naïve "auto-delete IP and lat/long the instant a comparison is delivered" plan is **too aggressive** and may breach mandatory retention. Frame erasure as subject to legal retention carve-outs.
- **Mitigations:**
  - **Technical:** Encrypt the IP+geo store at rest and in transit; strict access controls; short *application* retention for precise lat/long balanced against mandatory log retention; aggregate/anonymise for analytics; breach-runbook wired to the two-stage timeline.
  - **Legal:** Counsel to set defensible retention periods reconciling s.8(7)/(8) erasure with mandatory log retention.
  - **Product:** Collect coarser location where precise lat/long is not strictly needed (data minimisation).

### R13 — Processors and cross-border transfer
- **Category:** DPDP · **Likelihood:** Medium · **Impact:** Medium
- **Current exposure:** Any scraping/headless-browser vendor or cloud-logging provider is a **Data Processor engaged only under a valid contract (s.8(1)-(2))**; we remain responsible for their compliance. If those processors store/transfer data **outside India**, **s.16 cross-border transfer restrictions** apply and the Central Government may restrict transfers to notified countries. (Consent Managers, if used, must be **registered with the Board** — Rules 2025 Rule 4 / First Schedule.)
- **Mitigations:** **Technical:** prefer India-region hosting/logging. **Legal:** DPAs with every processor; map data flows for cross-border exposure. **Product:** minimise data shared with vendors.

### R14 — Significant Data Fiduciary (SDF) status on scale
- **Category:** DPDP · **Likelihood:** Low now / rising with scale · **Impact:** High (if notified)
- **Current exposure:** If the Government notifies KartCompare as an **SDF (s.10)** based on volume/sensitivity/risk, we must appoint an India-based DPO and independent auditor, and run periodic DPIAs/audits. Unlikely at launch but a real scaling risk given **precise-location data at volume**.
- **Mitigations:** **Legal:** monitor notification thresholds. **Technical/Product:** keep DPIA-ready documentation from day one so SDF status is not a fire drill.

---

## CATEGORY C — CONSUMER PROTECTION (CPA 2019 + CCPA Guidelines)

> **Foundational point the founder must internalise: disclaimers do NOT cure a misleading price.** The CCPA "Guidelines for Prevention of Misleading Advertisements and Endorsements, 2022" state expressly that *a disclaimer shall not correct a misleading claim*. Accuracy is the primary control; the disclaimer is only secondary.

### R8 — CCPA misleading-advertisement / wrong-price exposure
- **Category:** consumer · **Likelihood:** Medium–High · **Impact:** High
- **Current exposure:** A price-comparison output is a representation about goods. If we display a **stale, cached, or wrong price** that makes a platform look cheaper/costlier than reality, an "AS IS / verify on platform" disclaimer does **not** cure the resulting misleading representation. CCPA misleading-advertisement / unfair-trade-practice jurisdiction (**penalties up to ₹10 lakh, ₹50 lakh on repeat**) is **not contingent on a paid relationship** — so "we're free, users aren't consumers" does **not** shield us here. The CCPA has actively penalised drip-pricing and misleading price displays.
- **Mitigations:**
  - **Technical (primary):** Timestamp every price; show "as-fetched at HH:MM" prominently next to each price; define a freshness window and **suppress/flag stale prices** beyond it; retain substantiation for every comparison shown.
  - **Legal:** CCPA review of comparison UI and claims before launch.
  - **Product:** Neutral presentation; never imply a platform is "always costlier"; conspicuously label any sponsored/affiliate-driven ordering. Avoid **dark patterns** (CCPA 2023 Dark Patterns Guidelines): no false urgency, no drip pricing, no disguised sponsored results.

### R9 — Consumer Protection (E-Commerce) Rules 2020
- **Category:** consumer · **Likelihood:** Medium · **Impact:** Medium–High
- **Current exposure:** The "e-commerce entity" definition is broad ("owns, operates or manages a digital facility/platform for electronic commerce," including those that *facilitate* transactions). A public comparison tool that drives users to buy on third-party platforms is at **material risk of being characterised as an e-commerce entity** — assume applicability conservatively. That triggers mandatory duties **no disclaimer satisfies**:
  - India-resident **nodal person / senior designated functionary** for CPA compliance;
  - **Grievance Officer** with name/contact/designation displayed; **acknowledge complaints within 48 hours**, ordinarily resolve within ~1 month;
  - Displayed **legal name + principal geographic address + customer-care contact**;
  - Express commitment to **no unfair trade practice** and **no price/ranking manipulation**.
- **Mitigations:** **Legal (required):** dedicated CPA/e-commerce review; appoint nodal person + consumer Grievance Officer (distinct from the DPDP data-grievance officer). **Product:** display entity identity + consumer-grievance channel + timelines on the platform itself.

### R11 — Unenforceable limitation-of-liability / indemnity (unfair contract terms)
- **Category:** consumer · **Likelihood:** Medium · **Impact:** Medium
- **Current exposure:** A blanket "not liable for anything" clause is **presumptively vulnerable**: under **CPA 2019 s.49(2)** (State Commission) and **s.59(1)** (NCDRC), a term that is "unfair to any consumer" can be **declared null and void**, and the **s.2(46)** "unfair contract" definition expressly catches terms excluding/limiting the trader's liability or imposing disproportionate user obligations. A total carve-out — including for KartCompare's *own* negligence in showing a wrong price — is exactly the kind of term courts strike. A broad one-sided **indemnity** is similarly at risk.
- **Mitigations:**
  - **Legal (required):** Re-draft as a **capped** limitation with explicit statutory carve-outs — **no exclusion** of liability for our own gross negligence, wilful misconduct, fraud, death/personal injury, or any non-excludable CPA liability; add a savings clause: *"nothing herein limits your statutory consumer rights."* Narrow the indemnity strictly to the user's unlawful conduct/breach.
  - **Product:** Do not rely on these clauses as a shield in internal decision-making.

---

## CATEGORY D — TRADEMARK

> Nominative/referential use is permitted (**Trade Marks Act 1999 s.30(2)(a)**, honest-practices defence **s.30(1)**): we can use "Blinkit", "Zepto", "Swiggy Instamart", "BigBasket" as **plain word marks** to truthfully indicate whose prices are compared — *provided* use is honest, implies no affiliation, and does not take unfair advantage of or harm the marks.

### R10 — Logos/brand colours beyond nominative use; comparative disparagement via stale prices
- **Category:** trademark · **Likelihood:** Medium · **Impact:** Medium
- **Current exposure:**
  - **Logos / brand colours / trade dress** carry **higher risk than plain word marks** — reproducing them can exceed nominative use and support infringement, passing-off, dilution and **initial-interest-confusion** claims. A no-affiliation disclaimer that *simultaneously permits logo use* is internally inconsistent and under-protective.
  - **No implied sponsorship/affiliation (s.30(2)(d)):** Indian courts (Elofic-style reasoning) have required an express **"no trade connection" disclaimer** in referential use.
  - **Comparative use** is lawful only if honest, accurate, factual, substantiable and **not disparaging** — **s.29(8)** treats dishonest/detrimental comparative use as infringement (*Pepsi v. Hindustan Coca Cola*; *Reckitt v. HUL*). **Stale or wrong prices that make a named platform look worse can convert lawful comparison into actionable disparagement** (this links R10 directly to R8 — accuracy is shared mitigation).
- **Mitigations:**
  - **Product:** Use **plain monochrome word-marks only** — no third-party logos, brand colours, or trade dress. Surface the **no-affiliation statement prominently on the comparison UI** (not just footer Terms), per CCPA prominence standards.
  - **Technical:** Same accuracy/timestamp/freshness controls as R8 to avoid disparagement.
  - **Legal:** Counsel to approve the disclaimer wording and the comparison framing.

---

## CATEGORY E — OTHER / OPEN

### R12 — "Share cart" link ingestion
- **Category:** scraping / DPDP · **Likelihood:** Low–Medium · **Impact:** Medium
- **Current exposure:** Parsing a platform's share-cart links may itself implicate that platform's ToS and may capture **personal data embedded in the URL**. There is **no clear Indian precedent** on the legal status of parsing another platform's share links.
- **Mitigations:** **Technical:** strip/avoid storing personal data from share URLs; minimise. **Legal:** counsel review of the share-link feature specifically. **Product:** consider deferring this feature until cleared.

---

## PRIORITISED "BEFORE PUBLIC LAUNCH" CHECKLIST

**Tier 0 — Do not launch without these (existential / criminal):**
1. [ ] **Engage an Indian IP/IT advocate to assess the scraping model (R1–R4)** and the access method (authenticated internal API vs anonymous public page). This is the gating decision for the whole company.
2. [ ] **Stop circumventing bot-protection / CAPTCHAs / tokens (R2).** Make it an engineering hard rule. Eliminates the clearest path to criminal intent and s.65A.
3. [ ] **Seriously evaluate pivoting to partner/affiliate APIs or licensed feeds (R1–R4, R12).** The only model that removes unauthorised-access, anti-circumvention, ToS, and copyright exposure at once.
4. [ ] **Decide and document the access method** (avoid account creation / authenticated internal-API access — R3).

**Tier 1 — Required compliance build (high-risk, code + legal):**
5. [ ] **DPDP consent flow** gating geolocation + request logging before first comparison; corrected itemised notice (Rule 3) (R5).
6. [ ] **DPDP rights endpoints:** access/summary, correction, erasure, easy withdrawal, nomination; publish s.8(9) contact + s.8(10) grievance mechanism (R5).
7. [ ] **Age-gate / 18+ positioning**, suppress behavioural tracking where age unconfirmed (R6).
8. [ ] **Encrypt IP+geo store; access controls; two-stage breach runbook (s.8(6)/Rule 7); defensible retention reconciling erasure with mandatory log retention** (R7).
9. [ ] **Price-accuracy controls (shared R8/R10):** per-price timestamp, "as-fetched" display, freshness window with stale-price suppression, substantiation retention.
10. [ ] **CCPA / E-Commerce Rules 2020 build:** appoint India-resident nodal person + consumer Grievance Officer (48-hr ack / ~1-month resolution); display legal name, address, customer-care contact; no-unfair-practice commitment (R8, R9).

**Tier 2 — Documents & wording (legal drafting):**
11. [ ] **Privacy Policy + Notice** drafted to the *corrected* DPDP section numbers (s.8(9)/s.8(10), s.14 nomination, s.5(3)/s.6(3) language, s.8(7)/(8) retention) (R5).
12. [ ] **Terms of Service:** capped limitation of liability with statutory carve-outs + savings clause; narrowed indemnity (R11); plain-word-mark nominative-use + prominent no-affiliation statement (R10); governing law (India); survival clause.
13. [ ] **UI changes:** plain monochrome word-marks only, no third-party logos/colours; no-affiliation line on the comparison screen; label any sponsored/affiliate placement (R8, R10).
14. [ ] **DPAs with every processor** (scraping vendor, cloud logging); map cross-border flows (s.16) (R13).

**Tier 3 — Monitor / scaling:**
15. [ ] Track **ANI v. OpenAI** (reserved) judgment before/after launch (R4).
16. [ ] Confirm all DPDP Rules 2025 prescribed periods against **official MeitY text at launch** (retention, grievance window, breach mechanics).
17. [ ] Keep **DPIA-ready documentation** in case of SDF notification on scale (R14).
18. [ ] Defer or clear the **share-cart ingestion** feature with counsel (R12).

---

## RISKS THAT REQUIRE A LAWYER (CANNOT BE RESOLVED BY CODE)

These are not closeable by engineering. They are legal-judgment and business-model decisions and **must** be reviewed by a qualified Indian advocate before public launch:

1. **The entire scraping model (R1–R4).** Whether our access constitutes unauthorised access (s.43/s.66), whether circumvention triggers s.65A, the clickwrap-vs-browsewrap ToS analysis per source, and the database-copyright/injunction exposure. **Code can lower the temperature (no circumvention, public endpoints, rate limiting) but cannot make the model legal.** The clean fix is a *business decision* (licensed/partner APIs), which is exactly the kind of call a lawyer must price against the risk.
2. **Personal/founder criminal exposure (R1, R2).** s.77B cognizable-offence / FIR / warrantless-arrest exposure for operators — a lawyer must advise on personal risk and any structuring.
3. **Consumer Protection (E-Commerce) Rules 2020 applicability (R9).** Whether we are an "e-commerce entity"; what mandatory duties attach. Dedicated CPA review.
4. **Enforceability of limitation-of-liability and indemnity (R11).** Drafting capped clauses with valid statutory carve-outs that survive s.49(2)/s.2(46).
5. **Trademark comparative-use line (R10).** The fact-specific boundary between lawful nominative comparison and actionable disparagement; disclaimer wording.
6. **DPDP edge calls:** confirmation that IP + precise lat/long are "personal data" (not authoritatively ruled; we adopt the conservative yes); Rule 11 children's-data exemptions; SDF threshold; s.16 cross-border specifics.
7. **"Share cart" link ingestion (R12)** — no precedent; needs a legal view.
8. **Final verification of all statute section numbers and case citations against primary sources**, and confirmation of DPDP Rules 2025 prescribed periods against the official MeitY text at launch.

---

## CANDID CLOSING STATEMENT (for the founder)

KartCompare's compliance work splits cleanly in two:

- **The buildable half** (DPDP, consumer, trademark, disclaimers) is genuinely achievable with disciplined engineering + a lawyer-reviewed document set. Hard, but tractable.
- **The unbuildable half is the scraping model itself.** As designed — headless browser against internal/mobile APIs, against the platforms' ToS, likely bypassing bot-protection — it carries simultaneous **criminal (IT Act s.66 cognizable + Copyright s.65A), contract (ToS), and IP/injunction (database copyright, OLX, ANI v. OpenAI)** exposure, including **personal arrest exposure for the founder**. No amount of code makes it clearly lawful. The honest recommendation is to treat the **partner/affiliate-API or licensed-feed pivot as the primary launch path**, and to get an Indian IP/IT advocate's written view *before* a single public user touches the product.

*This document is legal information compiled from statutory text and secondary commentary, not legal advice. Engage qualified Indian counsel before launch.*
