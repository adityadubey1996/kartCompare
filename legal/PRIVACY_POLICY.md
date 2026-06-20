# KartCompare — Privacy Policy

> **⚠️ TEMPLATE — NOT YET LEGAL ADVICE. LAWYER REVIEW REQUIRED BEFORE PUBLICATION.**
> This document is a good-faith drafting template intended to align with the Digital
> Personal Data Protection Act, 2023 ("DPDP Act") and the Digital Personal Data
> Protection Rules, 2025 ("DPDP Rules 2025"). It contains unverified placeholders
> (in `[SQUARE BRACKETS]`) and statutory references that **must be confirmed by a
> qualified Indian advocate against the primary MeitY text** before this policy is
> relied upon, displayed to users, or used as the basis for any consent flow. The
> DPDP Rules 2025 were notified on 13 November 2025 with a phased implementation
> runway; prescribed periods (grievance-response windows, retention/log-retention
> defaults, breach-notification mechanics) **must be re-confirmed against the final
> in-force Rules at launch.** Do not deploy without that review.

**Last updated:** 2026-06-20
**Policy version:** 2026-06-20

---

## 1. Who we are (Data Fiduciary identity & contact)

KartCompare ("**KartCompare**", "**we**", "**us**", "**our**") is an independent,
informational quick-commerce price-comparison service operated by
**[COMPANY LEGAL NAME]**, a company / entity organised under the laws of India,
having its registered office at **[REGISTERED ADDRESS]**.

For the purposes of the DPDP Act, KartCompare is the **Data Fiduciary** (s.2(i))
that determines the purpose and means of processing your personal data, and you,
the user, are the **Data Principal** (s.2(j)).

- **Operator / Data Fiduciary:** [COMPANY LEGAL NAME]
- **General contact e-mail:** [CONTACT EMAIL]
- **Person able to answer questions about your data (s.8(9)):** [DPO/CONTACT PERSON NAME], [DPO/CONTACT EMAIL]
- **Grievance Officer (see Section 9):** [GRIEVANCE OFFICER NAME], [GRIEVANCE OFFICER EMAIL], [GRIEVANCE OFFICER PHONE/ADDRESS]

KartCompare is **not** a marketplace, broker, or payment service. We do not sell
goods or process orders. We are **not affiliated with, authorised, sponsored, or
endorsed by** Blinkit, Zepto, Swiggy Instamart, BigBasket, or any other platform;
all names and trademarks belong to their respective owners and are used only to
identify whose prices are being compared.

---

## 2. What personal data we collect (itemised) — s.5 / DPDP Rules 2025 Rule 3

We collect the following personal data **per comparison request**. This is a
complete, itemised list. We practise **data minimisation** (s.6(1)) and collect
nothing beyond what is described here.

| # | Data field | Technical identifier | Description |
|---|-----------|----------------------|-------------|
| 1 | **Guest-id cookie** | `kc_guest` | A signed, pseudonymous guest identifier stored as a cookie on your device (lifespan approx. **2 years**). Used to associate your requests without requiring an account. |
| 2 | **Precise location — latitude** | `lat` / `latitude` | Your device's precise latitude, supplied to fetch availability and prices at your location. |
| 3 | **Precise location — longitude** | `lon` / `longitude` | Your device's precise longitude, supplied for the same purpose. |
| 4 | **IP address (raw)** | `ip` | The Internet Protocol address from which your request originates, stored in raw form (subject to the short retention rules in Section 6). |
| 5 | **IP address (anonymised)** | `ip_anon` | A truncated / anonymised form of your IP address derived from the raw IP and retained for aggregate analytics and abuse-prevention. |
| 6 | **User-agent** | `user_agent` | The browser / device user-agent string sent by your client. |
| 7 | **Blinkit share URL** | `share_url` | The Blinkit "share cart" link you paste in, used to read the list of items you want compared. |
| 8 | **Comparison results** | `result_json` | The structured comparison output we generate for your request (matched products, prices, availability, cheapest platform). |
| 9 | **Derived city** | `city` | Your approximate city, **derived** from your latitude/longitude and/or IP address. We do not ask you to type this. |

