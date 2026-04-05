---
stepsCompleted: [1, 2, 3]
inputDocuments:
  - '_bmad-output/planning-artifacts/prd.md'
  - '_bmad-output/planning-artifacts/research/market-retail-order-lifecycle-research-2026-03-29.md'
  - '_bmad-output/planning-artifacts/research/domain-search-recommendations-crosssell-upsell-research-2026-03-29.md'
---

# UX Design Specification — Karthik-Project

**Author:** karthik
**Date:** 2026-04-01

---

## Executive Summary

### Project Vision

[Product Name] is a retailer-embedded AI search, discovery, and recommendations platform giving mid-market retailers in India and the Middle East the same search intelligence that enterprise retailers pay millions to build. Retailers onboard in minutes, consumers get voice-native (India) and chat-native (India + Middle East, English + Arabic) search experiences, and a built-in copilot lets non-technical retail admins configure search behavior in plain English or Arabic — no developer required. Free to start. Intelligence compounds with every search.

**Core UX promise:** "No tech team needed. Ever." (SMB) / "Your merchandising team moves 5x faster." (Enterprise)

### Target Users

**Retailer-side (B2B — pays, configures, benefits from intelligence):**

| Persona | Who | Context | Device | Primary UX Surface |
|---|---|---|---|---|
| Sunita | SMB owner | Non-technical, WhatsApp-first, manages everything | Mobile | Copilot-first dashboard |
| Ravi | Team member / merchandiser | More fluent, catalog-focused | Desktop | Dashboard-first + copilot drawer |
| Rohan | Enterprise digital director | Analyst team, MarTech stack, SSO | Desktop | Dashboard-first, copilot as co-pilot |
| Arjun | Developer integrator | API-first, values documentation | Desktop | API settings |

