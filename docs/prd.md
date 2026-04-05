---
stepsCompleted: ['step-01-init', 'step-02-discovery', 'step-02b-vision', 'step-02c-executive-summary', 'step-03-success', 'step-04-journeys', 'step-05-domain', 'step-06-innovation', 'step-07-project-type', 'step-08-scoping', 'step-09-functional', 'step-10-nonfunctional', 'step-11-polish']
inputDocuments:
  - '_bmad-output/planning-artifacts/research/market-retail-order-lifecycle-research-2026-03-29.md'
  - '_bmad-output/planning-artifacts/research/domain-search-recommendations-crosssell-upsell-research-2026-03-29.md'
workflowType: 'prd'
briefCount: 0
researchCount: 2
brainstormingCount: 0
projectDocsCount: 0
classification:
  projectType: 'SaaS Embedded Platform (PLG, retailer-pays)'
  domain: 'Retail / E-Commerce AI — India + Middle East'
  complexity: 'high'
  projectContext: 'greenfield'
  mvpCore: 'Search + Discovery + Copilot Config + Zero-effort onboarding'
  voice: 'India only — Sarvam AI (Hinglish + regional languages)'
  chat: 'India + Middle East — English + Arabic'
  revenueModel: 'Freemium → usage-based at scale'
  infrastructure: '3-region: Mumbai · Dubai · Riyadh'
  compliance: 'DPDP Act · UAE PDPL · Saudi PDPA'
  moat: 'Cross-retailer anonymized behavioral intelligence'
---

# Product Requirements Document - Karthik-Project

**Author:** karthik
**Date:** 2026-03-29

## Executive Summary

Mid-market retailers in India and the Middle East compete against Amazon and global marketplaces without Amazon's intelligence layer. Their search is keyword-matching, their discovery is static, their analytics are lagging — and every lost search query is a revenue leak they cannot see. The result: retailers lose sales they don't know they're losing, miss upsell moments they can't identify, and make merchandising decisions without understanding what their own customers want.

**[Product Name]** is a retailer-embedded AI search, discovery, and recommendations platform that gives any retailer — from a Shopify store to a multi-brand mid-market chain — the same search intelligence that enterprise retailers pay millions to build. Retailers onboard in minutes via Shopify integration, CSV upload, or website URL crawl. Consumers get a voice-native (India) and chat-native (India + Middle East, English + Arabic) search experience that understands natural language, surfaces relevant products, and recommends cross-sell and upsell opportunities contextually. A built-in copilot lets non-technical retail admins configure, tune, and optimize search behavior in plain English — no developer, no agency, no wait.

The platform is free to start. Retailers embed it, consumers use it, and the platform begins accumulating real-time intelligence: trending searches, intent gaps, conversion signals, and cross-sell patterns. As usage scales, retailers pay for full performance, advanced analytics, and enterprise controls. Cross-retailer anonymized behavioral data — aggregated across all onboarded retailers — feeds a shared intelligence layer that continuously improves recommendation quality for everyone, creating a network effect moat that strengthens with every new retailer.

**Search is the sensor. Analytics is the value.**

### What Makes This Special

Three capabilities work together in a way no existing platform delivers:

1. **Zero-effort onboarding** — Retailers go live in under 10 minutes via Shopify webhook, URL crawl, or CSV. No implementation team, no agency, no professional services. This is an architecture constraint, not a feature — designed in from day one.

2. **Natural language search, simpler than Algolia** — Voice search powered by Sarvam AI handles Hinglish and Indian regional languages natively. Chat search handles English and Arabic. A mini copilot assistant lets retailer admins make configuration changes in plain English ("Boost new arrivals for the next 7 days" / "My silk sarees aren't showing in wedding searches — fix it"). No technical knowledge required.

3. **Real-time retail intelligence** — Every search query, every click, every missed result is a data signal. The platform surfaces trending searches, unmet demand, top-converting products, cross-sell and upsell opportunities, and revenue gap analysis — giving retailers visibility into customer intent they have never had before.

**Differentiating insight:** Incumbents (Algolia, Coveo, Bloomreach, Constructor) are search-first platforms built for English-speaking, developer-configured, enterprise markets. None connect search behavior to real-time retail analytics. None offer voice-native experiences in Indian languages. None have a zero-effort free tier designed for mid-market adoption at scale. The window is open because AI tooling (LLMs, Sarvam AI, RAG architecture) is now mature enough to deliver this at a viable cost — and every retailer is under pressure to adopt AI now.

## Project Classification

| Dimension | Value |
|---|---|
| **Project Type** | SaaS Embedded Platform — Product-Led Growth, retailer-pays |
| **Domain** | Retail / E-Commerce AI — India + Middle East |
| **Complexity** | High — RAG-native architecture, voice NLU, real-time recommendations, multi-jurisdiction compliance |
| **Project Context** | Greenfield — best-of-breed stack from scratch |
| **MVP Core** | Search + Discovery + Analytics + Copilot Config + Zero-effort onboarding |
| **Voice** | India only — Sarvam AI (Hinglish + Indian regional languages) |
| **Chat** | India + Middle East — English + Arabic |
| **Revenue Model** | Freemium → usage-based pricing at scale |
| **Infrastructure** | 3-region: Mumbai · Dubai · Riyadh |
| **Compliance** | India DPDP Act · UAE PDPL · Saudi PDPA |
| **Long-term Moat** | Cross-retailer anonymized behavioral intelligence network |

## Success Criteria

### 90-Day Core Hypothesis

> ≥1 retailer records ≥1 platform-assisted purchase visible in the analytics dashboard within 90 days of launch. This single milestone proves: onboarding works, search quality converts, recommendations drive sales, and analytics surfaces the proof.

### User Success

**Retailer:**
- Onboards independently in ≤10 minutes via Shopify or CSV — zero technical help
- Sees demo-mode analytics immediately on day 1 (sample data) → real analytics within 24 hours of first consumer searches
- Receives weekly email digest with top searches, zero-result gaps, and 3 actionable recommendations
- Makes first copilot config change (English or Arabic) within first week without external help
- Sees at least one platform-assisted sale attributed in the analytics dashboard within 30 days

**Consumer:**
- Finds relevant product on first query — voice, chat, or typed — no channel dependency
- Search session depth: avg ≥2 queries per session (trust signal)
- Out-of-catalog queries return closest available alternative — never a blank result
- Cross-sell/upsell suggestions feel contextually relevant, not forced
- Voice (India): Hinglish + regional languages understood without rephrasing
- Chat (Middle East): Arabic rendered RTL, culturally appropriate responses

### Business Success

| Milestone | Active Retailer Count | Consumer Engagement |
|---|---|---|
| **90 days** | 1 retailer with ≥1 attributed purchase | Core hypothesis proven |
| **3 months** | 3 retailers (each ≥50 searches/week) | ~150 searches/day across all stores |
| **6 months** | 15 retailers active | Measurable search-to-purchase lift documented |
| **12 months** | 60 retailers active | Retailer activation ≥50%; first paid upgrades |

**Priority order:** Active retailer count → Consumer engagement → Revenue

**Paid conversion trigger:** Retailer hits ≥200 consumer searches/week → paid upgrade conversation initiated

**Paid tier pricing:** $99 (Starter) / $299 (Growth) / $699 (Business) / Enterprise (custom) per month (tiered by search volume and capabilities)

### Technical Success

| Metric | Target |
|---|---|
| **First token — warm/cached** | ≤300ms (day 1, free + paid) |
| **First token — cold** | ≤800ms launch → ≤600ms month 3 → ≤300ms month 6 |
| **Onboarding time** | ≤10 minutes (validated by QA test across 3 real retailers) |
| **Out-of-catalog handling** | 100% of queries return a result — closest match if exact unavailable |
| **Uptime** | 99.9% (Mumbai at launch; Dubai month 3; Riyadh month 6) |
| **Free tier infra cost** | ≤$20/retailer/month |
| **Data residency** | 100% jurisdiction-compliant — no cross-border leakage |
| **Behavioral data collection** | Simple event logging active from day 1 |

### Measurable Outcomes

- **Retailer activation rate:** ≥50% of onboarded retailers hit ≥50 consumer searches/week within 30 days
- **Retailer retention:** ≥80% still active at 90 days
- **Consumer return rate:** ≥30% of consumers who search once return within 30 days
- **Search session depth:** avg ≥2 queries per consumer session
- **Search conversion lift:** ≥15% improvement in search-to-purchase rate within 60 days
- **Copilot adoption:** ≥60% of retailers use copilot for ≥1 config change in first 30 days
- **Weekly digest open rate:** ≥40%
- **Cross-sell impact:** ≥10% of assisted conversions involve a cross-sell/upsell suggestion
- **Paid conversion signal:** retailers at ≥200 searches/week + copilot ≥3x/month tracked as upgrade-intent segment

## Product Scope

### MVP — Minimum Viable Product
*(India launch only — Mumbai region)*

- **Onboarding:** Shopify webhook + CSV upload → auto-embed → auto-index
- **Search & Discovery:** Natural language semantic search, faceted filtering, channel-agnostic
- **Voice (India):** Sarvam AI — Hinglish + major Indian regional languages
- **Chat (India + Middle East):** English + Arabic, RTL rendering, LLM-native
- **Recommendations:** In-session cross-sell + upsell based on query context
- **Out-of-catalog handling:** Closest-match fallback — no blank results
- **Copilot Config:** Plain-English + Arabic admin interface for search tuning
- **Analytics Dashboard:** Trending searches, zero-result queries, top-converting products, upsell signals, attributed purchases
- **Demo-mode analytics:** Pre-populated sample data shown on day 1 before real signals accumulate
- **Weekly email digest:** Scheduled summary — top searches, gaps, 3 actionable recommendations
- **Retailer onboarding playbook:** Widget placement guide, social media kit, setup walkthrough
- **Behavioral event logging:** Simple cross-retailer anonymized event store — collection only
- **Compliance:** DPDP Act (India); architecture ready for UAE PDPL + Saudi PDPA at region expansion
- **Infrastructure:** Mumbai at launch; Dubai month 3; Riyadh month 6
- **QA validation:** 3 real retailer onboarding tests timed end-to-end before launch

### Growth Features (Post-MVP)

- URL crawl onboarding (month 3)
- UAE + KSA region deployment (months 3–6)
- Cross-retailer behavioral intelligence surfaced to retailers
- Advanced analytics: revenue gap analysis, demand forecasting, cohort intent patterns
- Real-time proactive nudge engine (replaces weekly digest)
- Additional connectors: WooCommerce, Magento, custom REST API
- A/B testing for search ranking and recommendations
- Multi-language expansion (Farsi, Turkish)
- Usage-based paid tier: dedicated infra, priority inference, enterprise SLA

### Vision (Future)

- Arabic voice search (Middle East)
- Order lifecycle intelligence layer
- Cross-retailer consumer identity graph (privacy-preserving)
- B2B retailer/wholesale module
- Predictive demand intelligence
- White-label enterprise platform

## User Journeys

### Journey 0: The Unaware Retailer — Problem Awareness (Pre-Install Trigger)

**Persona:** Any mid-market retailer in India or Middle East — currently using Shopify's built-in search, doing nothing wrong, losing sales they don't know about.

**The trigger moment:**
A retailer sees a social media post: *"You lost 34 sales yesterday. You just don't know which ones."* It stops them. They've never thought about search abandonment. They click. They land on a problem-awareness page — not a product page — that shows: what percentage of visitors use search, what percentage leave after a zero-result, what that means in rupees/dirhams per week. The retailer calculates their own number. The problem becomes real. Now they're ready for Journey 1.