We treat the guest-id cookie, latitude/longitude, IP address (raw and
anonymised), and user-agent as **personal data** under s.2(t) of the DPDP Act,
because they can identify you, directly or indirectly, especially in combination.

**We do not collect:** your name, e-mail, phone number, payment details, account
passwords, or any special-category identifiers, unless you voluntarily send them
to us (e.g. when contacting our Grievance Officer).

---

## 3. Why we collect it — purposes & purpose limitation (s.6(1))

Each field is collected for a **specific, limited purpose**. We do not use your
data for any purpose not listed here without obtaining fresh consent
(purpose limitation, s.6(1)).

| Data field(s) | Purpose |
|---------------|---------|
| `lat`, `lon`, derived `city` | To fetch prices and product availability accurate to your location from the quick-commerce platforms being compared. |
| `share_url` | To read the items in your shared Blinkit cart so we know what to compare. |
| `result_json` | To generate, display, and (briefly) let you re-open your comparison result. |
| `kc_guest` cookie | To link your successive requests without an account, to apply rate limits, and to remember your consent choices. |
| `ip` (raw) | Short-term security, fraud / abuse prevention, rate-limiting and debugging. |
| `ip_anon` | Aggregate, non-identifying analytics and abuse-pattern detection after the raw IP is deleted. |
| `user_agent` | Rendering the service correctly for your device and detecting automated abuse of KartCompare. |

We do **not** sell your personal data, and we do **not** use it for behavioural
advertising or profiling.

---

## 4. Legal basis — your consent (s.6)

Our lawful basis for processing the personal data above is your **consent** under
**Section 6 of the DPDP Act**. (We have considered the "legitimate uses" grounds
in **s.7** and have determined they do **not** apply to our precise-geolocation
and request-logging; consent is therefore the correct and only basis we rely on.)

Before your first comparison, we present a clear, standalone **notice** (s.5 read
with DPDP Rules 2025 Rule 3) listing the data above, the purposes in Section 3,
how to exercise your rights, how to withdraw consent, and how to complain to the
Data Protection Board of India. Your consent is obtained by a **clear affirmative
action** (e.g. tapping "I agree and share my location"). We do **not** use
pre-ticked boxes, and we do **not** bundle unrelated purposes. Consent for precise
location is tied solely to the price-comparison purpose.

Your consent is, and must be, **free, specific, informed, unconditional, and
unambiguous** (s.6(1)).

**Language (s.5(3) / s.6(3)):** You may access this notice and the consent request
in **English or in any one language specified in the Eighth Schedule** to the
Constitution, at your option. (We do not claim to provide it in all 22 languages
simultaneously; you may request your chosen language via [CONTACT EMAIL].)

---

## 5. Withdrawing consent (s.6(4)–(6))

You can **withdraw your consent at any time**, and doing so is **as easy as giving
it** (s.6(4)). Use the in-app/website consent control, clear the `kc_guest`
cookie, or e-mail [CONTACT EMAIL] / [GRIEVANCE OFFICER EMAIL].

- On withdrawal, we will **cease processing** your personal data, and cause any
  processor to cease, **within a reasonable time** (s.6(6)), unless another lawful
  ground requires retention.
- Withdrawal does **not** affect the lawfulness of processing already carried out
  before withdrawal (s.6(5)). Any consequences of withdrawal are borne by you.

---

## 6. How long we keep it — retention & erasure (s.8(7), s.8(8))

**Default retention period: 180 days.** Unless a shorter period applies below or a
longer period is required by law, we retain the personal data in Section 2 for a
**maximum of 180 days** from your request, after which we **delete or irreversibly
anonymise** it.

- **Precise latitude/longitude and raw IP (`ip`):** retained for the shortest
  window needed for security and debugging, then deleted or anonymised — and in
  any event no later than the 180-day default.
- **`ip_anon` and aggregate `result_json` analytics:** may be retained in
  anonymised / aggregated form that no longer identifies you, for service
  improvement.
- **`kc_guest` cookie:** persists on your device for approx. 2 years or until you
  clear it; the server-side records it links to follow the 180-day rule.

Under **s.8(7)**, we erase your personal data on withdrawal of consent or once the
purpose is no longer served. Under **s.8(8)**, the purpose is treated as "no longer
served" after the period of inactivity prescribed by the DPDP Rules 2025, which
triggers the erasure duty.