**Consumer-side (B2C — uses, doesn't pay, drives retailer retention):**

| Persona | Who | Context | Device | Primary UX Surface |
|---|---|---|---|---|
| Priya | Indian consumer | Hinglish, shops at 10:30pm, hates scrolling | Mobile 3G/4G | Voice + text widget |
| Fatima | Middle East consumer | Arabic-first, high standards, RTL | Mobile | Arabic chat widget |

**Internal:**
- Platform ops team — retailer health matrix, churn signals, upgrade intent

### Key Design Challenges

1. **Dual-audience, single platform** — Retailer admin experience (B2B, dashboard-heavy, copilot-driven) and consumer experience (B2C, embedded widget, zero friction) must be designed for entirely different contexts, devices, and mental models — built as one product.

2. **Multi-language + RTL in a single widget** — Hinglish voice, Arabic RTL chat, and English must feel native in each language. RTL layout and voice UX for 3G environments in Tier 2 India are hard constraints, not edge cases.

3. **Zero-effort onboarding for non-technical users** — Getting a non-technical retailer from signup to first live search result in ≤10 minutes with no developer help is a UX challenge as much as a technical one.

4. **Copilot discoverability** — Most retailers have never used a natural language config tool. A blank cursor is anxiety-inducing. The copilot must always display 3 suggested prompts when empty. Slash `/` reveals the full command palette.

5. **Cold-start confidence** — Demo-mode analytics, catalog health score, and the 2-minute preview search all serve the same UX goal: making the retailer feel value before real data exists.

6. **Consent UX as trust architecture** — DPDP consent inline in the widget, one sentence + one tap, never a modal overlay. Minimise friction without compromising compliance.

7. **Widget CSS isolation** — The embedded widget must be fully isolated (Shadow DOM) from host page CSS to prevent RTL layout corruption, font failures, and style overrides across diverse storefront environments.

8. **Copilot impact transparency** — Every destructive copilot action requires a structured impact preview: Rule stated plainly / SKUs affected (red if large) / Duration selector / Undo instruction. Retailers must not accidentally hide inventory.

9. **Role-determined interface architecture** — There is no single primary interface. The retailer's RBAC role determines default landing state and copilot prominence. This must be established before any screen design begins.

### Design Opportunities

1. **The "2-minute preview" as a ceremony** — When the retailer's own product appears in live search for the first time, this is the emotional hook. Full-screen moment, product image visible, *"Your store is now searchable"* — not a spinner completing.

2. **Copilot as anti-dashboard with slash-command discovery** — Natural language replaces config screens. Adapt Notion's `/` command palette: typing `/` reveals scrollable suggested commands with examples. Discoverability without documentation.

3. **Reverse the analytics dashboard** — Build a prioritised to-do list where every insight has a one-tap next action. The framing is *"Here's what to do next"*, not *"Here's what happened."*

4. **Digest as one-tap copilot entry** — The digest subject line *is* the top insight. Each insight inside links to the dashboard with the copilot pre-loaded and the command pre-filled. Reading the digest and acting on it is one flow.

5. **Show value before signup** — ROI calculator on landing page (*"You lost ₹34,000 last week"*) → signup. Consumer widget works in anonymous demo mode before account creation.

6. **Health score as top-of-funnel hook** — Referral landing pages show a live health score demo. The Catalog Health Score is a sales tool, not just an internal metric.

7. **Zero-result queries as procurement signals** — Empty searches become inventory intelligence: *"47 customers searched 'sustainable cotton' this week — consider adding it."*

8. **Proactive copilot reversal** — For the proactive layer, the copilot drives: *"I found a gap. Approve this fix? [Yes / Tell me more / Skip]"* — retailer steers rather than initiates.

9. **Magic-link re-entry** — Every digest and WhatsApp message deep-links directly into the dashboard in a logged-in state. No login wall on re-engagement.

10. **Threshold progress as motivation** — The 100-SKU analytics unlock and 200-searches/week upgrade signal are milestones, not walls. Show them as progress bars with accelerator actions.

### UX Principles

| Principle | Expression |
|---|---|
| Invitation over utility | *"Ask your store"* not *"Search"* |
| Ceremony over progress | The 2-minute moment deserves choreography |
| Action over reporting | Every dashboard insight has a next-action tap |
| Copilot as entry point | Onboarding, config, and recovery all route through the copilot |
| Eliminate empty states | Demo data, health score, and priors mean retailers never face a blank screen |
| Value before commitment | Show the ROI leak before asking for signup |
| Re-entry is a product moment | Every digest/drip link is a magic-link — zero login friction on return |
| Limits are goals, not walls | Search caps and thresholds use progress + celebration language |
| Co-equal surfaces | Dashboard and copilot are peers — neither is a sub-panel of the other |
| Role determines default | Interface hierarchy is set by RBAC role, not product assumption |

### Role-Based Interface Defaults

| Role | Default Landing | Copilot Placement | Dashboard Access |
|---|---|---|---|
| Owner (Sunita) | Copilot-first + dashboard panel | Centre-screen, prominent | Full — opens as panel |
| Merchandising Manager (Ravi) | Dashboard-first + copilot drawer | Right-rail, accessible | Full |
| Read-Only (analyst) | Dashboard only | Hidden | Full (read) |
| Developer (Arjun) | API settings | Not present | None |
| Platform Admin (internal) | Health matrix | Not present | All tenants |
| Enterprise (Rohan) | Dashboard-first | Co-pilot mode — proposal-based | Full |

### Critical UX Patterns

| Pattern | Trigger | Behaviour |
|---|---|---|
| Voice query echo | After every voice search | Display *"You searched for: [query]"* — tappable to correct |
| Copilot impact preview card | Before any destructive rule | Rule / Affected SKUs (red if >50) / Duration / Undo path |
| Success-framed upgrade prompt | At 80% search volume | Celebration language + overflow explanation — never scarcity framing |
| Magic-link re-entry | Every digest/drip touchpoint | Opens dashboard authenticated, pre-navigated, zero login wall |
| Threshold progress UI | <100 SKUs or <200 searches/week | Visual progress toward unlock with accelerator actions |
| Widget isolation layer | All embedded consumer contexts | Shadow DOM, Arabic font bundled, RTL pre-applied |

---

## Core User Experience

### Defining Experience

This product runs two interdependent core loops simultaneously:

**Retailer Loop — Insight → Action → Proof**
The retailer's primary experience is a closed feedback cycle: the analytics surface an insight (zero-result gap, trending query, conversion drop), the copilot makes acting on it effortless (one natural language command, previewed before execution), and the attribution dashboard closes the loop with proof (revenue attributed to that action). The product earns trust one closed loop at a time.

**Consumer Loop — Intent → Match → Discovery**
The consumer's primary experience is a single frictionless moment: express intent (voice, text, or Arabic chat), receive the right product immediately, discover something they didn't know they wanted (cross-sell). Every design decision in the widget is in service of this moment never failing.

**The interdependence:** Consumer searches generate retailer insights. Retailer copilot actions improve consumer results. The product strengthens both loops simultaneously — search quality is the sensor, analytics is the value.

### Platform Strategy

**Consumer Widget — Embedded, Mobile-First, Cross-Platform**
- Delivery: JavaScript embed (single `<script>` tag) into any storefront
- Primary device: Mobile (70%+ of India/ME e-commerce traffic is mobile)
- Input modes: Voice (Sarvam AI, India), text chat (Arabic + English), typed search
- Rendering: Progressive enhancement — works on 3G without service worker
- Isolation: Shadow DOM — fully isolated from host page CSS and JS
- RTL: Pre-applied on page load, Arabic font bundled (Noto Naskh Arabic)
- Consent: Inline, single-tap, before first query — never a modal overlay

**Retailer Dashboard — Role-Determined, Responsive**
- Primary device: Mobile for SMB owners (Sunita); Desktop for merchandisers and enterprise (Ravi, Rohan)
- Framework: Responsive web — no native app required for MVP
- Default landing: Role-determined (Owner → copilot-first; Manager → dashboard-first; Read-only → analytics view)
- Secondary channel: WhatsApp Business API (digest + one-way notifications, India Free/Starter tier)

**Developer Surface — Desktop, API-First**
- OpenAPI spec + interactive docs
- Sandbox environment with zero real consumer data
- JS widget embed as alternative to full API integration

**Internal Ops — Desktop, Health Matrix**
- Retailer health matrix refreshed every 15 minutes
- No consumer-facing surfaces

### Effortless Interactions

**Must require zero thought (by persona):**

- **Sunita:** Catalog sync is invisible — connects Shopify, products appear. No configuration required. The platform configures itself.
- **Sunita:** Copilot always has 3 suggested prompts. She never faces a blank cursor wondering what to ask.
- **Priya:** Voice search activates with one tap. No permissions dialog on repeat visits. Results appear without a loading state on warm queries.
- **Fatima:** Arabic text renders RTL immediately on first keystroke. No layout shift. No font flash. It simply works.
- **Arjun:** Widget integration is one `<script>` tag. Retailer ID is the only required parameter.

**What happens automatically without user intervention:**
- Catalog re-syncs when Shopify inventory changes
- Recommendations upgrade from rules-based to behavioral as data accumulates
- Auto-configuration engine selects optimal search parameters per catalog domain
- Zero-result queries log to analytics without retailer action
- Consent state persists — consumers never see the consent prompt twice

**Where we eliminate steps competitors require:**
- No manual embedding model selection (auto-configured)
- No synonym dictionary to maintain (auto-surfaced from zero-result gaps)
- No developer required for widget installation (Shopify OAuth or single script)
- No separate analytics tool (built-in, day-1 demo data)
- No agency required for onboarding (≤10 minutes, self-serve)

### Critical Success Moments

**Make-or-break moments — these must never fail:**

| Moment | Persona | What Must Happen |
|---|---|---|
| **The 2-minute preview** | Sunita | Her own product appears in search before full sync. Full-screen ceremony. *"Your store is now searchable."* This is the sell. |
| **First voice query** | Priya | Hinglish understood correctly, results appear in <300ms warm. Voice query echo shows what was heard. Zero blank results — closest match always fires. |
| **First Arabic search** | Fatima | RTL renders instantly, results are culturally appropriate, cross-sell label reads *"يرتديها معاً"* not a translated English phrase. |
| **First copilot action** | Sunita/Ravi | Command understood, impact preview shown, change applied, confirmation in plain language. Reversible in one command. |
| **First attributed sale** | Sunita | Dashboard shows the moment with ceremony — the query that drove it, the product, the revenue. Shareable. |
| **First digest action** | Sunita | Clicks a WhatsApp insight link, lands authenticated in dashboard with copilot pre-loaded. Acts without logging in. Closes the loop. |

**Make-or-break user flows:**
1. Shopify OAuth → catalog sync → widget embed → preview search (≤10 min end-to-end)
2. Consumer voice search → result → cross-sell → add to cart (≤4 taps, ≤300ms)
3. Digest insight → magic link → copilot action → confirmation (zero login friction)
4. Copilot destructive command → impact preview → confirm/cancel → undo if needed

### Experience Principles

| Principle | What It Means in Practice |
|---|---|
| **The sensor and the value are one** | Every consumer search improves retailer intelligence. Design both loops to reinforce each other. |
| **Zero configuration is the goal** | Every setting that exists is a UX failure waiting to happen. Auto-configure, then let the copilot handle exceptions. |
| **The first result must be right** | For Priya and Fatima, the first search result is the product's entire reputation. Relevance is non-negotiable. |
| **Proof closes the loop** | Retailers only trust the platform when they can see attributed revenue. Every action needs a visible outcome. |
| **The copilot earns trust incrementally** | Start with low-stakes commands (synonyms, boosts). Never let the first copilot action be a destructive one. |
| **Every touchpoint is a re-entry point** | WhatsApp message, email digest, activation drip — all are magic-link doors back into the product. |
| **Automation is invisible, control is visible** | The platform does things automatically, but always tells the retailer what it did and lets them undo it. |