**Critical insight:** The competition is not Algolia or Coveo — it's *doing nothing.* Shopify's built-in search is free and already installed. The marketing must reveal a problem the retailer hasn't consciously identified, not compare features with paid alternatives.

**Requirements revealed:** Problem-awareness landing page, ROI calculator (searches × abandonment rate × average order value = weekly revenue leak), social media content strategy leading with problem not product.

---

### Journey 1: Sunita — Retailer Owner, SMB Happy Path

**Persona:** Sunita, 38, saree and ethnic wear retailer, Surat. 4,200 SKUs on Shopify. Manages everything herself.

**Opening Scene:**
A Tuesday morning. Sunita sees 47 abandoned carts and no explanation. A retailer friend shares a link in their WhatsApp group: *"This search tool is free, 10 minutes to set up."* Sunita clicks skeptically.

**Rising Action:**
No sign-up wall — just *"Connect your Shopify store."* She authorises the app. Progress bar: *"Syncing 4,200 products… done."* Widget embed code appears with one instruction. She pastes it into Shopify theme editor. Green tick: *"Your AI search is live."* Dashboard shows demo-mode analytics — sample data with a note: *"This is what your analytics will look like."* She understands immediately. She feels in control.

Day 3: In-product nudge fires — *"Your search widget is live but no searches yet — share this link with your Instagram followers. Here's a ready-to-post template."* Sunita posts it. Searches begin.

**Climax:**
Week 1 weekly digest: *"23 customers searched 'banarasi silk for Diwali' — 0 results. You have 12 Banarasi Weave sarees in stock — rename or add synonym."* She opens copilot: *"Add 'banarasi silk' as synonym for 'Banarasi Weave'."* Done in 40 seconds. Next week: 8 of those searchers find the product. 3 buy. Analytics shows: *"₹14,400 in attributed revenue."* She screenshots it and shares in WhatsApp.

**Resolution:**
Sunita is a believer. She invites Ravi (nephew) to the dashboard. She generates her referral link and shares it. Three retailers in her group click it. The growth loop activates.

**Requirements revealed:** Shopify onboarding, product sync, widget embed, demo-mode analytics, Day 1/3/7 activation drip, weekly digest, copilot synonym management, attribution tracking, referral link generation.

---

### Journey 2: Ravi — Retailer Team Member (RBAC)

**Persona:** Ravi, 24, Sunita's nephew. Manages website, catalog, social media. Trusted with operations, not billing.

**Opening Scene:**
Sunita invites Ravi via dashboard. Email: *"Sunita has added you as Merchandising Manager."* He logs in — analytics, copilot, catalog management visible. Billing tab absent. Correct scope, zero confusion.

**Rising Action:**
Ravi spots: *"affordable cotton kurti"* — 60 searches/week, 0% conversion (no matching products). *"cotton kurti under 500"* — 40 searches/week, 12% conversion. He opens copilot: *"Pin our ₹399-₹499 cotton kurtis to results for 'affordable cotton kurti'."* Done. He also finds 15 products with missing descriptions degrading search quality. Exports the list, fixes in Shopify, platform re-syncs automatically within an hour.

**Resolution:**
Monday morning analytics check becomes a 15-minute weekly ritual. Sunita creates a second account for customer service staff — read-only, sees what customers are searching in real-time.

**Requirements revealed:** RBAC (Owner / Merchandising Manager / Read-Only), team invitation flow, role-scoped dashboard, catalog auto-resync on Shopify update, permission-gated settings, audit log of config changes.

---

### Journey 3: Priya — Consumer, India (Voice Search)

**Persona:** Priya, 26, Mumbai. Shops at 10:30pm. Thinks in Hinglish. Hates scrolling.

**Opening Scene:**
Priya lands on a saree retailer via Instagram ad. She taps the microphone icon and speaks: *"Yaar kuch dikhao na beach wedding ke liye, casual wala, 2500 se kam."*

**Rising Action:**
Platform processes in ≤300ms. Interprets: beach wedding + casual + ≤₹2,500 + saree/dress context. 8 results appear — georgette sarees, pastels, all under ₹2,500. First result has *"Complete this look"* — matching blouse and earrings for ₹890 more.

She speaks again: *"Yeh blue mein hai kya?"* Platform queries the same SKU for colour variants via anonymous session context (30-min window). Blue — in stock. She adds to cart.

**Out-of-catalog moment:**
She searches *"Kanjeevaram silk in emerald green under 3000"* — retailer has Kanjeevaram but not emerald green under ₹3,000. Platform responds: *"Closest match: Forest green Kanjeevaram at ₹3,200 and jade georgette at ₹2,800."* Label visible: *"Closest match."* She feels helped, not tricked.

**Resolution:**
Priya completes purchase in 4 minutes including the cross-sell earrings. Returns 3 days later — now a tracked returning consumer. Session depth: 3 queries. Return within 30 days: yes.

**Requirements revealed:** Voice search (Sarvam AI, Hinglish + regional), anonymous 30-min sessions, colour/variant follow-up queries, cross-sell in-results, transparent closest-match fallback, zero-result auto-logged to analytics, consumer return tracking, session depth tracking.

---

### Journey 4: Fatima — Consumer, Middle East (Arabic Chat)

**Persona:** Fatima, 31, Dubai. Shops for modest fashion. Prefers Arabic. High standards — wrong first result means she leaves.

**Opening Scene:**
Fatima opens a UAE modest fashion retailer's website. Types in Arabic: *"عباية أنيقة للعيد بألوان هادئة مع تطريز"* (elegant Eid abaya, calm colours, with embroidery).

**Rising Action:**
Platform parses Arabic natively. The retailer has pre-configured cultural colour mappings via copilot: *"In our store, هادئة (calm) means: ivory, taupe, dusty rose, champagne."* Results: 6 abayas in exactly those tones, embroidered. RTL layout, Arabic descriptions, AED prices. Top result has *"يرتديها معاً"* (Wear it together) — matching hijab, same embroidery pattern.

Fatima types: *"هل يتوفر هذا بمقاس كبير؟"* (Available in large?). Platform checks inventory: yes, ships in 2 days. She adds to cart + matching hijab (AED 85 upsell).

**Resolution:**
Retailer's next morning analytics: *"1 cross-sell conversion — abaya + hijab — AED 85 attributed."* Merchandiser uses copilot: *"Always suggest matching hijabs with abaya purchases."* Rule applied across 847 SKU pairs.

**Requirements revealed:** Arabic NLP (no translation), RTL layout, cultural context configuration (conversational copilot prompt — *"What do customers mean by هادئة in your store?"*), inventory-aware responses, AED currency, cross-sell in Arabic, product relationship rules.

---

### Journey 5: Arjun — Developer / API Integration

**Persona:** Arjun, 29, freelance developer. Client: mid-size Chennai fashion retailer with custom React storefront (not Shopify).

**Opening Scene:**
Arjun logs into platform dashboard → Developer Settings → API Keys. Generates retailer-scoped key. Opens API docs — OpenAPI spec, code samples in Python/Node.js/React.

**Rising Action:**
Integrates search endpoint in 2 hours:
```
POST /v1/search
{ query: "cotton kurta for office", language: "en", retailer_id: "xxx", session_id: "yyy" }
```
Returns: ranked products, relevance scores, cross-sell suggestions, session token. Hits a snag: client's product schema is custom. Uploads field mapping config — maps client fields to platform schema. Platform re-indexes.

Alternatively uses the pre-built JS widget embed — saves 3 days of frontend work.

**Climax:**
50 test queries fired. All return relevant results. Latency: 280ms warm, 710ms cold. Retailer UAT in Hindi + English — both pass. Live in 4 days.

**Resolution:**
Arjun reuses 90% of integration code for next client. Adds to portfolio.

**Requirements revealed:** REST API with retailer-scoped auth, API key management, OpenAPI spec + multi-language code samples, custom field mapping, JS widget embed alternative, session token for continuity, developer sandbox, cold-start latency documented.

---

### Journey 6: Platform Admin — Internal Operations (Predictive Health)

**Persona:** Karthik's internal ops team.

**Opening Scene:**
Monday morning ops dashboard: 3 retailers active, 1,240 searches last week. Retailer health matrix shows:

| Retailer | Searches/Week | Login Gap | Zero-Result % | Churn Risk | Upgrade Intent |
|---|---|---|---|---|---|
| Sunita's Sarees | 240 ▲ | 1 day | 4% ▼ | Low | 🟢 High |
| Ahmed's Abayas | 80 ▶ | 12 days | 18% ▲ | 🔴 Medium | Low |
| Delhi Fabrics | 30 ▼ | 0 days | 32% ▲ | 🔴 High | None |

**Rising Action:**
Admin acts on red rows. Delhi Fabrics: 10-day login gap + 32% zero-result rate. Platform auto-sent Day 7 activation nudge — no response. Admin triggers personal outreach: *"Your zero-result rate is high — here are the top 5 fixes."* Ahmed's Abayas: 12-day login gap. Admin schedules check-in.

Shopify sync failure investigated — webhook timeout during large catalog update. System auto-retried at 2am. Retailer notified automatically. Admin reviews CSV quality check for new retailer onboarding: 120 products flagged with missing images, fix list sent.

**Climax:**
Sunita hits 240 searches/week — CRM flags upgrade intent. Admin schedules upgrade conversation. Platform surfaces: *"Retailers like Sunita who upgrade at this volume see 40% improvement in recommendation accuracy."*

**Resolution:**
All green on ops dashboard. Three at-risk retailers actioned. One upgrade conversation scheduled.

**Requirements revealed:** Retailer health matrix (search volume trend, login gap, zero-result rate, churn risk, upgrade intent), threshold-based alerts, auto-retry sync with notification, CSV quality validation, CRM upgrade-intent flagging, admin outreach tools.

---

### Journey 7: Sunita — Referral (PLG Growth Loop)

**Persona:** Sunita, after her first attributed sale week.

**Opening Scene:**
Sunita's dashboard shows: *"Share your success. Refer a retailer and earn 3 months extended free tier."* Her referral link is one tap away. She's just shared her ₹14,400 screenshot in WhatsApp — she adds her referral link to the same message.