**Legal-retention carve-out:** Some technical logs / traffic data may be subject to
**mandatory minimum log-retention obligations** under applicable law and the DPDP
Rules 2025. Where the law requires us to keep certain records (e.g. for forensic /
security purposes), we retain only those records, only for as long as required, and
then delete them. Erasure is therefore subject to these legal carve-outs and is not
always immediate. *(Exact prescribed periods to be confirmed against the final DPDP
Rules 2025 — see template warning.)*

---

## 7. Cookies & online identifiers

We use a single first-party, **signed** cookie, **`kc_guest`** (lifespan approx.
**2 years**), to pseudonymously link your requests, remember your consent choice,
and apply rate limits. We do **not** use third-party advertising or cross-site
tracking cookies.

You may withdraw consent and/or delete the `kc_guest` cookie through your browser
settings or our consent control at any time (see Section 5). Disabling it may
require you to re-consent on your next visit.

We also process your **precise geolocation** (latitude/longitude) and **IP-derived
city**; these are collected only with your consent and only for the comparison
purpose (Sections 3–4).

---

## 8. Your rights as a Data Principal (ss.11–14)

Subject to the DPDP Act, you have the following rights, exercisable free of charge
through the mechanism in Section 9:

- **Right to access / summary (s.11):** Obtain a summary of the personal data we
  process about you and our processing activities, and the identities of any
  parties with whom it has been shared.
- **Right to correction & completion, and to erasure (s.12):** Have inaccurate or
  incomplete data corrected/completed, and have your personal data erased where it
  is no longer necessary or where you withdraw consent (subject to legal-retention
  carve-outs in Section 6).
- **Right to grievance redressal (s.13):** Have your grievances addressed by us
  through the readily available mechanism in Section 9, before approaching the
  Data Protection Board.
- **Right to nominate (s.14):** Nominate another individual to exercise your rights
  in the event of your death or incapacity.

To exercise any right, contact us using the details in Section 9. We will respond
within the period prescribed by the DPDP Rules 2025.

---

## 9. Grievance redressal & our obligation (s.8(10), s.13)

In line with our obligation under **s.8(10)** to provide an **effective
grievance-redressal mechanism**, we have appointed a **Grievance Officer** to whom
you may direct any grievance about how we handle your personal data. This supports
your **right to grievance redressal under s.13**.

- **Grievance Officer:** [GRIEVANCE OFFICER NAME]
- **E-mail:** [GRIEVANCE OFFICER EMAIL]
- **Postal address:** [GRIEVANCE OFFICER ADDRESS]
- **Phone (optional):** [GRIEVANCE OFFICER PHONE]

We will acknowledge and resolve grievances within the timelines prescribed by the
DPDP Rules 2025. *(Confirm exact response window against final Rules.)*

**Escalation to the Data Protection Board of India.** If you are not satisfied with
our response — or after exhausting this mechanism — you have the right to lodge a
complaint with the **Data Protection Board of India** in the manner it prescribes.

---

## 10. Sharing & third parties

**Quick-commerce platforms are data *sources*, not our processors.** Blinkit,
Zepto, Swiggy Instamart, and BigBasket are the platforms whose publicly displayed
prices we read for comparison. They are **not** our data processors and we do not
disclose your personal data to them as a fiduciary act; any interaction with their
sites is governed by their own terms and privacy policies.

**Infrastructure / processors.** We rely on infrastructure providers to operate the
service, which may act as **Data Processors** (s.8(1)–(2)) engaged only under a
valid written contract, with KartCompare remaining responsible for compliance:

- **Hosting / cloud infrastructure:** [HOSTING PROVIDER NAME, e.g. "[CLOUD PROVIDER], [REGION]"]
- **Browser-automation / scraping infrastructure:** [BROWSER-AUTOMATION VENDOR NAME, if any]
- **Logging / analytics infrastructure:** [LOGGING/ANALYTICS VENDOR NAME, if any]

We engage processors only to the extent necessary, under contract, and we remain
accountable for their compliance.

---

## 11. Cross-border transfers (s.16)

Your personal data is intended to be processed **in / for India**. Where any
processor or infrastructure provider listed in Section 10 stores or processes data
**outside India**, such transfer is made only to the extent permitted by **s.16 of
the DPDP Act** and subject to any restrictions the Central Government may notify on
transfers to particular countries. *(Confirm the actual data-residency and transfer
posture of each vendor before publication — see template warning.)*

---

## 12. Security safeguards & data-breach handling (s.8(3)–(6))

- **Reasonable security safeguards (s.8(5)):** We implement reasonable technical and
  organisational security measures to protect your personal data — including
  encryption in transit, access controls, and restricted access to the
  IP + geolocation store, which we treat as a sensitive store.
- **Technical & organisational measures (s.8(4)):** We maintain appropriate
  technical and organisational measures to ensure, and to be able to demonstrate,
  effective compliance with the DPDP Act.
- **Data accuracy (s.8(3)):** Where personal data is used to produce a result or is
  disclosed onward, we take reasonable steps to ensure it is accurate, complete,
  and consistent for that purpose.
- **Breach notification (s.8(6) read with DPDP Rules 2025 Rule 7):** In the event of
  a personal-data breach, we will follow a **two-stage** process: (a) on becoming
  aware, intimate the Data Protection Board and affected Data Principals **without
  delay** with the particulars then available; and (b) provide the Board a
  **detailed report within 72 hours** (extendable with the Board's permission)
  covering circumstances, mitigation, cause findings, and remedial measures. We do
  not treat this as a single flat 72-hour deadline.

---

## 13. Children's data (s.9; DPDP Rules 2025 Rule 10)

KartCompare is **not directed at, and is not intended for use by, children**. A
"child" is anyone **under 18 years of age** (s.2(f)).

- We do not knowingly process the personal data of a child without **verifiable
  parental / lawful-guardian consent** (s.9(1)).
- We do **not** track, behaviourally monitor, or direct targeted advertising at
  children (s.9(3)).
- By using KartCompare and granting consent, you confirm you are **18 or older**,
  or that a parent/guardian is providing verifiable consent on a child's behalf.
- If we learn we have collected a child's data without the required consent, we will
  delete it. *(Note: DPDP Rules 2025 Rule 10/Rule 11 prescribe verifiable-consent
  mechanics and certain exemptions — confirm applicability before launch.)*

If you believe a child has used the service, contact our Grievance Officer
(Section 9).

---

## 14. Consent Manager

We do **not** currently route consent through a registered Consent Manager. If we
later adopt a **Consent Manager** registered with the Data Protection Board
(s.6(7)–(8); DPDP Rules 2025 Rule 4 / First Schedule), we will update this policy
and you will be able to give, manage, and withdraw consent through it.

---

## 15. Significant Data Fiduciary

KartCompare does not currently expect to be a **Significant Data Fiduciary**
("SDF"). If the Central Government notifies us as an SDF under **s.10** (based on
volume/sensitivity of data and risk), we will appoint an India-based Data
Protection Officer and an independent data auditor, and conduct periodic Data
Protection Impact Assessments and audits, as required.

---

## 16. Changes to this policy

We may update this Privacy Policy from time to time. The "**Last updated**" date
and "**Policy version**" at the top will change accordingly. Where changes are
material, we will provide prominent notice and, where required, seek fresh consent
before the change affects your data. Continued use after the effective date of an
update constitutes acceptance of the revised policy, subject to your right to
withdraw consent.

---

## 17. Contact

Questions about this policy or your personal data:

- **Data questions (s.8(9) contact person):** [DPO/CONTACT PERSON NAME] — [DPO/CONTACT EMAIL]
- **Grievances (Grievance Officer):** [GRIEVANCE OFFICER NAME] — [GRIEVANCE OFFICER EMAIL]
- **General:** [CONTACT EMAIL]
- **Operator:** [COMPANY LEGAL NAME], [REGISTERED ADDRESS]

---

*This template was prepared as legal information, not legal advice. Statutory
section numbers and prescribed periods must be verified against the primary text of
the DPDP Act, 2023 and the DPDP Rules, 2025, and a qualified Indian advocate must
review and finalise this document before it is published or relied upon.*