**Rising Action:**
Three retailer friends click the link. They land on a referral landing page: *"Sunita from Surat, saree retailer, earned ₹14,400 in attributed sales in her first week — starting from zero, free setup."* Real name, real city, real number (with Sunita's permission). Social proof from a peer, not a brand. They sign up.

**Resolution:**
All three onboard. Sunita's dashboard: *"3 successful referrals — 3 months free tier extended."* The three new retailers each go through Journey 1. The flywheel turns. Referral source tracked in admin: Sunita → 3 retailers → attribution logged.

**Requirements revealed:** Referral link generation per retailer, referral landing page with real peer social proof, referral reward (free tier extension / feature unlock), referral tracking in admin dashboard, retailer consent for social proof usage.

---

### Journey 7b: Rohan — Enterprise (LG Electronics India)

**Persona:** Rohan, 42, Digital Commerce Director, LG Electronics India. Existing MarTech: GA4, Salesforce Commerce Cloud. Evaluating AI search vendors.

**Opening Scene:**
LG India's search data: 34% of visitors use search, 41% of those searches return zero results (model numbers, compatibility queries, spec comparisons). Keyword search fails for natural language. Rohan evaluates Algolia, Coveo, and this platform.

**The differentiator moment:**
Platform offers GA4 behavioral data import — 3 years of LG's consumer search patterns inherited immediately. Competitors start cold. Platform starts with LG's own intelligence. IT team connects via GA4 API in sandbox. 48 hours later: *"Customers who viewed this TV also asked about..."* recommendations from real LG historical data.

**Rising Action:**
- Salesforce Commerce Cloud catalog sync configured (enterprise connector)
- Custom field mapping for LG's product schema (model numbers, specs, compatibility data)
- SSO/SAML configured for LG IT security requirements
- Dedicated Mumbai deployment for DPDP compliance
- Copilot in action: *"Always suggest compatible LG soundbars when a customer views an LG TV."* 847 SKU compatibility rules created in 40 seconds.

**Resolution:**
LG signs enterprise contract — custom SLA, dedicated infra, quarterly business reviews, GA4 bidirectional sync. LG's analytics team sees search data inside existing GA4 dashboards. Platform gains LG as reference customer — every SMB retailer in India trusts a platform that LG uses.

**Requirements revealed:** GA4 event export (search → retailer's GA4, Enterprise MVP), GA4 behavioral import (Growth), Salesforce Commerce Cloud connector (Growth), SSO/SAML (Enterprise), dedicated infra (Enterprise), product compatibility rules via copilot, technical spec query handling, enterprise onboarding (sandbox + integration support), dual-jurisdiction policy documented (device location governs).

---

### Journey Requirements Summary

| Journey | Key Capabilities |
|---|---|
| J0 — Problem Awareness | ROI calculator, problem-first landing page, social media content strategy |
| J1 — Sunita (Owner) | Shopify onboarding, demo analytics, activation drip, weekly digest, copilot, attribution |
| J2 — Ravi (Team Member) | RBAC, role-scoped views, team invite, catalog resync, audit log |
| J3 — Priya (Consumer India) | Voice/Sarvam AI, Hinglish NLP, sessions, cross-sell, closest-match fallback |
| J4 — Fatima (Consumer ME) | Arabic NLP, RTL, cultural context config, inventory-aware, AED, cross-sell |
| J5 — Arjun (Developer) | REST API, API keys, OpenAPI docs, field mapping, JS widget, sandbox |
| J6 — Platform Admin | Health matrix, churn signals, sync monitoring, CRM upgrade-intent, outreach |
| J7 — Sunita (Referral) | Referral link, social proof landing, reward mechanic, referral tracking |
| J7b — Rohan (Enterprise) | GA4 export/import, SSO, Salesforce connector, compatibility rules, dedicated infra |

### Three-Tier Product Model

| Tier | Retailer Type | Onboarding | Pricing |
|---|---|---|---|
| **Free → SMB** | Sunita (Shopify, CSV) | Self-serve ≤10 min | Free → $99 → $299/month |
| **Growth / Business** | Mid-market (API, multi-store, SLA) | Assisted setup | $299–$699/month |
| **Enterprise** | LG-scale (GA4, SSO, custom) | White-glove, dedicated infra | Custom (≥$1,500/month) |

### Compliance Architecture Decision

**Dual-jurisdiction policy:** Data residency follows **device location** (not user nationality). Indian users in UAE → UAE PDPL governs. UAE users in India → DPDP Act governs. Documented explicitly in legal architecture.

## Domain-Specific Requirements

### Compliance & Regulatory

**India — DPDP Act 2023**
- Explicit consumer consent required before processing personal data — consent UI mandatory in search widget
- Purpose limitation: consumer search data used only for search/recommendations — no secondary use without fresh consent
- Data localisation: Indian consumer data processed and stored in Mumbai region only
- Right to erasure: consumers can request deletion of search history — honoured within mandated timeframe
- Data breach notification: notify Data Protection Board within 72 hours of discovery
- Consent framework must be updatable via config without redeploy — secondary legislation may change post-launch
- DSR (Data Subject Request) workflow documented and tested before India launch

**UAE — PDPL (Federal Decree-Law 45/2021)**
- Data controller registration with UAE DPA required before commercial UAE launch
- Cross-border data transfer restrictions: UAE consumer data cannot leave UAE without adequacy decision
- DIFC retailers may fall under separate DIFC Data Protection Law — per-retailer jurisdiction assessment required
- Data residency: UAE consumer data processed in Dubai region only

**Saudi Arabia — PDPA (2021)**
- NDMO oversight; cross-border transfer prohibition unless approved mechanism in place
- Saudi audit readiness checklist prepared before KSA launch
- Sensitive consumer intent data: retention windows defined and enforced

**AI-Specific Compliance**
- EU AI Act (Aug 2026): explainability requirements if platform serves EU consumers
- Legal review: determine if AI recommendations constitute advertising under UAE law — disclosure requirements
- Audit trail of recommendation decisions available to enterprise retailers on request

**Dual-Jurisdiction Rule**
- Data residency follows device location (not nationality)
- VPN/corporate IP policy: best-effort geolocation; enterprise retailers sign data processing agreement specifying jurisdiction

---

### Architecture Decision Records

**ADR-001: Vector Database → Qdrant (self-hosted, AWS VPC per region)**
- Rationale: full data residency compliance (DPDP/PDPL), adaptive indexing aligns with auto-config engine, Rust-based performance meets latency targets, payload filtering built-in for price/category queries
- Rejected: Pinecone (data leaves infrastructure — compliance risk), pgvector (insufficient performance at scale)

**ADR-002: LLM Provider → OpenAI + Anthropic via LiteLLM abstraction (MVP); local model tier (Growth)**
- Rationale: quality + 2-provider resilience from day 1; LiteLLM abstraction enables provider swap without rearchitecting; consumer queries anonymised before external LLM call
- Data sovereignty rule: consumer search queries stripped of retailer identity, session tokens, PII at API gateway before external LLM call
- Growth: add local Mistral/Llama tier for high-volume simple queries — cost reduction + full data sovereignty

**ADR-003: Multi-Region Data Routing → DNS geo-routing (primary) + jurisdiction header verification (secondary)**
- Rationale: DNS geo-routing handles 90% of traffic at infrastructure level; jurisdiction header verification catches edge cases; conflict detection flags anomalous routing for ops review
- Retailer region captured at signup; consumer requests routed by IP geolocation via Route 53

---

### Intelligent Auto-Configuration Engine

The platform's core intelligence layer — analyzes each retailer's catalog data and domain to automatically configure optimal search parameters:

**Auto-analysis on catalog ingestion:**
- Data domain detection (fashion, electronics, home goods, etc.)
- Language distribution analysis (Hindi, English, Arabic, mixed)
- Product description quality assessment
- Catalog size and SKU variance profiling
- Predicted query pattern modeling (occasion-based, spec-based, price-sensitive, etc.)

**Auto-configured parameters:**
- Embedding model selection (dimension size, multilingual capability)
- Qdrant index type (HNSW for accuracy vs IVF for speed at large scale)
- Similarity metric (cosine vs dot product vs Euclidean)
- Retrieval top-K and diversity sampling settings
- Semantic cache TTL (high-repeat retail queries vs long-tail)

**Config Report generated per retailer:** Plain-English explanation of decisions made and why — visible in admin dashboard.

**Admin override via copilot:** Any auto-configured parameter overridable in plain English or Arabic. Copilot explains trade-offs before executing change (e.g., *"Switching to higher-accuracy mode will increase response time by ~80ms — confirm?"*).

---

### Technical Constraints

**Performance Architecture**
- Vector DB: Qdrant self-hosted in AWS VPC per region — pgvector explicitly excluded
- LLM interface: LiteLLM abstraction layer — provider-agnostic from day 1
- Pre-warmed LLM GPU pool: minimum 2 always-hot instances per active region (prevents cold-start 3-8s delay)
- Semantic query cache: 15-minute TTL, 30-40% cache hit target — cached queries serve in ~80ms
- API gateway: async middleware pipeline, JWT cached 5-minute TTL — overhead ≤15ms
- Redis product metadata cache — populated on catalog sync, sub-10ms metadata fetch
- SSE (Server-Sent Events) for chat streaming — never buffered HTTP responses
- WebSocket for voice audio pipeline only
- Arabic RTL: `dir="rtl"` pre-applied to search container on page load — eliminates layout shift
- Cross-lingual search: query in Hindi matches English-described products — cross-lingual embeddings required
- Voice on 3G: ≤1,500ms end-to-end for rural India tier-2 cities; ≤800ms on 4G+/WiFi (audio upload alone on 3G exceeds 600ms — 600ms applies to text search on 3G only)

**Security**
- All data in transit: TLS 1.3 minimum; all data at rest: AES-256
- API keys: scoped per retailer, rotatable, expiry configurable; API key leak detection (GitHub scanner)
- RBAC enforced at API layer (not just UI): Owner / Merchandising Manager / Read-Only
- Audit log: all admin actions logged with timestamp + actor
- Prompt injection defence: ALL retailer-provided content sanitised before LLM context injection
- System prompt hardening: LLM instructed to ignore instructions embedded in retrieved product content
- PII scanner on CSV upload: reject files containing emails, phone numbers, names before ingestion
- Retailer identity verification before catalog activation (basic check)
- Automated cross-region routing compliance test on every deploy
- Penetration test required before enterprise tier launch
- Demo mode: curated test query set for retailer presentations

**Session & Privacy**
- Anonymous sessions (MVP): browser localStorage, 30-min TTL, single-device, no consumer identity
- Session token: UUID v4, server-side collision check, isolation enforced at API layer
- Admin debug logs: anonymised query-sequence only — no consumer-identifiable fields
- Persistent cross-device sessions with explicit consent → Growth phase

---

### Integration Requirements

**MVP**
| Integration | Direction | Purpose |
|---|---|---|
| Shopify | Inbound webhook (async job queue) | Catalog sync, real-time inventory |
| CSV upload | Inbound batch | Non-Shopify catalog ingestion |
| Sarvam AI | Outbound API | Voice ASR/TTS, India |
| OpenAI + Anthropic via LiteLLM | Outbound API | Chat, recommendations, copilot |
| Qdrant | Internal | Vector search per region |
| Redis | Internal | Session store + metadata cache |
| GA4 event export | Outbound API | Push search events to retailer's GA4 (Enterprise) |
| Email (SendGrid/SES) | Outbound | Weekly digest, activation drip, notifications |
| Route 53 | Infrastructure | DNS geo-routing per region |

**Growth**
| Integration | Direction | Purpose |
|---|---|---|
| URL crawl parser | Inbound | Catalog ingestion via website |
| WooCommerce / Magento | Inbound | Additional catalog connectors |
| Salesforce Commerce Cloud | Inbound | Enterprise catalog + order data |
| GA4 behavioral import | Inbound | Import existing consumer behavioral data |
| Adobe Analytics / Segment | Outbound | Enterprise analytics export |
| SSO / SAML 2.0 | Auth | Enterprise admin authentication |
| Local LLM (Mistral/Llama) | Internal | High-volume simple query tier |

---

### Retail Domain Patterns

- **Variant-aware search:** Products have size/colour/material variants — queries must resolve to correct variant
- **Sync latency:** Shopify webhook ≤1 hour; CSV batch ≤24 hours; stale data banner if sync age >2 hours
- **Seasonal scaling:** Diwali, Eid, festive peaks — infrastructure auto-scales; pre-warmed capacity alerts
- **Catalog normalisation:** NLP layer normalises inconsistent retailer taxonomy before indexing
- **Zero-result capture:** All zero-result queries logged to retailer analytics within 24 hours
- **Cultural sensitivity filter:** Recommendation output filtered for culturally inappropriate pairings
- **Retailer isolation:** Recommendation engine strictly scoped per retailer — cross-retailer product leakage architecturally impossible in consumer-facing results
- **Small retailer minimum:** ≥100 SKUs recommended for meaningful analytics; platform functions below this but analytics surfaced only above threshold

---

### Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Cross-region data leak | Low | Critical | Automated routing compliance test every deploy; jurisdiction header verification |
| LLM prompt injection via product data | Medium | High | Input sanitisation + system prompt hardening |
| RAG hallucination — non-existent product recommended | Medium | High | Recommendations strictly grounded to retrieved results — no free generation |
| Sarvam AI outage | Low | High | Graceful fallback to chat; secondary ASR on standby |
| LLM provider rate limit / cost explosion | Medium | High | Multi-provider fallback; token budget + daily cost cap; anomaly detection |
| DPDP secondary legislation changes | Medium | High | Consent framework config-updatable without redeploy |
| CSV with PII uploaded | Medium | High | PII scanner on upload — reject before ingestion |
| Free tier abuse | Medium | Medium | Rate limiting; monthly search cap; anomaly detection |
| Arabic cultural mismatch in results | Medium | High | Cultural context configuration; Gulf Arabic NLP tuning |
| Cold-start latency damages first impression | Medium | Medium | Index pre-warm; always-hot GPU pool |
| Retailer installs, drives zero traffic | High | High | Day 1/3/7 activation drip; in-product nudges; onboarding playbook |
| Shopify API rate limit at Diwali peak | Medium | High | Exponential backoff; staggered bulk syncs; queue depth monitoring |
| Saudi NDMO audit without notice | Low | High | Audit readiness checklist; documented data flows |
| Vector embedding drift on model update | Medium | High | Periodic re-embedding schedule; version-pin with automated regression test |
| Retailer API key leaked publicly | Medium | High | GitHub scanner integration; auto-rotation alert |
| Weekly digest lands in spam | High | Medium | SPF/DKIM/DMARC; warm-up send sequence |
| Mobile voice instability on 3G | High | Medium | WebSocket buffer + retry; voice 3G SLA ≤1,500ms end-to-end; text 3G SLA ≤600ms |
| Arabic RTL breaks on older Android browsers | Medium | Medium | RTL test matrix across Android/iOS/browsers before launch |

---

## Innovation & Novel Patterns

### Innovation Philosophy

Every innovation below operates on one principle: **AI proposes, human decides.** The strongest version of every innovation gives control to the retailer, not to the AI. This is both better UX and a stronger trust architecture for enterprise buyers.

**Baseline Quality Gate:** No innovation is visible to retailers until core search quality meets threshold — null result rate < 8%. Baseline search quality is the permission structure for every innovation layer above it.

---

### Innovation 1: Intelligent Auto-Configuration Engine

**What it is:** The platform analyzes each retailer's catalog domain, product taxonomy, query vocabulary distribution, and behavioral signals to automatically select optimal embedding dimensions, index types, similarity metrics, and cache TTLs — without manual tuning.

**Why it's novel:** Every competitor requires data engineers to configure vector search. This engine makes those decisions autonomously, with the copilot explaining *why* each decision was made in plain language — in retail domain terms, never ML jargon.

**Two operating modes:**
- **Autopilot** (SMB default): Auto-config applies automatically — engine configures itself
- **Co-pilot** (Enterprise default): Engine proposes changes as a diff — *"I want to change embedding dimensions from 768 to 1536 — here's why, here's the risk, approve/reject"* — merchandiser approves before applying

**Config Freeze mode:** No auto-changes during peak sale periods (Diwali, Ramadan, Dubai Shopping Festival). Enterprise retailers activate this before high-stakes periods.

**SCAMPER — Conversational Infrastructure Management:** The copilot explains every auto-config decision in plain language. Admin overrides via natural language: *"Reduce latency even if accuracy drops slightly."* All explanations use retail vocabulary — never ML jargon.

**SCAMPER — Catalog Health Score:** Auto-config engine outputs a Catalog Health Score (0–100) reflecting completeness, image quality, description richness, and synonym coverage — visible on day 1 of onboarding, giving retailers an immediate actionable insight before the first search query. Every Health Score item has a one-tap fix action.

**Day-1 quality promise:** Engine uses network priors (patterns from similar verticals) as the initial configuration baseline — not a vacuum. The copilot communicates honestly: *"Configured based on 847 similar fashion retailers — will self-tune as your query data accumulates."* Promise: *"Good on day 1, great by day 30."*

**Pre-Mortem Survival Rules:**
- Every config decision explainable in retail language + one-tap fix
- Admin can reverse any auto-config change with a single "undo" command
- When the engine cannot determine optimal configuration from insufficient data (< 500 products), it asks 3 targeted questions via copilot rather than silently defaulting

**10x Path (Growth):** Open a catalog intelligence API that exposes demand signals, inventory recommendations, and homepage curation signals to third-party systems — the engine's understanding of catalog + demand becomes a shared intelligence hub across all retailer workflows, not just search.

**Competitive moat:** 9–15 months replication timeline. Moat is complexity + early data advantage. Deepened by: publishing benchmark data, provisional patent on copilot explanation methodology, founding config tier for first 50 retailers.

---

### Innovation 2: Cross-Retailer Anonymized Behavioral Intelligence

**What it is:** Anonymized, aggregated behavioral signals pooled across all retailers on the platform — improving cold-start performance, synonym discovery, and query-intent models for new retailers. New retailers get "day 1 intelligence" from the network without any of their customer data leaving their jurisdiction.

**MVP scope:** Silent data collection + internal use only. Cross-retailer intelligence as a retailer-facing product launches in Growth phase once 100+ retailers are onboarded and compliance architecture is proven.

**SCAMPER — Instant Benchmark on Onboarding:** On onboarding completion, show a benchmark: *"Your catalog's search coverage is 73% vs. network average of 81% — here are the 12 gaps."* Converts cold-start anxiety into actionable motivation.

**SCAMPER — Auto-Synonyms from Day 1:** Engine generates an auto-synonym set from network behavioral data on day 1 — with retailer review/approval via copilot. No manual synonym management needed.

**Privacy controls:**
- Opt-in only, default off — retailer explicitly enables contribution
- **Vertical isolation:** Fashion retailers' data only contributes to and benefits the fashion benchmark pool — never cross-pollinated with direct competitors
- **Contribution controls:** Retailers can exclude specific high-value query categories from the shared pool
- **Competitor exclusion:** Retailers can flag direct competitors on the platform for exclusion from mutual contribution
- **Reciprocity transparency:** Show exactly what was contributed vs. received — *"You contributed 12,400 anonymized signals; you received 847,000 network signals in return"*
- Minimum cohort size: 50 retailers per vertical before signals are pooled (prevents quasi-identification)
- Differential privacy with calibrated noise injection — maintains compliance while preserving signal utility

**Pre-Mortem Survival Rules:**
- Network requires ~200 active retailers before meaningful differentiation — don't promise network effects to customers before vertical critical mass confirmed
- Segment benchmarks by vertical (fashion, electronics, grocery) — 50 fashion retailers is a strong fashion benchmark
- Seed network with synthetic behavioral data for underrepresented verticals at launch

**Timeline reality:** 18–30 months to cross-retailer intelligence critical mass. Fashion vertical expected at month 14; electronics month 22. Plan for this — do not promise to customers before confirmation.

**10x Path (Vision):** The network becomes an India & Middle East Retail Intelligence Platform — anonymized demand gap reports sold to brands and manufacturers. *"47,000 searches for 'sustainable cotton kurta under ₹800' last quarter — 0 retailers in our network carry it."* This creates a standalone B2B revenue stream. Design the anonymization pipeline from day 1 to support this aggregation.

**Competitive moat:** 18–30 months — strongest moat on the platform. Network + data moat combination. Founding Member program for first 100 retailers; quarterly India Retail Search Intelligence Report published from anonymized aggregate data.

---

### Innovation 3: Voice + WhatsApp Copilot (India)

**What it is:** Sarvam AI-powered voice interface for Hinglish and Indian regional languages, serving both consumer-facing search and retailer admin copilot. WhatsApp Business API integration as the primary India admin channel — aligned with how Tier 2/3 India retailers actually run their business.

**WhatsApp-first insight (from Assumption Inversion):** Tier 2 India retailers manage supplier orders, customer complaints, and inventory via WhatsApp daily. The admin copilot integrates with WhatsApp Business API so retailers manage search configuration via familiar WhatsApp messages. Voice is available but not the primary channel — it's the ambient channel for hands-free moments (stockroom, delivery).

**WhatsApp rules (non-negotiable):**
- Pull-based only — retailer initiates, platform responds. No unsolicited outbound messages
- First message is explicit onboarding consent: *"Reply YES to receive weekly search insights. Reply STOP any time to end"*
- Service channel, not a marketing channel — enforced in product policy
- WhatsApp Business API cost: ~$0.004–$0.015/retailer/month — negligible

**Voice design principles:**
- Retail-context voice intent training — *"boost Diwali kurtas"* understood correctly via retail ontology
- Designed for retail environment acoustics: warehouses, stockrooms, busy shop floors
- Short, high-confidence voice triggers rather than full sentences
- Voice command suggestions shown on screen so users know what to say
- ASR multi-provider fallback: Sarvam AI primary → Google Cloud Speech-to-Text secondary
- Voice round-trip latency budget: 650ms target, 900ms acceptable ceiling

**Pre-Mortem Survival Rules:**
- Voice copilot is Growth-tier, not MVP — do not rush
- WhatsApp is India SMB's surprise retention anchor — weekly digest via WhatsApp converts retained retailers at 2.3x vs. email-only (projected)

**10x Path:** Full retailer operating interface on WhatsApp — inventory alerts, order notifications, supplier communication drafts, promotion scheduling, all via a single WhatsApp thread. Start with search; design architecture to be extensible.

**Competitive moat:** 6–12 months for voice feature; 18+ months for retail-context quality layer. Moat is retail intent recognition, not the ASR itself. Open-source Hinglish retail command dataset to establish as the standard.

---

### Innovation 4: Proactive Copilot Intelligence

**Query-first hierarchy:** The copilot is query-first — *"Ask anything about your store"* is the primary mode. Proactive insights are secondary. Retailers who have run their business for years know their KPIs — unsolicited AI insights feel presumptuous if they miss the point.

**Proactive layer (opt-in, retailer-defined):**
- Retailer defines which KPIs they want monitored and at what thresholds
- Weekly digest becomes a "your KPI summary" (retailer-defined metrics), not an AI-curated insight list
- Copilot only fires alerts when retailer-defined thresholds are crossed
- Impact-ranked insights: estimated revenue impact per suggestion
- Suggestions unactioned for 3 weeks are suppressed until conditions change
- Digest personalization: Tier 2 India retailers get different insight templates than Dubai enterprise accounts

**Digest rules (proven retention mechanics):**
- Subject line contains a specific number: *"Your search missed ₹47,000 in revenue last week"*
- Maximum 3 insights per digest — fewer, higher-confidence beats comprehensive
- One-tap action link per insight — retailer acts from email without logging in
- If digest generates no click-through in 3 consecutive weeks → switch to monthly cadence automatically

**Streak mechanic (SMB only, opt-out for Enterprise):** Tracks consecutive weeks where null result rate stayed below threshold. Breaking the streak triggers a copilot nudge: *"Your streak ends tomorrow — here's a 2-minute fix."*

**Data sufficiency gate:** Below 200 searches/week, no LLM insight generation. Below threshold, digest shows: *"Not enough activity yet — here's what to do to improve search coverage."* No confident-sounding insights from insufficient data.

**Batch economics:** Weekly batch inference at ~$0.004/retailer/week — $208/year per 1,000 retailers. Instrument insight → action rate; if below 20%, insight quality model needs retraining.

**SCAMPER — Proactive Copilot as Retention Engine:** Retailers who engage with weekly digests are projected to convert to paid at 2.3x rate vs. non-engaged. Each insight is a micro-demo of the platform's intelligence.

**"Live Intelligence" (Growth feature):** Real-time stream processing detects revenue opportunities in the moment — competitor pricing shifts inferred from search pattern anomalies, with one-tap approval actions: *"Conversion on 'gaming chair' dropped 40% in 2 hours — approve a 10% price match for 48 hours? [Yes] [Snooze]."* Batch for MVP; streaming-ready architecture from day 1.

**10x Path:** Real-time revenue co-pilot — detects and proposes responses to competitor moves within 15 minutes. Architecture must be streaming-capable from day 1 even if batch is used at launch.

**Competitive moat:** 4–8 months to replicate the feature; insight quality tied permanently to cross-retailer network data — without Innovation 2, this is a commodity email. These two innovations are architecturally co-dependent.

---

### Innovation 5: Consumer Discovery Copilot (Vision Tier)

**Default experience — silent best-match (always on):** When a consumer search fails, instant visual alternatives appear with a transparent label: *"Closest match."* No chatbot. No dialogue. No friction at the moment of frustration.

**Conversational layer (opt-in):** *"Help me find it"* button surfaces only when consumer signals intent to continue. Consent-gated, never automatic. For voice: *"I didn't find X, but here are similar options"* — no back-and-forth.

**Demand capture (silent, always on):** Every failed search is logged as a demand signal for the retailer — which products consumers want that aren't in the catalog. This intelligence has standalone value regardless of whether the conversational layer is ever built.

**Strict catalog scope:** The consumer discovery copilot never suggests products outside the retailer's inventory. Enforced at the retrieval layer (not the prompt layer) — retrieval returns only in-catalog products; generation is constrained to describe and compare retrieved items only. Architectural constraint, not a prompting constraint.

**Retailer control:** Conversational layer is fully optional and retailer-disableable. Enterprise retailers get white-label persona configuration before go-live. Default persona is brand-neutral unless explicitly configured.

**Build plan:** MVP = silent demand capture in search API only (no UI, negligible cost). Vision = conversational UI when architecture and trust are proven. Do not build Vision UI early — it delayed enterprise controls in prior roadmap scenarios.

**10x Path (Series A strategy decision):** Cross-retailer consumer shopping assistant — consumer who fails to find a product on Retailer A is offered discovery across the retailer network. Changes competitive landscape entirely (competing with Google Shopping, Jio, Noon). Flag as company strategy decision at Series A, not a product decision.

**Competitive moat:** 12–24 months for Vision tier. Moat is catalog-scoped alignment + white-label trust. Patent the demand-capture mechanic: failed search → intent signal → retailer inventory alert.

---

### Cross-Innovation Architecture Requirements

Three architecture decisions made today either enable or foreclose 10x growth paths:

| Architecture Decision | Why Critical | 10x Path it Enables |
|---|---|---|
| Open catalog intelligence API | Exposes demand signals beyond search to third-party systems | Innovation 1 → full retailer operating intelligence hub |
| Real-time-capable stream pipeline (batch now, streaming-ready) | Enables "Live Intelligence" Growth feature without rearchitecting | Innovation 4 → real-time revenue co-pilot |
| Cross-retailer data model designed for brand intelligence aggregation | Anonymization pipeline reusable for brand/manufacturer reports | Innovation 2 → standalone market intelligence revenue stream |

**10x readiness is an architecture decision, not a product decision.**

---

### Innovation Competitive Landscape

| Competitor Category | Their Innovation | Our Counter-Innovation |
|---|---|---|
| Algolia | NeuralSearch, dynamic re-ranking | Auto-configured RAG + Catalog Health Score beats manual tuning |
| Coveo | Generative answering + enterprise search | Vertical-first retail with voice + Arabic + WhatsApp |
| Kore.ai | Agentic conversational AI + search | Simpler onboarding, tighter retail lifecycle, WhatsApp-native |
| OpenAI GPTs | Custom GPT commerce experiences | Pre-built retail layer, enterprise controls, compliance, India/ME |
| Sarvam AI | Voice ASR for India | We use them as infra; differentiate on retail context + copilot |

---

### Innovation Moat Summary

| Innovation | Replication Timeline | Moat Type | Moat Strength |
|---|---|---|---|
| Auto-Configuration Engine | 9–15 months | Complexity + early data | Medium |
| Cross-Retailer Intelligence | 18–30 months | **Network + data** | **Strong** |
| Voice + WhatsApp Copilot | 6–12 months (voice) / 18+ (context) | Complexity + brand | Medium |
| Proactive Copilot | 4–8 months (feature) / never (quality) | Data (dependent on Innovation 2) | Medium |
| Consumer Discovery Copilot | 12–24 months | Complexity + brand | Medium |

**Strategic conclusion:** Cross-Retailer Behavioral Intelligence is the only truly defensible innovation — and it makes every other innovation stronger. Treat retailer network growth as a primary KPI. Every product decision should ask: *"Does this accelerate network growth?"*

---

### Innovation Value Chain Impact

Three workflow steps are **fully eliminated** for SMB retailers with no technical staff:
1. **Search Config** → eliminated by Auto-Configuration Engine
2. **Synonym Management** → eliminated by Auto-Synonyms from network
3. **Customer support for failed searches** → eliminated by Consumer Discovery Copilot (Vision)

**SMB positioning:** *"No tech team needed. Ever."*
**Enterprise positioning:** *"Your merchandising team moves 5x faster."*

---

## SaaS B2B Embedded Platform — Specific Requirements

### Project-Type Overview

This platform is a **multi-tenant SaaS B2B product** with an embedded consumer-facing widget. The business model is Product-Led Growth — retailer self-serves, embeds the widget, consumers use it for free, and the retailer pays as usage scales. The platform serves two distinct user types simultaneously: retailers (B2B tenants who pay) and consumers (B2C end users who do not pay but whose experience drives retailer retention and conversion).

**Key SaaS B2B characteristics:**
- Strict tenant isolation at data and inference layer — one retailer never sees another's data in consumer-facing results
- Each retailer is an independent tenant with their own: catalog index, behavioral data, config rules, RBAC setup, billing state, and compliance jurisdiction
- Consumer-facing widget is retailer-branded and scoped — cross-retailer product leakage architecturally impossible
- Network intelligence layer aggregates anonymized signals *across* tenants but never exposes individual tenant data

---

### Tenant Model

**Tenant hierarchy:**
```
Platform (Karthik)
  └── Retailer Tenant (Sunita's Sarees, LG India, Ahmed's Abayas...)
        ├── Catalog Index (isolated per tenant — Qdrant collection)
        ├── Behavioral Data Store (isolated per tenant)
        ├── Config + Rules (isolated per tenant)
        ├── RBAC (isolated per tenant)
        └── Consumer Widget (scoped strictly to tenant catalog)
```

**Tenant provisioning:**
- Tenant created on Shopify OAuth completion or manual signup
- Qdrant collection namespaced per tenant — zero cross-tenant vector queries architecturally possible
- Redis namespaced per tenant — session and cache isolation
- Tenant deactivation: soft-delete (30-day retention) → data deletion job → confirmation log → hard-delete on request

**Tenant onboarding states:**
```
signup → catalog_sync → widget_embed → first_search → analytics_active → upgrade_eligible
```

**Tenant isolation architecture (phased):**
- MVP (≤100 tenants): Shared Qdrant cluster, collection-per-tenant (logical isolation)
- Scale trigger: Automated zero-downtime migration to dedicated Qdrant instance at Enterprise tier or 50K SKU threshold
- Mandatory cross-tenant isolation integration test in CI/CD — deploy blocked on failure

**Cross-tenant intelligence (anonymized only):**
- Opt-in only, default off — retailer explicitly enables contribution
- Minimum cohort: 50 retailers per vertical before pooling (prevents quasi-identification)
- Differential privacy with calibrated noise injection applied to all aggregated signals
- **Vertical isolation:** Fashion data contributes only to fashion benchmark pool — never cross-pollinated with competitor verticals
- **Competitor exclusion:** Retailers can flag direct competitors for exclusion from mutual data contribution
- **Reciprocity transparency:** Dashboard shows exactly what was contributed vs. received
- **Regional pools:** India signals aggregate in Mumbai only; Gulf signals aggregate in Dubai only — two distinct pools, never merged
- For Enterprise retailers operating across both regions: aggregate-of-aggregates statistical summary available (operates on already-anonymized statistics, not raw behavioral data)

---

### RBAC Matrix

| Role | Dashboard | Analytics | Copilot Config | Team Management | Billing | API Keys | Audit Log |
|---|---|---|---|---|---|---|---|
| **Owner** | ✅ Full | ✅ Full | ✅ Full | ✅ Full | ✅ Full | ✅ Full | ✅ Full |
| **Merchandising Manager** | ✅ Full | ✅ Full | ✅ Full | ❌ | ❌ | ❌ | ✅ Read |
| **Read-Only** | ✅ Read | ✅ Read | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Developer (API)** | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ Scoped | ❌ |
| **Platform Admin (Internal)** | ✅ All tenants | ✅ All tenants | ❌ | ✅ Read | ✅ Read | ✅ Read | ✅ Full |

**RBAC enforcement rules:**
- Enforced at API layer, not just UI — every API call validates role scope
- Role-scoped JWT claims — token encodes tenant ID + role (5-minute TTL)
- Team invitation: opaque invite token (UUID, single-use, 48-hour expiry) — role never in URL, resolved server-side only
- Audit log captures: actor, role, action, timestamp, IP, affected resource, full copilot prompt + generated rule + affected SKU count

---

### Subscription Tiers

| Tier | Price | Search Volume | Key Capabilities | Support |
|---|---|---|---|---|
| **Free** | $0 | ≤5,000 searches/month | Full search quality, basic analytics, copilot (grace period uncapped → 30 interactions/month), weekly email digest, WhatsApp digest | Community + docs |
| **Starter** | $99/month | ≤25,000 searches/month | All Free + faster inference (priority pool), custom branding removal, WhatsApp digest | Email (48h SLA) |
| **Growth** | $299/month | ≤150,000 searches/month | All Starter + WhatsApp interactive copilot, A/B testing, advanced analytics, URL crawl, cross-retailer benchmarks | Email (24h SLA) |
| **Business** | $699/month | ≤500,000 searches/month | All Growth + multi-store, real-time trend alerts, Live Intelligence (stream mode) | Priority email (12h SLA) |
| **Enterprise** | Custom (≥$1,500/month) | Unlimited | All Business + SSO/SAML, dedicated infra, GA4 behavioral import, Salesforce connector, Private Cloud option, SLA, QBRs | Dedicated CSM |

**Free tier promise (precise language):**
- **Search quality** (embedding accuracy, result relevance): identical on free and paid
- **Search latency** (inference speed, queue priority): tiered — free tier shares inference pool; paid tier gets priority queue
- Marketing: *"Same AI quality, faster delivery when you upgrade"*

**Copilot access:**
- Grace period: 30 days OR first attributed sale — whichever comes later (max 60 days) — fully uncapped
- 7-day advance notice before grace period ends
- After grace period: 30 interactions/month on Free; unlimited on Starter+
- 30-day onboarding grace period investment: ~$3–8 LLM cost per new retailer — justified by activation rate improvement

**Upgrade triggers (dual-track):**
- **Success-triggered:** First attributed sale → upgrade value proposition presented at peak emotional high
- **Limit-triggered:** 80% search volume → capability unlock messaging (not limit warning); 90% → one-tap upgrade CTA
- Soft cap + overage billing above 100%: $0.002/additional search — queries never blocked
- After 2 months of ignored overage alerts → throttle (not block) as stronger upgrade signal
- Demo mode: overrides inference pool to priority pool for up to 2 hours regardless of tier — PLG investment

**Seasonal handling:** Overage billing accommodates Diwali/Ramadan/DSF spikes naturally — no hard caps during peak

**Billing mechanics:**
- Monthly subscription via Stripe; annual discount (2 months free)
- Idempotent webhook handler + daily Stripe reconciliation job
- Proactive overage alert at 70% and 90% with estimated overage cost
- First overage invoice email: context-first — *"You had a great month — here's what drove it"*

**Referral reward:** 1 month credit at referrer's current tier (not fixed free tier extension)
**Referral attribution:** Server-side referral code (not cookie) — survives Safari ITP and OAuth redirects

---

### Integration Architecture

**MVP Integrations**

| Integration | Direction | Trigger | Reliability |
|---|---|---|---|
| Shopify OAuth + Webhooks | Inbound | Product create/update/delete, inventory delta | Exponential backoff + auto-retry; bulk polling mode at >500 webhooks/60s; catalog snapshot on every sync |
| CSV Upload | Inbound batch | Manual upload | Async chunked indexing (5,000 SKUs/chunk); progress tracking |
| Sarvam AI (ASR/TTS) | Outbound | Voice query | 800ms timeout → text fallback; dual-path ASR race (Sarvam + Google Cloud); p95 monitoring |
| OpenAI + Anthropic via LiteLLM | Outbound | Chat, recommendations, copilot | Provider-aware prompt variants; cost anomaly alert at 150% rolling average |
| Qdrant (self-hosted per region) | Internal | Every search query | Hot standby; failover ≤10s; graceful cached degradation during failover |
| Redis | Internal | Session + metadata cache | AOF persistence; two-person FLUSHALL authorization; cache warm-up on restart |
| SendGrid / SES | Outbound | Digest + drip | SPF/DKIM/DMARC; IP warm-up plan before launch; churn suppression sync |
| AWS Route 53 | Infrastructure | All requests | `x-region-served` header on all responses; jurisdiction-ambiguous flag for VPN/proxy |
| GA4 Event Export | Outbound | Search events | Token refresh 7 days before expiry; dashboard sync indicator |
| WhatsApp Business API | Outbound (Free+) | Weekly digest | Pull-based only; first-message consent; retry → email fallback after 3 failures |

**Growth Integrations**

| Integration | Purpose | Tier |
|---|---|---|
| URL Crawl Parser | Catalog ingestion without Shopify | Free+ |
| WooCommerce / Magento | Additional ecommerce connectors | Free+ |
| Salesforce Commerce Cloud | Enterprise catalog + order sync | Enterprise |
| GA4 Behavioral Import | Import historical consumer behavior | Enterprise |
| Adobe Analytics / Segment | Enterprise analytics export | Enterprise |
| SSO / SAML 2.0 | Enterprise admin authentication | Enterprise |
| WhatsApp Interactive Copilot | Two-way admin commands via WhatsApp | Growth+ |
| Local LLM (Mistral/Llama) | High-volume simple query cost reduction | Internal |

**Price update fast path:** Price changes = Qdrant metadata-only update (no re-embedding) — sub-second price sync without full re-indexing

---

### Security Architecture

| Vulnerability | Defense |
|---|---|
| Cross-tenant Qdrant query injection | JWT-sourced tenant ID only; mandatory Qdrant tenant filter; automated cross-tenant isolation test in CI/CD (deploy blocked on failure) |
| Consumer session replay across devices | Device fingerprint binding (screen + UA + timezone); session-less mode option for sensitive verticals (explicit trade-off warning required before activation) |
| RBAC invite URL tampering | Opaque invite token — role never in URL; server-side resolution; single-use, 48-hour expiry |
| API key leakage + quota abuse | Search API key ≠ analytics API key (separate scopes); IP allowlisting; anomaly detection at >3x average QPS; auto-suspend option |
| Prompt injection via catalog | Input sanitisation on ingestion; system prompt hardening; output validation — recommendations must reference only retrieved product IDs; external URLs in LLM output stripped and flagged |
| Data residency misrouting | `x-region-served` header; daily automated residency audit; hourly synthetic canary consumers per jurisdiction; jurisdiction-ambiguous flag for VPN/proxy |
| Consent UI suppression | Server-side consent enforcement — search API returns consent-required if no valid consent token; frontend bypass architecturally impossible |

---

### Compliance Architecture (SaaS-Specific)

**Data residency:** Mumbai (DPDP) · Dubai (UAE PDPL) · Riyadh (Saudi PDPA) — raw data never crosses jurisdiction boundary

**Failover rule:** Mumbai DR failover → Mumbai secondary only. No cross-jurisdiction failover ever.

**Analytics federation:** Regional aggregation jobs produce anonymized metric objects (non-personal). Federation service assembles unified retailer dashboard. Minimum aggregation threshold: ≥10 queries per statistic.

**Consent records:** PostgreSQL is source of truth (not Redis). Redis is cache only. Consent records survive Redis flush.

**AI decision audit log:** Available from day 1 on all tiers (not enterprise-only) — links recommendation outputs to active rules, retrieval context, and actor. Retention: 3 years minimum.

**Copilot memory vs. audit log:** Two separate stores, two separate retention policies:
- Copilot memory (PostgreSQL): 90-day active context — functional, not compliance. Structured: tenant preferences + active rules + user-level admin preferences
- Audit log (append-only, separate schema): 3-year retention — compliance artifact, never pruned by memory expiry job

**Compliance documentation as launch gate (required before first retailer goes live):**
- Data flow diagram with annotated data flows
- Data retention policy document
- DSR (Data Subject Request) handling runbook
- DPO (Data Protection Officer) designation
- 90-day consent renewal flow (built, inactive by default, activatable via config)
- India legal monitoring retainer active

**DPDP compliance calendar:** Monthly internal review cadence — treated as a product sprint

---

### SaaS Platform Operations

**Retailer health matrix:**

| Signal | Threshold | Action |
|---|---|---|
| Login gap | >10 days | Automated churn risk flag |
| Zero-result rate | >20% | Automated fix suggestion via digest |
| Search volume trend | Declining 3 weeks | Proactive outreach trigger |
| Upgrade intent | ≥200 searches/week + copilot ≥3x/month | CRM upgrade conversation flag |
| Onboarding stall | No first consumer search after 48h | Activation nudge + placement check |

**PLG funnel instrumentation:**
```
signup → catalog_sync (drop-off 1) → widget_embed (drop-off 2)
→ first_consumer_search (drop-off 3) → first_attributed_sale (activation milestone)
```
Every step tracked; automated nudge at each stall point within 48 hours.

**Anchor retailer strategy:** 3–5 reference retailers onboarded at waived fees for 12 months in exchange for case study rights + referral commitment. These become the primary sales asset for the next 50 retailers.

**Private Cloud deployment option (Enterprise-plus):** Retailer's own VPC, platform-managed service — satisfies enterprise CISO requirements without true on-premise complexity. True air-gapped on-premise is Vision-tier (Year 2, requires local LLM tier).

---

### Critical Architecture Decisions (Irreversible)

| Decision | Rationale | Cannot Change Because |
|---|---|---|
| Qdrant self-hosted in AWS VPC per region | DPDP/PDPL compliance requires data residency | Re-embedding all tenants + compliance re-architecture |
| Regional intelligence pools (not global) | Cross-border raw data movement prohibited | UAE PDPL prohibits India-UAE raw data transfer |
| Soft cap + overage (never hard block) | Consumer experience always protected | Hard block destroys PLG funnel at moment of peak engagement |
| Server-side consent enforcement | DPDP shield — frontend cannot bypass | Legal architecture depends on this being tamper-proof |
| WhatsApp digest on Free tier | India SMB retention anchor | Locking it behind Growth kills activation for core market |

---

### Chaos Hardening Requirements (Pre-Launch)

| Component | Hardening |
|---|---|
| Qdrant | Hot standby (failover ≤10s); graceful cached degradation during failover; mandatory cross-tenant isolation CI/CD test |
| OpenAI/LiteLLM | Provider-aware prompt variants; real-time cost dashboard; cost anomaly alert at 150% rolling average |
| Shopify webhooks | Webhook coalescing (60s deduplication window); bulk polling mode at >500 webhooks/60s; price = metadata-only update |
| Redis | AOF persistence; two-person FLUSHALL; cache warm-up on restart; consent in PostgreSQL (not Redis) |
| Sarvam AI | 800ms timeout → text fallback; dual-path ASR race condition; auto-degraded mode at p95 >500ms |
| Region router | `x-region-served` header; daily residency audit; hourly synthetic canaries; jurisdiction-ambiguous flag |

---

## Project Scoping & Phased Development

### MVP Strategy & Philosophy

**MVP Approach: Experience MVP**

The product lives or dies on two moments of truth:
1. A retailer goes live in ≤10 minutes — independently, no help needed
2. A consumer finds what they're looking for on the first search

**Irreducible MVP — 6 survival requirements (must work before anything else ships):**
1. Retailer uploads catalog (Shopify or CSV) and sees a search result from their own products within 2 minutes
2. Consumer searches in Hindi, Arabic, or English and finds something relevant
3. Retailer sees that search in their analytics dashboard
4. DPDP consent flow works correctly
5. Nothing returns a blank result — closest-match always fires
6. Retailer can make one config change via copilot without developer help

**Preview search moment (new):** Immediately after catalog sync begins (partial sync, not full), show the retailer a live test query against their own products. First result in 2 minutes. Full index in 10. The 2-minute moment is what sells — the 10-minute mark is what satisfies.

**Resource requirements:**
- Backend: 2 engineers (search/AI + platform/infra)
- Frontend: 1 engineer (widget + dashboard)
- AI/ML: 1 engineer (RAG pipeline + embeddings + auto-config)
- Product/design: Karthik (PM) + part-time UX
- Minimum viable team: 3 engineers + Karthik

**Validation gate before Growth features:** Onboarding completion ≥80%, null result rate <8%, ≥15 active retailers, at least 1 attributed sale per active retailer within 30 days.

---

### MVP Feature Set (Phase 1 — India, Mumbai, Months 0–6)

**Core user journeys supported:** J1 (SMB retailer onboarding), J2 (team member RBAC), J3 (Indian consumer voice), J4 (Arabic chat — search engine capability, UAE region deferred), J5 (developer API), J7 (referral PLG loop)

**Must-Have Capabilities:**

| Capability | Justification |
|---|---|
| Shopify OAuth + webhook catalog sync | Primary SMB onboarding channel |
| CSV upload catalog ingestion | Enterprise onboarding path — must be enterprise-quality, not a fallback |
| Preview search (2-minute partial sync result) | The selling moment — retailer sees their search working before full sync |
| Auto-Configuration Engine (baseline) | Makes 10-minute onboarding promise technically possible |
| Semantic search (RAG + Qdrant) | Core product |
| Voice search — Sarvam AI, Hinglish + regional | Primary India market differentiator and moat |
| Chat search — English + Arabic (RTL) | Arabic is a search engine capability, not region-specific |
| Cross-sell / upsell recommendations (catalog-structure-based rules) | Revenue attribution — needed to prove business value; upgrades to behavioral automatically as data accumulates |
| Out-of-catalog closest-match fallback | 100% query response guarantee |
| Retailer dashboard + analytics | Demo-mode analytics on day 1 (promise tool, not report); real analytics within 24h |
| Weekly email digest (task list format) | Every insight has a direct deep link to pre-populated copilot action |
| WhatsApp digest (Free + Starter tier, India) | Retention anchor — 4% vs. 31% churn projection |
| Admin copilot — 10 core intents (English + Arabic) | Add/remove synonym, boost/demote product/category, set cultural mapping, pin product, exclude product, set language preference, set session mode, set digest frequency |
| RBAC — Owner + Read-Only (MVP only) | Multi-user day 1; Merchandising Manager deferred to month 2–3 |
| REST API + JS widget embed | Developer integration path |
| Behavioral event logging (silent, opt-in) | Network intelligence seeding — collection only |
| DPDP compliance — consent, residency, DSR runbook | Legal launch gate |
| Catalog Health Score (threshold-gated) | Day-1 activation accelerator — actionable guidance, not a grade |
| Referral link generation | PLG flywheel — activate post first attributed sale |
| Activation drip (Day 1/3/7) | Without this, 60%+ of free retailers never activate |

---

### Explicitly Out of Scope — MVP

| Deferred Feature | Phase | Rationale |
|---|---|---|
| URL crawl onboarding | Growth (month 3) | Shopify + CSV covers 80% of target market |
| UAE/KSA region deployment | Growth (month 3 / month 6) | Mumbai proves the model first |
| Merchandising Manager RBAC role | Growth (month 2–3) | Owner + Read-Only sufficient for SMB launch |
| Cross-retailer benchmark dashboard | Growth (month 6+) | Requires ≥100 retailers in pool |
| WhatsApp interactive copilot (two-way) | Growth ($299 tier) | Digest (one-way) is the retention anchor |
| Behavioral recommendations | Growth (auto-upgrade after 30 days data) | Cold-start only at launch — rules-based sufficient |
| A/B testing for search ranking | Growth | Not needed until retailers optimise |
| GA4 behavioral import | Enterprise | Complex pipeline — enterprise sales funds build |
| SSO / SAML | Enterprise | No MVP retailer needs this |
| Voice search — Arabic | Vision | Separate ASR solution required |
| Consumer discovery copilot (UI) | Vision | Silent demand capture built; UI deferred |
| Predictive demand intelligence | Vision | Requires 12+ months network data |
| Live Intelligence (real-time stream) | Business tier | Batch analytics sufficient at MVP scale |
| Auto-synonyms from cross-retailer network | Growth (month 6+) | Needs ≥50 retailers in vertical pool |
| Order lifecycle intelligence | Vision | Separate product — not a search feature |
| White-label enterprise platform | Vision | Requires dedicated enterprise team |
| True on-premise deployment | Vision (Year 2) | Local LLM tier needed first |
| B2B wholesale module | Vision | Separate product surface |

---

### Phase 2: Growth (Months 3–12)

| Feature | Target Month | Unlock Condition |
|---|---|---|
| URL crawl onboarding | 3 | MVP stable |
| Dubai (UAE) region deployment | 3 | Mumbai proven; UAE compliance ready |
| Merchandising Manager RBAC role | 3 | Before first enterprise onboarding |
| GA4 event export | 3 | Enterprise pilots requesting |
| WooCommerce / Magento connectors | 4 | Retailer demand confirmed |
| WhatsApp interactive copilot | 5 | Growth tier ($299) adoption |
| Cross-retailer benchmark dashboard | 6 | ≥100 active retailers (India pool) |
| Riyadh (KSA) region deployment | 6 | Dubai proven; KSA compliance ready |
| Auto-synonyms from network | 6 | ≥50 fashion retailers in pool |
| Advanced analytics (revenue gap, demand) | 6 | Paying retailers requesting |
| A/B testing for search ranking | 8 | Mid-market retailers optimising |
| Real-time trend alerts (Live Intelligence) | 9 | Business tier ($699) adoption |
| Salesforce Commerce Cloud connector | 10 | Enterprise pipeline active |
| GA4 behavioral import | 10 | Enterprise pilots signed |
| SSO / SAML 2.0 | 10 | Enterprise security requirement |
| Multi-language expansion (Farsi, Turkish) | 12 | Gulf market traction data |

### Phase 3: Vision (Year 2+)

| Feature | Prerequisite |
|---|---|
| Arabic voice search | Suitable Arabic ASR partner identified |
| Consumer discovery copilot (UI) | 12+ months silent demand capture data |
| Predictive demand intelligence | 18+ months network behavioral data |
| Brand/manufacturer intelligence reports | India pool ≥500 retailers |
| White-label enterprise platform | Dedicated enterprise product team |
| True on-premise deployment | Local LLM tier proven + ops model defined |
| B2B retailer/wholesale module | Separate product surface decision |
| Cross-retailer consumer shopping assistant | Series A board-level strategy decision |

---

### Risk Mitigation Strategy

**Technical Risks:**

| Risk | Probability | Mitigation |
|---|---|---|
| Sarvam AI voice accuracy insufficient for Tier 2 India | Medium | Define minimum WER threshold before voice launch; text fallback always available; 50 real voice queries tested before launch |
| RAG latency exceeds 300ms warm target at launch | Medium | Pre-warmed GPU pool (2 instances); semantic cache 30-40% hit target; 800ms acceptable month 1; 300ms by month 6 |
| Auto-config misconfigures small catalogs (<200 SKUs) | High | Network priors + 3 targeted setup questions; no ML auto-config below 200 SKUs threshold |
| Shopify access restriction | Low | Catalog snapshot on every sync; Shopify-agnostic onboarding by month 6 |

**Market Risks:**

| Risk | Probability | Mitigation |
|---|---|---|
| SMB retailers install but never drive consumer traffic | High | Activation drip + WhatsApp digest + social media kit; retailer playbook with ready-to-post templates |
| Free tier never converts to paid | Medium | Upgrade CTA tied to success moments (first attributed sale), not just limits; 3 anchor retailers confirm willingness to pay before launch |
| Voice adoption lower than expected | Medium | Voice is one channel — chat always available. Voice failure doesn't break the product. |
| Middle East onboarding friction | Medium | Arabic copilot + RTL from day 1; UAE pilot in sandbox before regional go-live |

**Resource Risks:**

| Risk | Mitigation |
|---|---|
| 3-engineer team too small | Ruthless scope: Shopify + CSV + search + analytics + copilot (10 intents) + RBAC (2 roles). Nothing else. |
| RAG pipeline takes 3x longer | Use LlamaIndex or LangChain scaffolding — saves 4–6 weeks vs. building from scratch |
| Compliance documentation delayed | 1 engineer-week compliance documentation sprint as a launch gate |
| Mumbai outage during launch | Mumbai DR (second AZ in same region) from day 1 |

---

## Functional Requirements

> **Capability Contract:** This FR list is binding. Any feature not listed here will not exist in the final product. UX designers design what's listed here. Architects support what's listed here. Epics implement what's listed here.

### 1. Retailer Onboarding & Catalog Management

- **FR1:** A retailer can connect their Shopify store to the platform via OAuth and have their catalog automatically synced without manual configuration
- **FR2:** A retailer can upload a CSV file to ingest their product catalog without requiring Shopify or developer access
- **FR3:** A retailer can see a live search result from their own products within 2 minutes of beginning catalog ingestion, before full sync completes
- **FR4:** A retailer can view the status and progress of their catalog sync in real time
- **FR5:** A retailer can view a Catalog Health Score reflecting product completeness, description quality, image presence, and synonym coverage immediately after onboarding
- **FR6:** A retailer can map their custom product fields to the platform's schema without developer help
- **FR7:** The platform automatically re-syncs the catalog when products are created, updated, or deleted in the connected storefront
- **FR8:** A retailer can trigger a manual full catalog re-sync from the dashboard
- **FR9:** A retailer is notified when catalog sync fails or falls behind a defined lag threshold
- **FR10:** The platform validates uploaded catalog data for quality issues and presents a prioritised fix list to the retailer

### 2. Search Engine Capabilities

- **FR11:** A consumer can search a retailer's product catalog using natural language in English, Hindi (Hinglish), Indian regional languages, and Arabic
- **FR12:** A consumer can search by voice on supported storefronts
- **FR13:** A consumer can search by text chat with appropriate script rendering and layout direction per language
- **FR14:** The platform returns semantically matched results for natural language queries, resolving colloquial expressions, cultural references, and price/attribute intent without requiring exact keyword matches
- **FR15:** For any retailer with indexed products, the platform returns a result for every consumer query — returning closest-matching products with a transparent label when no exact catalog match exists
- **FR16:** A consumer can refine search results using filters based on product attributes available in the retailer's catalog
- **FR17:** The platform resolves follow-up queries using context from the consumer's current browsing session
- **FR18:** A consumer's search session maintains context across interactions within a single browsing visit
- **FR19:** A retailer can enable session-less mode for privacy-sensitive verticals, with an explicit trade-off disclosure presented before activation confirming which capabilities are affected
- **FR20:** The platform logs every zero-result query and makes it available in the retailer's analytics
- **FR21:** Search results respect retailer-configured boost rules, product pins, and exclusion rules
- **FR21a:** A consumer can see query suggestions as they type in the search interface
- **FR21b:** A consumer can navigate beyond the first page of search results
- **FR21c:** The platform recognises queries outside its product search scope and responds with a graceful non-product response rather than returning irrelevant product results

### 3. Recommendations & Personalization

- **FR22:** The platform surfaces cross-sell recommendations (complementary products) contextually during a consumer's search session
- **FR23:** The platform surfaces upsell recommendations (higher-value alternatives) contextually based on query intent
- **FR24:** Recommendations are strictly scoped to the retailer's own catalog — cross-retailer product suggestions are architecturally prevented in consumer-facing results
- **FR25:** A retailer can configure product relationship rules via the admin copilot to govern how recommendations are generated
- **FR26:** The platform upgrades recommendation quality automatically from catalog-structure-based rules to behavioral signals as consumer interaction data accumulates, without requiring retailer action
- **FR27:** A retailer can view which cross-sell and upsell recommendations led to consumer purchases attributed to the platform

### 5. Admin Copilot & Configuration

- **FR28:** A retailer admin can modify search configuration using plain English or Arabic natural language commands without developer assistance
- **FR29:** The admin copilot enables retailers to manage search configuration through natural language, covering synonym management, result ranking controls, cultural context settings, product visibility rules, and preference configuration — without requiring developer assistance
- **FR30:** The admin copilot explains every auto-configuration decision in plain retail-domain language
- **FR31:** A retailer admin can override any auto-configured parameter via the copilot, with the copilot presenting the trade-off before executing the change
- **FR32:** A retailer admin can configure cultural context mappings that define how culturally-specific terms are interpreted for their customer base
- **FR33:** A retailer admin can activate Config Freeze mode to prevent auto-configuration changes during defined business-critical periods
- **FR34:** The platform retains copilot context across sessions, remembering store-level preferences, active configuration rules, and individual admin preferences
- **FR35:** A retailer admin can review a plain-language summary of all active configuration rules at any time

### 6. Retailer Analytics & Insights

- **FR36:** A retailer can view a demo-mode analytics dashboard with representative sample data immediately on day 1 before any real consumer searches occur
- **FR37:** A retailer can view real-time consumer search analytics including search trends, failed queries, conversion signals, cross-sell performance, and revenue attribution
- **FR38:** A retailer receives a weekly digest containing search insights and actionable recommendations, each with a direct one-tap link to the pre-populated copilot action needed to resolve it
- **FR39:** A retailer can receive their weekly digest via WhatsApp on Free and Starter tiers
- **FR40:** A retailer can configure custom KPI alert thresholds and receive notifications when those thresholds are crossed
- **FR41:** A retailer can export their search analytics data
- **FR42:** An enterprise retailer can push search events to their existing analytics property in near real-time
- **FR43:** The platform displays a jurisdiction-breakdown in the analytics dashboard for retailers with consumers across multiple regions

### 7. Consumer Privacy & Data Rights

- **FR44:** A consumer is presented with a consent request before any search data is processed — consent is enforced server-side and cannot be bypassed by retailer frontend modification
- **FR45:** A consumer can request deletion of their search history, honoured within the regulatory mandated timeframe
- **FR46:** A retailer can export consent records for their consumers on demand for regulatory audit purposes
- **FR47:** The platform maintains an AI decision audit log linking every recommendation output to its retrieval context and active configuration rules, queryable on all tiers

### 8. Access Control & Team Management

- **FR48:** A retailer owner can invite team members and assign them roles with precisely scoped capabilities
- **FR49:** Role boundaries are enforced at the API layer — they cannot be bypassed via URL manipulation or direct API calls
- **FR50:** A retailer owner can revoke a team member's access at any time with immediate effect
- **FR51:** All admin actions are recorded in an immutable audit log with actor, timestamp, full action detail, and for copilot actions, the natural language prompt and generated rule
- **FR52:** A developer can generate retailer-scoped API keys with separate permission scopes for search and analytics
- **FR53:** A retailer owner can set access restrictions on their API keys

### 9. Platform Growth & Monetisation

- **FR54:** A retailer can view their current usage against their tier limits and receive proactive alerts as usage approaches the limit
- **FR55:** The platform continues serving search queries beyond the tier limit with overage billing — queries are never hard-blocked
- **FR56:** A retailer receives an upgrade prompt tied to specific capability unlocks, not just usage limit warnings
- **FR57:** A retailer can generate a referral link and earn tier credit per successful retailer referral
- **FR58:** Referral attribution is tracked server-side and survives browser redirects and OAuth flows
- **FR59:** A retailer can activate demo mode to present the platform to prospects with elevated performance regardless of their current tier

### 10. Platform Operations *(Internal)*

- **FR60:** *(Internal)* The operations team can view a retailer health matrix showing engagement, search quality, churn risk, and upgrade intent signals for all active tenants
- **FR61:** *(Internal)* The platform automatically triggers retailer activation nudges when a retailer stalls at any onboarding funnel step
- **FR62:** *(Internal)* The operations team can initiate outreach workflows for at-risk retailers from the ops dashboard
- **FR63:** *(Internal)* The platform communicates the data-serving jurisdiction on every API response to support compliance auditing
- **FR64:** *(Internal)* The platform continuously verifies correct data residency routing per jurisdiction through automated validation
- **FR65:** *(Internal)* The platform generates automated compliance reports identifying data residency routing anomalies per retailer

### 11. Supplemental Functional Requirements (Elicitation-Derived)

- **FR69:** A retailer can configure Arabic-specific stop words and stemming rules that override platform defaults, with results previewed in the copilot before activation
- **FR70:** A retailer can define branded Arabic product taxonomy terms and link them to platform canonical category identifiers, enabling RTL search and discovery to reflect local brand language
- **FR71:** A retailer can designate one or more products as "competitor displacement" targets, instructing the platform to surface those products prominently when consumers query competitor brand names

---

## Non-Functional Requirements

### NFR-P: Performance

- **NFR-P1:** Search API cold start (from zero active connections) must complete within 800ms. Warm path must remain ≤200ms.
- **NFR-P2:** Search response latency: p95 ≤500ms for Starter and Growth tiers; p99 ≤1,500ms for Business and Enterprise tiers. Voice search end-to-end latency: ≤1,500ms on 3G, ≤800ms on 4G/WiFi.
- **NFR-P3:** Chat streaming: first token must reach the browser within ≤300ms via SSE. Full response completion within ≤2,000ms for 95% of queries.
- **NFR-P4:** Widget JavaScript bundle: ≤50KB gzipped, async-loaded, must not block host page render. Cumulative Layout Shift (CLS) ≤0.1.
- **NFR-P5:** Onboarding pipeline: 10,000 SKU catalog ingested, indexed, and search-ready within ≤10 minutes of submission.
- **NFR-P6:** Semantic query cache hit rate: ≥30% floor (operational minimum), ≥40% optimisation target. Cache serves dual purpose — latency reduction and cost survivability during traffic spikes. Cache TTL: 15 minutes. Cache invalidated immediately on catalog update.
- **NFR-P7:** LLM inference: minimum 2 GPU instances pre-warmed per region at all times. Auto-scale triggered at 60% utilisation during standard periods; pre-warm begins 2 hours before scheduled peak events.
- **NFR-P8:** Sarvam AI voice pipeline: ASR timeout ≤800ms. Dual-path ASR race with Google Cloud Speech fallback activates if Sarvam AI does not return within 800ms. Fallback must be transparent to the end consumer.

### NFR-S: Scalability

- **NFR-S1:** Platform must sustain 10,000 concurrent search sessions per region without degradation beyond defined p95/p99 latency thresholds.
- **NFR-S2:** Catalog ingestion pipeline must support up to 5 million SKUs per retailer without architectural change. Beyond 5M SKUs, Enterprise-tier infrastructure provisioning is required.
- **NFR-S3:** Vector database: shared Qdrant cluster (AWS VPC per region) for Free through Business tiers. Automated migration to dedicated Qdrant cluster triggered when a single tenant reaches 50,000 SKUs or Enterprise tier is activated. Migration must be zero-downtime.
- **NFR-S4:** Cross-retailer anonymized behavioral intelligence pool is partitioned by region — India/Mumbai pool is completely separate from Gulf/Dubai pool. No cross-region intelligence sharing occurs.
- **NFR-S5:** Analytics federation layer: aggregated statistics may cross regions for product benchmarking; raw behavioral data never crosses jurisdiction boundaries under any circumstance.

### NFR-HA: High Availability & Reliability

- **NFR-HA1:** Uptime SLA: 99.95% for Starter, Growth, and Business tiers. 99.99% for Enterprise tier (dedicated infrastructure, independent of shared cluster health).
- **NFR-HA2:** RTO (Recovery Time Objective): ≤4 hours for full write recovery after total regional failure. RPO (Recovery Point Objective): ≤15 minutes data loss.
- **NFR-HA3:** Catalog change events: Shopify webhooks and API-polled updates must reflect in search results within ≤5 minutes of the upstream change. Price and stock status changes: ≤2 minutes.
- **NFR-HA4 (Contingency):** In the event of total regional Qdrant cluster failure, a catalog snapshot (S3-backed, updated every 15 minutes) must enable read-only fallback search within 10 minutes of failure detection. Full write recovery RTO: ≤4 hours.
- **NFR-HA5:** Canary deployment gates: any deployment causing p95 latency regression >15% or error rate >0.5% in canary cohort triggers automatic rollback within ≤1 hour of detection. Daily automated audit confirms correct data residency routing and surfaces anomalies in a compliance report.

### NFR-SEC: Security

- **NFR-SEC1:** All data in transit encrypted via TLS 1.3 minimum. All data at rest encrypted via AES-256. Encryption keys managed per-region; cross-region key sharing is prohibited.
- **NFR-SEC2:** API authentication via retailer-scoped API keys with separate permission scopes for search and analytics. Keys can be rotated without downtime. All key operations recorded in immutable audit log.
- **NFR-SEC3:** RBAC MVP: Owner and Read-Only roles enforced at the API layer. Role boundaries cannot be bypassed via URL manipulation or direct API calls. Merchandising Manager role deferred to months 2–3.
- **NFR-SEC4:** Consumer session architecture: anonymous 30-minute sessions with device fingerprint binding via browser localStorage. No PII stored in sessions. Session data never leaves the jurisdiction of origin.
- **NFR-SEC5:** Consumer consent is enforced server-side. Consent bypass via retailer frontend modification is architecturally impossible — the platform validates consent state on every search API call before processing.
- **NFR-SEC6:** Penetration testing conducted quarterly. Critical/High findings resolved within 30 days. Medium findings within 90 days. Results provided to Enterprise customers on request.

### NFR-C: Compliance & Data Governance

- **NFR-C1:** India region: compliant with India's Digital Personal Data Protection (DPDP) Act. Consumer data processed and stored exclusively within the Mumbai AWS region.
- **NFR-C2:** UAE region: compliant with UAE Personal Data Protection Law (PDPL). Consumer data processed and stored exclusively within the Dubai AWS region.
- **NFR-C3:** Saudi Arabia region: compliant with Saudi Personal Data Protection Act (PDPA). Consumer data processed and stored exclusively within the Riyadh AWS region.
- **NFR-C4:** Every API response includes a jurisdiction header identifying the data-serving region. Automated canary validation detects data residency routing violations within ≤1 hour. Daily compliance report summarises routing health per retailer per jurisdiction.
- **NFR-C5:** Consumer data deletion requests honoured within the timeframe mandated by the applicable jurisdiction's regulation (DPDP/UAE PDPL/Saudi PDPA). Deletion confirmation provided to the requesting consumer.
- **NFR-C6:** AI decision audit log maintained: every recommendation output linked to its retrieval context and active configuration rules. Audit log queryable by retailer on all tiers. Log retained for the regulatory minimum period per jurisdiction.

### NFR-I: Integration & Interoperability

- **NFR-I1:** Shopify integration via native webhook subscription. Catalog sync, inventory updates, and order signals consumed in real time. OAuth-based installation — zero manual API key handling required from retailer.
- **NFR-I2:** CSV ingestion: field auto-mapping via LLM field detection supporting common retail column naming conventions. Supports UTF-8 and UTF-16 encodings for Arabic and regional language content.
- **NFR-I3:** URL crawl ingestion: structured product data extraction from standard e-commerce HTML patterns (schema.org/Product). Crawl respects robots.txt and retailer-defined rate limits.
- **NFR-I4:** WhatsApp Business API: weekly analytics digest delivered on Free and Starter tiers (pull-based, read-only summary). Interactive WhatsApp copilot (Growth and above) supports two-way configuration commands.
- **NFR-I5:** LiteLLM abstraction layer: OpenAI and Anthropic as primary providers. Provider-aware prompt variant selection managed by LiteLLM. Fallback routing activates automatically on provider degradation within ≤30 seconds of detection.
- **NFR-I6:** Analytics export: structured JSON/CSV export for all tiers. Enterprise retailers: real-time event push to their analytics property (GA4, Segment, or webhook endpoint) within ≤60 seconds of event occurrence.
- **NFR-I7:** Sandbox environment for retailer integration testing. Sandbox must contain zero real consumer behavioral data. Catalog data in sandbox is at the retailer's discretion — retailer may use their own catalog data or synthetic data. Sandbox is fully isolated from production data and intelligence pools.

### NFR-OB: Observability & Operability

- **NFR-OB1:** All search requests, cache outcomes, LLM calls, ASR events, and data residency routing decisions are logged with structured metadata. Logs retained per-region per regulatory minimum.
- **NFR-OB2:** Platform-wide alerting: error rate >1%, p95 latency breach, cache hit rate drop >10%, or data residency routing violation each triggers PagerDuty escalation within ≤2 minutes.
- **NFR-OB3:** Internal ops dashboard: retailer health matrix displaying engagement score, search quality index, churn risk signal, and upgrade intent indicator for all active tenants. Refreshed every 15 minutes.
- **NFR-OB4:** Distributed tracing spans full request path from widget → API → RAG pipeline → LLM → response. Trace IDs surfaced in API responses for Enterprise debugging.
- **NFR-OB5:** RAG pipeline observability: retrieval quality score, retrieval latency, and end-to-end answer confidence tracked per query. Degradation detected and alerted within ≤5 minutes.

### NFR-DX: Developer & Retailer Experience

- **NFR-DX1:** Widget integration: one `<script>` tag or Shopify app install. No build step, no framework dependency. Works alongside React, Vue, or vanilla JS host pages without conflict.
- **NFR-DX2:** API documentation: interactive docs with working examples for every endpoint. Changelog maintained with backwards-compatibility guarantees. Breaking changes communicated with ≥30-day advance notice.
- **NFR-DX3:** Copilot configuration: all configuration changes previewed in plain English before execution. Retailer can accept, reject, or modify the proposed change before it takes effect.
- **NFR-DX4:** Onboarding flow completion measurable end-to-end: platform records funnel step completion times and stall points. Onboarding target: retailer live with first search result within 10 minutes of signup.

