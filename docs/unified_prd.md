# Unified Product Requirements Document
## Karthik-Project — Retail AI Search, Discovery & Intelligence Platform

**Author:** karthik
**Date:** 2026-04-01
**Last updated:** 2026-04-05 — added Impact View, Debug & Trace, full dashboard prototype screens, onboarding wizard, LLM token usage analytics, Features management, API & Embed, Team & Roles, Settings + Changelog (from prototype session)
**Status:** Unified — integrates PRD, Architecture, UX Specification, Search Engine Deep Design, and UI Prototype
**Classification:** SaaS Embedded Platform (PLG, retailer-pays) · Retail / E-Commerce AI · India + Middle East

---

## Table of Contents

1. Executive Summary
2. Project Classification
3. Success Criteria
4. Product Scope
5. User Journeys
6. Domain-Specific Requirements
7. Innovation & Novel Patterns
8. SaaS B2B Platform Requirements
9. **Search & Discovery Architecture** ← Deep technical design (new)
   - 9.1 Catalog Intelligence Layer (World 1 — Ingest)
   - 9.2 Query Understanding Pipeline (World 2 — Query)
   - 9.3 Hybrid Retrieval Engine
   - 9.4 Ranking & Reranking Layer
   - 9.5 Multimodal Layer
   - 9.6 Zero-Result Handling & Constraint Relaxation
   - 9.7 Feedback Loop & Continuous Improvement
10. Functional Requirements
11. Non-Functional Requirements
12. Technical Architecture
13. UX Design Specification
14. **Dashboard UI Screens & Prototype** ← Added 2026-04-05 from prototype session
   - 14.1 Onboarding Wizard (4-step flow)
   - 14.2 Dashboard
   - 14.3 Search & Discovery
   - 14.4 Analytics (enhanced)
   - 14.5 AI Copilot
   - 14.6 Data Sources
   - 14.7 Features Management
   - 14.8 Impact View ← new value-demonstration screen
   - 14.9 Debug & Trace
   - 14.10 API & Embed
   - 14.11 Team & Roles
   - 14.12 Settings + Changelog

---

## 1. Executive Summary

Mid-market retailers in India and the Middle East compete against Amazon and global marketplaces without Amazon's intelligence layer. Their search is keyword-matching, their discovery is static, their analytics are lagging — and every lost search query is a revenue leak they cannot see. The result: retailers lose sales they don't know they're losing, miss upsell moments they can't identify, and make merchandising decisions without understanding what their own customers want.

**[Product Name]** is a retailer-embedded AI search, discovery, and recommendations platform that gives any retailer — from a Shopify store to a multi-brand mid-market chain — the same search intelligence that enterprise retailers pay millions to build. Retailers onboard in minutes via Shopify integration, CSV upload, or website URL crawl. Consumers get a voice-native (India) and chat-native (India + Middle East, English + Arabic) search experience that understands natural language, surfaces relevant products, and recommends cross-sell and upsell opportunities contextually. A built-in copilot lets non-technical retail admins configure, tune, and optimize search behavior in plain English — no developer, no agency, no wait.

The platform is free to start. Retailers embed it, consumers use it, and the platform begins accumulating real-time intelligence: trending searches, intent gaps, conversion signals, and cross-sell patterns. As usage scales, retailers pay for full performance, advanced analytics, and enterprise controls. Cross-retailer anonymized behavioral data — aggregated across all onboarded retailers — feeds a shared intelligence layer that continuously improves recommendation quality for everyone, creating a network effect moat that strengthens with every new retailer.

**Search is the sensor. Analytics is the value.**

### What Makes This Special

Three capabilities work together in a way no existing platform delivers:

1. **Zero-effort onboarding** — Retailers go live in under 10 minutes via Shopify webhook, URL crawl, or CSV. No implementation team, no agency, no professional services. Architecture constraint, not a feature.

2. **Catalog Brain — automated intelligence from day one** — A fully automated catalog intelligence layer reads any product catalog, discovers attributes, normalises values, generates semantic clusters, and builds constraint classification — all without human configuration. "Beach dress", "commute headphones", "energy-efficient washing machine" work as search intents from day one, regardless of how suppliers described the products.

3. **Real-time retail intelligence** — Every search query, every click, every missed result is a data signal. Trending searches, unmet demand, cross-sell patterns, revenue gap analysis — giving retailers visibility into customer intent they have never had before.

**Differentiating insight:** Incumbents (Algolia, Coveo, Bloomreach, Constructor) are search-first platforms built for English-speaking, developer-configured, enterprise markets. None offer: (a) automated catalog intelligence that works without human schema definition, (b) voice-native Indian language search, (c) a zero-effort free tier designed for mid-market adoption at scale. The window is open because AI tooling (LLMs, Sarvam AI, RAG architecture, ACORN filtered vector search) is now mature enough to deliver this at viable cost.

---

## 2. Project Classification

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
| **Long-term Moat** | Cross-retailer anonymized behavioral intelligence network + Catalog Brain automation |

---

## 3. Success Criteria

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

**Paid conversion trigger:** Retailer hits ≥200 consumer searches/week → paid upgrade conversation initiated

**Paid tier pricing:** $99 (Starter) / $299 (Growth) / $699 (Business) / Enterprise (custom) per month

### Technical Success

| Metric | Target |
|---|---|
| **Search latency — warm/cached** | ≤200ms P95 |
| **Search latency — cold** | ≤800ms launch → ≤300ms month 6 |
| **Onboarding time** | ≤10 minutes (validated by QA test across 3 real retailers) |
| **Out-of-catalog handling** | 100% of queries return a result — closest match if exact unavailable |
| **Zero-result rate** | <8% (baseline quality gate before any innovation layer activates) |
| **Uptime** | 99.9% (Mumbai at launch; Dubai month 3; Riyadh month 6) |
| **Free tier infra cost** | ≤$20/retailer/month |
| **Catalog brain onboarding** | Any catalog, any domain — live search in ≤10 minutes, zero human schema definition |

### Measurable Outcomes

- **Retailer activation rate:** ≥50% of onboarded retailers hit ≥50 consumer searches/week within 30 days
- **Retailer retention:** ≥80% still active at 90 days
- **Consumer return rate:** ≥30% of consumers who search once return within 30 days
- **Search session depth:** avg ≥2 queries per consumer session
- **Search conversion lift:** ≥15% improvement in search-to-purchase rate within 60 days
- **Copilot adoption:** ≥60% of retailers use copilot for ≥1 config change in first 30 days
- **Weekly digest open rate:** ≥40%
- **Cross-sell impact:** ≥10% of assisted conversions involve a cross-sell/upsell suggestion

---

## 4. Product Scope

### MVP — Minimum Viable Product
*(India launch only — Mumbai region)*

- **Onboarding:** Shopify webhook + CSV upload → auto-embed → auto-index
- **Catalog Brain:** Automated attribute discovery, normalisation, semantic clustering, constraint classification — zero human configuration required
- **Search & Discovery:** Natural language semantic search, faceted filtering, channel-agnostic, hybrid BM25 + dense vector retrieval with ACORN filtered HNSW
- **Voice (India):** Sarvam AI — Hinglish + major Indian regional languages
- **Chat (India + Middle East):** English + Arabic, RTL rendering, LLM-native
- **Recommendations:** In-session cross-sell + upsell based on query context and semantic similarity
- **Out-of-catalog handling:** Constraint relaxation via price histograms + closest-match fallback — no blank results
- **Copilot Config:** Plain-English + Arabic admin interface for search tuning
- **Analytics Dashboard:** Trending searches, zero-result queries, top-converting products, upsell signals, attributed purchases, traffic by source (widget/API/direct), LLM token usage breakdown, copilot change-impact table
- **Demo-mode analytics:** Pre-populated sample data shown on day 1 before real signals accumulate
- **Weekly email digest:** Scheduled summary — top searches, gaps, 3 actionable recommendations
- **Behavioral event logging:** Simple cross-retailer anonymized event store — collection only
- **Compliance:** DPDP Act (India); architecture ready for UAE PDPL + Saudi PDPA at region expansion
- **Infrastructure:** Mumbai at launch; Dubai month 3; Riyadh month 6
- **Guided onboarding wizard:** 4-step flow (workspace → connect data → enable features → 2-minute ceremony) — no developer required
- **Features management screen:** Toggle and configure individual search features (typeahead, facets, voice, recommendations, synonyms, fallback, personalization) with inline config and Copilot tuning
- **Impact view:** Dedicated value-demonstration screen showing revenue recovery, Before vs After search comparison, Nexora vs keyword search benchmarks, intelligence unlocked (synonyms auto-detected, demand gaps, cross-sell patterns), demand signals the retailer would have missed, ROI projection
- **Debug & Trace:** Design-time query pipeline inspector (7 stages: tokenization → intent classification → embedding → hybrid retrieval → constraint filter → reranking → result assembly, each with latency and I/O) + runtime live query log with per-query trace expansion
- **API & Embed screen:** API key management (create/revoke/reveal), JS widget / React / REST embed code with copy button, API usage stats
- **Team & Roles screen:** Invite members, RBAC role assignment (Owner / Manager / Analyst / Developer), pending invites, role permission descriptions
- **Settings + Changelog screen:** Workspace settings, copilot action log with Undo, notification preferences (digest, WhatsApp, zero-result alerts)

### Growth Features (Post-MVP)

- URL crawl onboarding (month 3)
- UAE + KSA region deployment (months 3–6)
- Cross-retailer behavioral intelligence surfaced to retailers
- Advanced analytics: revenue gap analysis, demand forecasting, cohort intent patterns
- Multimodal visual search — image-as-query (fashion, jewelry, cosmetics)
- Real-time proactive nudge engine (replaces weekly digest)
- Additional connectors: WooCommerce, Magento, custom REST API
- A/B testing for search ranking and recommendations
- Multi-language expansion (Farsi, Turkish)
- Fine-tuned embedding model on retailer-specific query + click data
- Learning-to-rank model trained on behavioral signals

### Vision (Future)

- Arabic voice search (Middle East)
- Order lifecycle intelligence layer
- Cross-retailer consumer identity graph (privacy-preserving)
- Social/review intelligence engine
- Predictive demand intelligence
- White-label enterprise platform

---

## 5. User Journeys

### Journey 0: The Unaware Retailer — Problem Awareness

**Persona:** Any mid-market retailer in India or Middle East — currently using Shopify's built-in search, doing nothing wrong, losing sales they don't know about.

**Trigger:** A social media post: *"You lost 34 sales yesterday. You just don't know which ones."* — lands on problem-awareness page with ROI calculator. The problem becomes real before the product is introduced.

**Requirements revealed:** Problem-awareness landing page, ROI calculator (searches × abandonment rate × average order value = weekly revenue leak), social media content strategy leading with problem not product.

---

### Journey 1: Sunita — Retailer Owner, SMB Happy Path

**Persona:** Sunita, 38, saree and ethnic wear retailer, Surat. 4,200 SKUs on Shopify. Manages everything herself.

**Flow:** Connects Shopify → catalog syncs in minutes → embeds widget → demo analytics appear → Day 3 activation nudge fires → Week 1 digest reveals: *"23 customers searched 'banarasi silk for Diwali' — 0 results. You have 12 Banarasi Weave sarees."* → copilot adds synonym in 40 seconds → 3 purchases → ₹14,400 attributed revenue → shares referral link.

**Requirements revealed:** Shopify onboarding, product sync, widget embed, demo-mode analytics, Day 1/3/7 activation drip, weekly digest, copilot synonym management, attribution tracking, referral link generation.

---

### Journey 2: Ravi — Retailer Team Member (RBAC)

**Persona:** Ravi, 24, Sunita's nephew. Manages website and catalog. Trusted with operations, not billing.

**Flow:** Invited via dashboard with Merchandising Manager role → analytics and copilot visible, billing absent → spots *"affordable cotton kurti"* — 60 searches/week, 0% conversion → copilot pins matching products → finds 15 products with missing descriptions → exports list, fixes in Shopify, platform auto-resyncs within an hour.

**Requirements revealed:** RBAC (Owner / Merchandising Manager / Read-Only), team invitation flow, role-scoped dashboard, catalog auto-resync on Shopify update, permission-gated settings, audit log.

---

### Journey 3: Priya — Consumer, India (Voice Search)

**Persona:** Priya, 26, Mumbai. Shops at 10:30pm. Thinks in Hinglish. Hates scrolling.

**Flow:** Taps mic → speaks *"Yaar kuch dikhao na beach wedding ke liye, casual wala, 2500 se kam"* → platform interprets: beach_wedding_cluster + casual + ≤₹2,500 → 8 results appear → follow-up *"Yeh blue mein hai kya?"* → variant check via session context → adds to cart + cross-sell earrings → **out-of-catalog moment:** *"Kanjeevaram in emerald green under 3000"* → platform responds with transparent closest-match.

**Requirements revealed:** Voice search (Sarvam AI, Hinglish + regional), anonymous 30-min sessions, colour/variant follow-up queries, cross-sell in-results, transparent closest-match fallback, zero-result auto-logged to analytics.

---

### Journey 4: Fatima — Consumer, Middle East (Arabic Chat)

**Persona:** Fatima, 31, Dubai. Shops for modest fashion. Prefers Arabic. High standards — wrong first result means she leaves.

**Flow:** Types Arabic: *"عباية أنيقة للعيد بألوان هادئة مع تطريز"* → platform parses Arabic natively → retailer's cultural mappings: هادئة = ivory, taupe, dusty rose, champagne → 6 abayas in those tones → RTL layout → cross-sell: *"يرتديها معاً"* matching hijab → inventory-aware response → adds both to cart.

**Requirements revealed:** Arabic NLP, RTL layout, cultural context configuration, inventory-aware responses, AED currency, cross-sell in Arabic, product relationship rules.

---

### Journey 5: Arjun — Developer / API Integration

**Persona:** Arjun, 29, freelance developer. Client: mid-size Chennai fashion retailer with custom React storefront.

**Flow:** Generates retailer-scoped API key → integrates `POST /v1/search` → custom field mapping for client schema → 50 test queries, all return relevant results → latency 280ms warm, 710ms cold → live in 4 days.

**Requirements revealed:** REST API with retailer-scoped auth, API key management, OpenAPI spec, custom field mapping, JS widget embed alternative, session token, developer sandbox.

---

### Journey 6: Platform Admin — Internal Operations

**Persona:** Internal ops team. Views retailer health matrix: search volume trends, login gaps, zero-result rates, churn risk, upgrade intent. Acts on red rows. Investigates sync failures. Flags upgrade-intent retailers for commercial conversation.

**Requirements revealed:** Retailer health matrix, threshold-based alerts, auto-retry sync with notification, CSV quality validation, CRM upgrade-intent flagging, admin outreach tools.

---

### Journey 7: Sunita — Referral (PLG Growth Loop)

**Flow:** After first attributed sale → generates referral link → shares ₹14,400 screenshot + link in WhatsApp group → 3 retailer friends onboard → Sunita earns 3 months extended free tier → referral flywheel turns.

**Requirements revealed:** Referral link generation, referral landing page with peer social proof, referral reward, referral tracking, retailer consent for social proof usage.

---

### Journey 7b: Rohan — Enterprise (LG Electronics India)

**Persona:** Rohan, 42, Digital Commerce Director, LG Electronics India. Evaluating AI search vendors.

**Differentiator:** GA4 behavioral data import — 3 years of LG's consumer search patterns inherited immediately. Competitors start cold. Platform starts with LG's own intelligence. LG signs enterprise contract — custom SLA, dedicated infra, quarterly business reviews.

**Requirements revealed:** GA4 event export/import, Salesforce Commerce Cloud connector, SSO/SAML, dedicated infra, product compatibility rules via copilot, enterprise onboarding.

---

### Three-Tier Product Model

| Tier | Retailer Type | Onboarding | Pricing |
|---|---|---|---|
| **Free → SMB** | Sunita (Shopify, CSV) | Self-serve ≤10 min | Free → $99 → $299/month |
| **Growth / Business** | Mid-market (API, multi-store, SLA) | Assisted setup | $299–$699/month |
| **Enterprise** | LG-scale (GA4, SSO, custom) | White-glove, dedicated infra | Custom (≥$1,500/month) |

---

## 6. Domain-Specific Requirements

### 6.1 Compliance & Regulatory

**India — DPDP Act 2023**
- Explicit consumer consent required before processing personal data — consent UI mandatory in search widget
- Purpose limitation: consumer search data used only for search/recommendations — no secondary use without fresh consent
- Data localisation: Indian consumer data processed and stored in Mumbai region only
- Right to erasure: consumers can request deletion of search history — honoured within mandated timeframe
- Data breach notification: notify Data Protection Board within 72 hours of discovery
- Consent framework must be updatable via config without redeploy

**UAE — PDPL (Federal Decree-Law 45/2021)**
- Data controller registration with UAE DPA required before commercial UAE launch
- Cross-border data transfer restrictions: UAE consumer data cannot leave UAE without adequacy decision
- DIFC retailers may fall under separate DIFC Data Protection Law — per-retailer jurisdiction assessment required

**Saudi Arabia — PDPA (2021)**
- NDMO oversight; cross-border transfer prohibition unless approved mechanism in place
- Saudi audit readiness checklist prepared before KSA launch

**AI-Specific Compliance**
- EU AI Act (Aug 2026): explainability requirements if platform serves EU consumers
- Audit trail of recommendation decisions available to enterprise retailers on request

**Dual-Jurisdiction Rule:** Data residency follows device location (not nationality). Indian users in UAE → UAE PDPL governs.

---

### 6.2 Architecture Decision Records

**ADR-001: Vector Database → Qdrant (self-hosted, AWS VPC per region)**
- Rationale: full data residency compliance (DPDP/PDPL), ACORN-based filtered HNSW for single-pass hybrid retrieval, Rust-based performance meets latency targets, payload filtering built-in for price/category queries, native sparse vector support for BM25 hybrid search
- Rejected: Pinecone (data leaves infrastructure — compliance risk), pgvector (insufficient performance at scale), Weaviate (heavier operational overhead)

**ADR-002: LLM Provider → OpenAI + Anthropic via LiteLLM abstraction (MVP); local model tier (Growth)**
- Rationale: quality + 2-provider resilience from day 1; LiteLLM abstraction enables provider swap without rearchitecting; consumer queries anonymised before external LLM call
- Data sovereignty rule: consumer search queries stripped of retailer identity, session tokens, PII at API gateway before external LLM call

**ADR-003: Multi-Region Data Routing → DNS geo-routing (primary) + jurisdiction header verification (secondary)**
- Rationale: DNS geo-routing handles 90% of traffic at infrastructure level; jurisdiction header verification catches edge cases

**ADR-004: Embedding Model → OpenAI text-embedding-3-small (MVP); BGE-M3 self-hosted (Growth)**
- Rationale: OpenAI at 50k products — 65 cents total ingestion cost, zero GPU infrastructure, fast iteration. BGE-M3 at scale — produces dense + sparse + ColBERT multi-vector in single forward pass, self-hostable, fine-tunable on retailer-specific query logs, multilingual (100+ languages)
- Switch trigger: monthly embedding API cost exceeds $500 OR 100k+ query-click pairs available for fine-tuning OR multilingual client requires BGE-M3 quality
- Abstraction: embedding service interface decoupled from implementation — URL config change, no code change

**ADR-005: Search Mode → Hybrid (BM25 sparse + dense vector) with ACORN filtered HNSW and RRF fusion**
- Rationale: BM25 wins on exact brand/model/SKU matching; dense vector wins on semantic intent and synonyms; neither alone is sufficient for retail; RRF fusion is scale-invariant and avoids score normalisation complexity
- Single Qdrant query call executes both modes in parallel — one network round trip

**ADR-006: Reranking → BGE Reranker v2-M3 (cross-encoder)**
- Rationale: cross-encoder reads query and product together — models token-level interaction, significantly more accurate than bi-encoder for vague/exploratory queries; top-50 candidates only — ~12ms on GPU; open source, multilingual
- Conditional activation: exploratory and bundle queries only; skipped for navigational and attribute queries where filters do the precision work

**ADR-007: Clustering → HDBSCAN on attribute feature vectors**
- Rationale: density-based, no fixed k required, identifies outliers automatically, works on attribute co-occurrence not embedding similarity (separates beach dress from office dress which embeddings conflate)

---

### 6.3 Retail Domain Patterns

- **Variant-aware search:** Products have size/colour/material variants — queries must resolve to correct variant
- **Sync latency:** Shopify webhook ≤1 hour; CSV batch ≤24 hours; stale data banner if sync age >2 hours
- **Seasonal scaling:** Diwali, Eid, festive peaks — infrastructure auto-scales; pre-warmed capacity alerts
- **Catalog normalisation:** Automated NLP + LLM layer normalises inconsistent retailer taxonomy before indexing
- **Zero-result capture:** All zero-result queries logged to retailer analytics within 24 hours
- **Cultural sensitivity filter:** Recommendation output filtered for culturally inappropriate pairings
- **Retailer isolation:** Recommendation engine strictly scoped per retailer — cross-retailer product leakage architecturally impossible in consumer-facing results

---

### 6.4 Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Cross-region data leak | Low | Critical | Automated routing compliance test every deploy; jurisdiction header verification |
| LLM prompt injection via product data | Medium | High | Input sanitisation + system prompt hardening |
| RAG hallucination — non-existent product recommended | Medium | High | Recommendations strictly grounded to retrieved results — no free generation |
| Sarvam AI outage | Low | High | Graceful fallback to chat; secondary ASR on standby |
| LLM provider rate limit / cost explosion | Medium | High | Multi-provider fallback; token budget + daily cost cap; anomaly detection |
| DPDP secondary legislation changes | Medium | High | Consent framework config-updatable without redeploy |
| CSV with PII uploaded | Medium | High | PII scanner on upload — reject before ingestion |
| Embedding model drift on update | Medium | High | Version-pin; automated recall regression test before promotion |
| Catalog brain LLM hallucination on schema | Medium | High | JSON schema validation on all LLM outputs; structured output prompting |
| Arabic cultural mismatch in results | Medium | High | Cultural context configuration; Gulf Arabic NLP tuning |
| Cold-start latency damages first impression | Medium | Medium | Index pre-warm; always-hot GPU pool; embedding cache |
| Retailer installs, drives zero traffic | High | High | Day 1/3/7 activation drip; in-product nudges; onboarding playbook |
| Shopify API rate limit at Diwali peak | Medium | High | Exponential backoff; staggered bulk syncs; queue depth monitoring |
| Mobile voice instability on 3G | High | Medium | WebSocket buffer + retry; voice 3G SLA ≤1,500ms end-to-end |
| Zero-result from over-strict filters | Medium | High | Constraint relaxation pipeline; price histogram-grounded relaxation |

---

## 7. Innovation & Novel Patterns

### Innovation Philosophy

Every innovation operates on one principle: **AI proposes, human decides.** The strongest version of every innovation gives control to the retailer, not to the AI. This is both better UX and a stronger trust architecture for enterprise buyers.

**Baseline Quality Gate:** No innovation is visible to retailers until core search quality meets threshold — null result rate < 8%.

---

### Innovation 1: Catalog Brain — Automated Intelligence Layer (New — Core Differentiator)

**What it is:** A fully automated catalog intelligence system that runs at ingest time, before any product reaches the search index. Given a raw product catalog from any domain — electronics, fashion, groceries, jewelry, fishing equipment — the Catalog Brain automatically:

1. Discovers all meaningful attributes via LLM-driven schema analysis using information-saturation-based sampling (not fixed counts)
2. Classifies each attribute as binary hard (size in apparel — never relax), continuous soft (price — relax with tolerance), or preference soft (color — influence ranking, never filter)
3. Normalises all attribute values via three-tier pipeline: canonical lookup table → fuzzy match → async LLM resolution queue
4. Extracts implicit attributes from product descriptions using LLM (e.g., "1.5 ton 5-star inverter AC" → structured capacity, star_rating, type fields)
5. Discovers semantic clusters via HDBSCAN on attribute feature vectors, labels them with LLM, and generates trigger phrases
6. Builds use-case layer mapping consumer mental models to attribute combinations ("living room TV", "commute headphones", "beach dress")
7. Builds price histograms per category for grounded constraint relaxation
8. Computes quality scores per product (rating + return rate + catalog completeness)

**Why it's novel:** Every existing search platform requires human schema definition, manual synonym lists, and developer configuration. The Catalog Brain replaces all of this with zero manual input. A new client onboards, points at their PIM, and accurate search works on day one — for any domain.

**Delta handling:** Only changed SKUs are reprocessed on every PIM push. Semantic clusters rebuild weekly or on seasonal events. Price histograms rebuild on every delta.

---

### Innovation 2: Intelligent Auto-Configuration Engine

**What it is:** The platform analyzes each retailer's catalog domain, product taxonomy, query vocabulary distribution, and behavioral signals to automatically select optimal embedding dimensions, index types, similarity metrics, and cache TTLs — without manual tuning.

**Two operating modes:**
- **Autopilot** (SMB default): Auto-config applies automatically
- **Co-pilot** (Enterprise default): Engine proposes changes as a diff — merchandiser approves before applying

**Config Freeze mode:** No auto-changes during peak sale periods (Diwali, Ramadan, Dubai Shopping Festival).

**Catalog Health Score:** Auto-config engine outputs a Catalog Health Score (0–100) reflecting completeness, image quality, description richness, and synonym coverage — visible on day 1.

---

### Innovation 3: Cross-Retailer Anonymized Behavioral Intelligence

**What it is:** Anonymized, aggregated behavioral signals pooled across all retailers on the platform — improving cold-start performance, synonym discovery, and query-intent models for new retailers.

**Privacy controls:** Opt-in only; vertical isolation; minimum 50-retailer cohort before pooling; differential privacy with calibrated noise injection; reciprocity transparency.

**Timeline:** 18–30 months to cross-retailer intelligence critical mass. Fashion vertical expected at month 14; electronics month 22.

---

### Innovation 4: Voice + WhatsApp Copilot (India)

**What it is:** Sarvam AI-powered voice interface for Hinglish and Indian regional languages. WhatsApp Business API integration as the primary India admin channel.

**WhatsApp rules:** Pull-based only. First message is explicit onboarding consent. Service channel, not marketing channel.

**Voice latency budget:** 650ms target, 900ms acceptable ceiling. ASR multi-provider fallback: Sarvam AI primary → Google Cloud Speech-to-Text secondary.

---

### Innovation 5: Proactive Copilot Intelligence

**Query-first hierarchy:** The copilot is query-first. Proactive insights are secondary.

**Digest rules:** Subject line contains a specific number. Maximum 3 insights per digest. One-tap action link per insight.

**Data sufficiency gate:** Below 200 searches/week, no LLM insight generation.

---

### Innovation 6: Consumer Discovery Copilot (Vision Tier)

**Default (always on):** Instant visual closest-match alternatives with transparent label when search fails. No chatbot, no dialogue.

**Conversational layer (opt-in):** *"Help me find it"* button surfaces only when consumer signals intent to continue.

**Strict catalog scope:** Consumer discovery copilot never suggests products outside the retailer's inventory — enforced at retrieval layer, not prompt layer.

---

## 8. SaaS B2B Platform Requirements

### Tenant Model

```
Platform (Karthik)
  └── Retailer Tenant (Sunita's Sarees, LG India, Ahmed's Abayas...)
        ├── Catalog Index (isolated per tenant — Qdrant collection)
        ├── Catalog Brain Output (attribute registry, clusters, histograms)
        ├── Behavioral Data (isolated per tenant — Redis Streams)
        ├── Config Rules (isolated per tenant — PostgreSQL RLS)
        ├── RBAC Setup (Owner / Manager / Read-Only)
        └── Billing State (tier, usage, overage)
```

### Multi-tenancy Rules
- All data, search indexes, analytics, and copilot rules scoped per-retailer
- API layer enforces isolation; PostgreSQL RLS provides second line of defense
- Cross-retailer product leakage architecturally impossible in consumer-facing results
- Cross-retailer intelligence aggregated only from opt-in retailers, only anonymized

### Pricing Tiers

| Tier | Search Volume | Key Capabilities | Price |
|---|---|---|---|
| Free | ≤200 searches/week | Core search, basic analytics, weekly digest | $0 |
| Starter | ≤2,000/week | + Recommendations, copilot config | $99/month |
| Growth | ≤10,000/week | + WhatsApp copilot, A/B testing, cross-retailer intelligence | $299/month |
| Business | ≤50,000/week | + Dedicated infra, priority inference, SLA | $699/month |
| Enterprise | Custom | + SSO, GA4 bidirectional, custom connectors | Custom |

### Security Requirements

- All data in transit: TLS 1.3 minimum; all data at rest: AES-256; keys managed per-region
- API keys: scoped per retailer, rotatable, expiry configurable; API key leak detection (GitHub scanner)
- RBAC enforced at API layer (not just UI)
- Audit log: all admin actions logged with timestamp + actor
- Prompt injection defence: ALL retailer-provided content sanitised before LLM context injection
- PII scanner on CSV upload: reject files containing emails, phone numbers, names before ingestion
- Consumer sessions: anonymous 30-min sessions, browser localStorage, no PII stored
- Consumer consent: enforced server-side, cannot be bypassed by retailer frontend modification

---

## 9. Search & Discovery Architecture

*This section contains the complete technical design of the search engine. It is authoritative and implementation-binding.*

### 9.0 Design Principle — Two Worlds

The search system is divided into two worlds that must never bleed into each other:

**World 1 — Catalog Intelligence (Ingest-time).** Runs offline. LLM-heavy. Latency irrelevant. Correctness is everything. All intelligence is precomputed here. If World 1 is correct, World 2 is fast and dumb.

**World 2 — Query Execution (Query-time).** Runs on every request. No LLM. No ML inference except cross-encoder reranker (conditional). Reads precomputed structures from World 1 and executes. Sub-100ms budget.

---

### 9.1 Catalog Intelligence Layer (World 1)

#### 9.1.1 PIM Sync & Ingest Contract

- PIM sync service is the single source of truth. Pulls from client's PIM/Shopify/CSV/crawl, normalises schema, pushes to vector DB.
- Sync is delta-based. Only changed SKUs are reprocessed. Full reindex only on schema changes or major catalog events.
- Multi-client support from day one. Each client is an isolated Qdrant collection with its own catalog intelligence structures.
- Event streaming via Kafka: `CREATE`, `UPDATE`, `DELETE` events trigger appropriate pipeline stages.

**Update routing by event type:**
```
Price change       → rebuild price histogram (immediate)
                   → update Qdrant payload price field (immediate)
Description change → re-run implicit extraction → re-embed → upsert vector
Attribute change   → re-run normalisation → update payload
Category change    → re-assign cluster → re-tag
Stock change       → update in_stock field immediately (highest priority, <30s)
New attribute val  → Tier 3 LLM queue
```

Stock changes are the most latency-sensitive update. Never batched.

#### 9.1.2 Schema Detection & Attribute Coverage-Maximizing Sampling

**Sampling algorithm:** Not fixed product count. Greedy set cover over attribute-value pairs. Algorithm picks the product that maximises new unseen attribute-value pairs at each step. Terminates when marginal new information per product falls below threshold (default: fewer than 2 new attribute-value pairs per product). For a uniform category: ~40 products. For electronics with 60+ attributes: ~400 products. Data decides, not engineer.

**Variant handling:** Variants of the same SKU family count as one product for sampling. They contribute only the dimensions they vary on (color, size).

**LLM schema job output per category:**
```json
{
  "category": "washing_machine",
  "attributes": [
    {
      "name": "capacity_kg",
      "type": "continuous_soft",
      "unit": "kg",
      "observed_values": [6, 7, 7.5, 8, 8.5, 9, 10, 11, 12],
      "semantic_expressions": {
        "big family": ">=8",
        "compact": "<=6",
        "large capacity": ">=9"
      }
    },
    {
      "name": "color",
      "type": "preference_soft",
      "values_canonical": ["white", "silver", "grey", "black"],
      "lab_indexed": true
    },
    {
      "name": "load_type",
      "type": "binary_hard",
      "values": ["front_load", "top_load"]
    },
    {
      "name": "energy_rating",
      "type": "binary_hard",
      "values": ["A", "A+", "A++", "A+++"],
      "semantic_expressions": {
        "energy efficient": ["A++", "A+++"],
        "eco friendly": ["A++", "A+++"],
        "5 star": "A+++"
      }
    },
    {
      "name": "price",
      "type": "continuous_soft",
      "tolerance_pct": 5,
      "histogram_buckets": 12
    }
  ]
}
```

**Attribute type definitions:**
- `binary_hard`: Never relaxed. Size in apparel. If the user says M, L is wrong.
- `continuous_soft`: Relaxed with tolerance band grounded in histogram data. Price, screen size, capacity.
- `preference_soft`: Never used as a hard filter. Baked into the embedding, influences ranking. Color, style, occasion.

This registry is persisted in Redis per client per category. Referenced at query time as a lookup — no ML inference.

#### 9.1.3 Normalisation Pipeline (Three Tiers)

All incoming attribute values are normalised before any product is indexed. The pipeline runs in sequence per attribute value.

**Tier 1 — Canonical lookup table (80–85% of volume, sub-millisecond):**
Built once per category at onboarding via LLM on sampled products. Stored as flat dictionary in Redis. Applied as direct lookup at ingest.

Examples for electronics:
```
"8 gb ram" → ram_gb: 8
"8GB" → ram_gb: 8
"8 gigabytes" → ram_gb: 8
"8 gigs" → ram_gb: 8
"WHT" → color: white
"stainless steal" → material: stainless_steel
"SS body" → material: stainless_steel
```

Unit resolver sub-component handles all physical dimensions:
- Weight: 8000g → 8kg, "eight kg" → 8kg
- Storage: 0.25TB → 256GB, "256 solid state" → storage_gb: 256, type: SSD
- Screen: 139cm → 54.7 → round to 55 inches
- AC capacity: 18000 BTU → 1.5 tons, "one and a half ton" → 1.5

Written number resolution runs before numeric extraction: "one and a half ton" → "1.5 ton" → regex catches it.

**Tier 2 — Fuzzy match (10–12% of volume, in-memory, no I/O):**
- Levenshtein distance within threshold per attribute type
- Phonetic matching for brand names ("Samsang" → Samsung)
- Unit parsing for numerics (strip whitespace, normalise decimal separator)

**Tier 3 — Async LLM resolution queue (5–8% of volume):**
- Values that fail both lookup and fuzzy are queued
- Product indexed immediately with `normalization_pending: true` — goes live in search with raw value
- LLM receives: raw value + attribute name + category + 5 similar products as context
- Outputs: mapping to existing canonical OR new canonical value
- Canonical table updated — future products with same raw value hit Tier 1
- Product payload updated in Qdrant when resolved

**Tier 4 — Feedback from zero-result queries (continuous):**
Zero-result queries containing valid product attributes → normalization miss signal → feeds back into Tier 1.

**Normalisation consistency test (CI gate):**
These three queries must produce identical parse output. If they diverge, the normalisation pipeline has a bug:
```
"8kg washing machine"
"8 kilogram washing machine"
"8000 grams washing machine"
```
All must parse to: `{category: washing_machine, capacity_kg: {value: 8, range: [7.5, 8.5]}}`

#### 9.1.4 Implicit Attribute Extraction

For each product, the LLM reads title + description + category schema and outputs structured JSON for attributes not in structured fields.

```
Input: "This Samsung 1.5 ton 5-star inverter split AC comes in white 
        with auto-clean filter and Wi-Fi connectivity..."

Output: {
  "capacity_tons": 1.5,
  "star_rating": 5,
  "type": "inverter",
  "form_factor": "split",
  "color": "white",
  "features": ["auto-clean filter", "wifi"]
}
```

Conflicts: structured field always wins over extracted value.

At 50k products via Anthropic Batch API: ~$15-20 one-time cost. At 30M: Batch API async at significantly reduced cost.

#### 9.1.5 Semantic Cluster Graph

**Why attribute co-occurrence, not embeddings:**
Embedding-based clustering groups "beach dress" and "office dress" together because both are semantically similar dresses. Attribute co-occurrence separates them: chiffon + floral + midi ≠ structured + formal + pencil. The distinction matters for use-case cluster accuracy.

**Algorithm:**
1. Build sparse attribute feature vector per product (dimensions = canonical attribute-value pairs)
2. Run HDBSCAN per category independently — density-based, no fixed k, identifies outliers
3. For each cluster, extract centroid product + 3-5 cluster members
4. LLM characterises each cluster:

```json
{
  "cluster_id": "dress_cluster_1",
  "label": "beach_resort_dress",
  "trigger_phrases": [
    "beach dress", "resort wear", "vacation dress",
    "beach holiday outfit", "summer beach dress",
    "flowy beach dress", "tropical dress",
    "holiday dress", "beach party dress", "resort casual"
  ],
  "attribute_signature": {
    "material": ["chiffon", "georgette", "linen"],
    "pattern": ["floral", "tropical", "printed"],
    "length": ["midi", "maxi"],
    "occasion": ["beach", "casual", "resort"]
  }
}
```

5. Tags propagate to all cluster members as `semantic_tags: ["beach_resort_dress"]` in Qdrant payload — indexed as keyword field for sub-millisecond lookup

**Delta cluster assignment:**
New product → compute attribute vector → distance to existing cluster centroids → within threshold: assign → outside threshold: flag as outlier → enough outliers in neighbourhood: trigger new cluster discovery job.

Cluster re-characterisation triggers: low coherence signal (within-cluster click correlation drops below threshold), or seasonal catalog event.

**Use-case layer (second layer on top of attribute clusters):**
LLM generates use-case to attribute mappings at onboarding from world knowledge — no product data needed:

```json
"living_room_tv": {
  "triggers": ["living room TV", "main TV", "family TV", "home theatre"],
  "preferred_attributes": {
    "screen_inches": ">=55",
    "panel_type": ["OLED", "QLED", "IPS"],
    "viewing_angle": "wide",
    "smart_tv": true
  }
},
"commute_calls": {
  "triggers": ["commute", "travel", "office calls", "WFH headset",
               "meetings", "conference calls"],
  "preferred_attributes": {
    "anc": true,
    "microphone_quality": "high",
    "battery_life_hrs": ">=20"
  }
}
```

This covers categories the LLM understands from world knowledge: electronics, fashion, groceries, jewelry, toys, fishing, boats. For highly specialised professional categories, use-case layer can be seeded with one-time domain expert input.

#### 9.1.6 Price Histograms & Catalog Intelligence Structures

Price histograms per category per client — full distribution with cluster boundary identification via gap analysis. Not just min/max.

Purpose: constraint relaxation is grounded in actual data. When "white washing machine under ₹3000" yields zero results, relaxation goes to the next non-empty histogram bucket containing white washing machines — not a fixed increment, not a guess.

Additional precomputed structures stored in Redis:
```
price_histogram          → query-time relaxation, "cheapest", "costliest"
attribute_rankings       → "most energy efficient", "highest rated", "newest"
semantic_clusters        → cluster registry with trigger phrases and attribute signatures
use_case_layer           → use-case to attribute mapping
trending_scores          → decaying CTR + conversion per SKU (refreshed every 2 hours)
business_boost_rules     → retailer-defined multipliers and hard pins
quality_scores           → composite rating + return rate + catalog completeness (daily)
constraint_definitions   → attribute type per field (binary_hard / continuous_soft / preference_soft)
relaxation_ordering      → which attribute drops first per category (derived from type classifications)
```

**Freshness schedule:**
- Trending scores: every 2 hours
- Price histograms: every PIM delta push
- Quality scores: daily
- Semantic clusters: weekly or on seasonal trigger
- Use-case layer: weekly or on major catalog event
- Normalization table: every delta for new values
- Business boost rules: real-time (retailer-configurable via UI)

#### 9.1.7 Visual Attribute Extraction (Multimodal — Fashion, Cosmetics, Jewelry)

For categories where supplier text is insufficient (shade names, material drape, style silhouette), VLM reads product images at ingest:

**VLM output per product image:**
```json
{
  "color_name": "ruby_red",
  "color_lab": [41.2, 52.8, 23.1],
  "color_family": "red",
  "finish": "matte",
  "undertone": "cool",
  "pattern": "solid",
  "occasion_visual_cue": "evening_party"
}
```

**LAB color space** (CIELAB) is used for color storage rather than names. Enables perceptual distance queries: "brick red lipstick" → LAB coordinates → range filter on LAB field → finds MAC Ruby Woo even though "brick red" never appears in the product description.

**Multi-angle images:** VLM runs on all available angles. Attributes are merged (most common value wins for color; detail shots contribute material and construction attributes the front image misses).

**Image embedding for visual search:** CLIP/SigLIP encodes each product image into a 768/1024-dim vector stored as a separate `image_vec` field in Qdrant alongside the text `dense_vec`. Enables image-as-query visual search.

At MVP: VLM attribute extraction only (image → structured attributes). Visual search (image-as-query) launches at Growth tier.

**Model selection by category:**
- General retail: CLIP ViT-L/14 (zero fine-tuning, works across categories)
- Fashion: FashionCLIP (fine-tuned on fashion-specific image-text pairs)
- Cosmetics/jewelry: SigLIP fine-tuned on catalog's own product image-title pairs once 50k+ pairs available

---

### 9.2 Query Understanding Pipeline (World 2)

All steps run at query time. Total budget: ≤8ms for all query understanding steps combined. No LLM in this path.

#### 9.2.1 Category Detection (~1ms)

Match query tokens against category keyword index from catalog intelligence. "Washing machine" → `appliances/laundry`. "Kurti" → `fashion/ethnic_wear`. Fallback for ambiguous queries: embed query, find nearest category centroid via cosine similarity.

#### 9.2.2 Session Context Merge (~0ms)

If `session_context` is passed in the API call (from caller who maintains session state), merge with current query:

```json
Prior session state: {category: "washing_machine", price_max: 3000}
Current query: "get me in white"
Merged: {category: "washing_machine", price_max: 3000, color: "white"}
```

Search API is stateless. Caller owns session state and passes it on every request.

#### 9.2.3 Structured Attribute Extraction (~3ms)

Lookup query tokens against the canonical attribute registry for the detected category. Not NER. Not ML. Pure lookup against precomputed structures.

```
"white" → color: white (preference_soft → goes into embedding, not filter)
"under 3000" → price: <3000 (continuous_soft → filter with tolerance)
"front load" → load_type: front_load (binary_hard → hard pre-filter)
"energy efficient" → energy_rating: [A++, A+++] (semantic expansion → hard filter)
"8kg" → capacity_kg: 8 (continuous_soft → range filter [7.5, 8.5])
```

Unit resolver runs first: "8 kilograms" → 8, "8000 grams" → 8, "one and a half ton" → 1.5.

**Negative constraint extraction:**
```
"without soy" → must_not: ingredients: soy
"no paraben" → must_not: ingredients: paraben, dietary_flags: paraben_free
"gluten free" → dietary_flags: gluten_free + must_not: ingredients: [gluten, wheat]
```

#### 9.2.4 Semantic Core Extraction (~0ms)

Remove all structured tokens from query. What remains is the semantic core — embedded for vector search.

```
"white front load washing machine under ₹3000"
→ semantic core: "washing machine"
```

The semantic core is what gets embedded. Not the full raw query. Clean signal, lower noise.

#### 9.2.5 Semantic Tag Lookup (~1ms)

Check if semantic core or full query matches any cluster trigger phrase in the semantic cluster graph.

```
"beach dress" → tag: beach_resort_dress → additional keyword filter in retrieval
"commute headphones" → tag: commute_anc_headphones
"living room TV" → use_case: living_room → preferred attributes appended to retrieval bias
```

If match: cluster tag or use-case added as soft filter signal. Products within the matched cluster rank higher.

#### 9.2.6 Query Execution Plan Output

```json
{
  "category": "appliances/laundry",
  "semantic_core": "washing machine",
  "hard_filters": {
    "in_stock": true,
    "load_type": "front_load"
  },
  "soft_constraints": {
    "capacity_kg": {"value": 8, "range": [7.5, 8.5]},
    "price_max": 3000,
    "price_tolerance_pct": 5
  },
  "preference_signals": {
    "color": "white"
  },
  "semantic_tags": [],
  "use_case": null,
  "relaxation_sequence": ["preference_soft", "continuous_soft"],
  "reranker_active": false,
  "latency_budget_ms": 35
}
```

---

### 9.3 Hybrid Retrieval Engine

#### 9.3.1 Qdrant Collection Schema

```
Collection: products_{client_id}

Vectors:
  dense:  1536-dim (OpenAI) or 1024-dim (BGE-M3) — cosine similarity
  sparse: BM25 sparse — Qdrant built-in, same inverted index

Payload (indexed fields — keyword/float/bool indexes created at setup):
  price: float
  category: keyword
  brand: keyword
  color: keyword
  color_lab: float[3]     (LAB color space for perceptual queries)
  size: keyword
  material: keyword
  gender: keyword
  in_stock: bool
  semantic_tags: keyword[]
  normalization_pending: bool
  ram_gb: float
  storage_gb: float
  screen_inches: float
  energy_rating: keyword
  quality_score: float
  trending_score: float
  client_id: keyword      (tenant isolation enforcement)
```

#### 9.3.2 ACORN Filtered Hybrid Search

Single Qdrant query call. Both dense and sparse execute in parallel within Qdrant. ACORN handles filtered HNSW in single pass.

**ACORN principle:** When traversing the HNSW graph and reaching a node that fails the filter (e.g., grey washing machine when filter requires white), ACORN expands to that node's neighbors — using it as a bridge, not a result. Two-hop neighbor expansion. Graph connectivity is maintained. Filter accuracy is maintained. No pre-filtering (which breaks graph connectivity) or post-filtering (which misses results).

**Filter application:**
- `binary_hard` constraints → ACORN pre-filter (inside HNSW traversal)
- `in_stock: true` → always applied, never relaxed
- `client_id` → always applied, tenant isolation
- `continuous_soft` with tolerance band → ACORN pre-filter on expanded range
- `preference_soft` (color) → NOT applied as filter, baked into embedding instead
- `semantic_tags` → soft keyword filter (boosts, doesn't exclude)

**RRF fusion:**
```
rrf_score(product) = Σ 1 / (k + rank_i)  for each retriever list i
k = 60 (standard constant from DeJean et al. 2009)
```

RRF is rank-based — no score normalisation needed. BM25 scores (unbounded) and cosine similarities ([−1,1]) cannot be added directly. RRF solves this. Default fusion method; switch to weighted linear combination only after 3+ months of category-specific calibration data.

**Retrieval returns:** Top 50 merged candidates with their Qdrant payloads.

#### 9.3.3 Latency Targets by Query Type

| Query type | Steps active | Target P95 |
|---|---|---|
| Navigational (exact SKU/brand) | Category detect + BM25 only + business rules | 20ms |
| Attribute (color/size/price) | Full hybrid + ACORN filters + no reranker | 35ms |
| Exploratory (vague/semantic) | Full hybrid + reranker | 60ms |
| Zero-result relaxation | Two retrieval passes | 90ms |
| Broad browse ("show me TVs") | Trending precomputed lookup | 15ms |

---

### 9.4 Ranking & Reranking Layer

#### 9.4.1 Cross-Encoder Reranker (Conditional)

**Activation:** Exploratory queries, bundle queries, vague intent queries. Not for navigational or attribute queries.

**Why cross-encoder:** Bi-encoder embeds query and product independently — cannot model token-level interaction. Cross-encoder receives both concatenated as a single input. Full attention across all tokens. "Best laptop for video editing" → cross-encoder sees "editing" next to "color-accurate display" and "GPU" — not just geometric proximity.

**Model:** BGE Reranker v2-M3 — open source, multilingual, ~12ms on GPU for top-50.

**Input:** Original (pre-parse) query + product text (title + description + brand + category snippet).

**Output:** Relevance score per candidate, candidates reordered.

**Only reranks top 50** — never full catalog. Cost control is architectural.

#### 9.4.2 Business Rules Blend

Final score is additive blend. Relevance is never overridden, only supplemented.

```
final_score = (relevance_weight × relevance_score)
            + (trending_weight  × trending_score)
            + (quality_weight   × quality_score)
            + boost_delta         if SKU is retailer-boosted
```

**Dynamic weights by query specificity:**
- Specific query (many constraints extracted): relevance 70%, signals 30%
- Broad query (few/no constraints): relevance 30%, popularity + business intent 70%

Query specificity is measured by number of constraints extracted in query understanding step.

**Hard pins:** Retailer explicitly maps query patterns to pinned SKU positions. Applied after scoring. Transparent to analytics.

**Business rules are additive, never multiplicative.** A zero-relevance product cannot be boosted to top position regardless of business multiplier.

#### 9.4.3 Learning-to-Rank (Growth Phase)

Once sufficient behavioral data is accumulated (~90 days live traffic), LambdaMART model trained on position-bias-corrected click and conversion signals replaces the static blend formula.

**Feature set:**
- Dense vector similarity score, BM25 score, RRF merged score, cluster tag match
- Historical CTR for this product, historical purchase rate, days since last purchase
- Quality score, trending score, catalog completeness score
- Is promoted (bool), margin tier, inventory depth
- Historical CTR for this exact query + product pair

**Position bias correction:** Inverse propensity weighting — clicks at position 5 are weighted higher than clicks at position 1 (stronger evidence of genuine relevance). Intervention harvesting from A/B test log variation estimates position bias without explicit randomisation.

**Training objective:** Start with click rate (available from day 1). Shift to order rate at 90 days (most robust signal per SIGIR research). Add-to-cart ratio is least robust — deprioritise.

**Retraining cadence:** Weekly.

---

### 9.5 Multimodal Layer

#### 9.5.1 Image-as-Query Visual Search (Growth Phase)

User uploads an image. CLIP/SigLIP encodes it into 1024-dim vector. Queried against `image_vec` field in Qdrant. ACORN filters still apply (session price filter, category, in_stock). One additional vector field lookup — same pipeline, different field.

**Composed image retrieval:** "Something like this but in blue" — fuse image vector and text modifier vector. Fused vector points to blue products matching original visual style.

#### 9.5.2 LAB Color Space Query

"Brick red lipstick" → query understanding maps "brick red" to LAB coordinates via semantic expansion dictionary → Qdrant range filter on `color_lab` field using perceptual distance threshold → finds MAC Ruby Woo (LAB: [41.2, 52.8, 23.1]) even though "brick red" never appears in the product data.

CIEDE2000 distance formula for perceptual color matching.

---

### 9.6 Zero-Result Handling & Constraint Relaxation

#### 9.6.1 Relaxation Execution

After retrieval, count merged candidates. If below threshold (default: 10 products):

1. **Preference soft drops first** — remove color filter. Re-execute.
2. **Continuous soft relaxes** — expand price to next non-empty histogram bucket. Not a fixed increment. The histogram tells you where the next cluster of products actually exists.
3. **Binary hard never drops** — size in apparel, category, tenant isolation.

```
User: "white washing machine under ₹3000"
Retrieval: 0 results (no white washing machines ≤₹3000)

Step 1: Drop color → still 0 (no washing machines ≤₹3000 at all)
Step 2: Histogram lookup → cheapest washing machine bucket: ₹3200-₹3800
         Relax price to ₹3200 (next non-empty bucket)
         Retrieval: 4 results (all ≥₹3200, mixed colors)

Response: "Closest white washing machines start at ₹3200"
Constraint satisfaction vector per result: {price: relaxed, color: not_met, in_stock: true}
```

#### 9.6.2 Configurable Relaxation Policy

Business layer (configurable per client per category via dashboard UI, no code):
- Per-attribute relaxation permission ("color is never relaxable for us")
- Relaxation ordering override
- Price tolerance band percentage override
- Promotion override threshold ("surface boosted SKUs within 8% of price ceiling with disclosure")
- Zero-result final fallback (category trending / similar category / curated / show all with disclaimer)

All stored as JSON config in Redis. No code changes to modify.

#### 9.6.3 Response Contract

Every search response includes:
```json
{
  "results": [...],
  "query_interpreted_as": {
    "category": "washing_machine",
    "hard_filters": {"in_stock": true},
    "soft_constraints": {"price_max": 3000, "relaxed_to": 3200},
    "preference_signals": {"color": "white"}
  },
  "relaxation_applied": ["price_band_extended_to_3200"],
  "search_mode": "hybrid_filtered",
  "latency_ms": 38,
  "constraint_satisfaction": {
    "price": "relaxed",
    "color": "not_met",
    "in_stock": "met"
  }
}
```

---

### 9.7 Feedback Loop & Continuous Improvement

#### 9.7.1 Signal Collection

All user interaction events collected via Kafka:
```json
{
  "session_id", "query", "results_shown",
  "clicked_product_id", "click_position",
  "dwell_time_seconds", "add_to_cart", "purchased", "timestamp"
}
```

Label scale: Purchase=4 (strongest), Add-to-cart=3, Click+dwell>30s=2, Click+bounce=1, Impression=0 (implicit negative).

#### 9.7.2 Feedback → Five Improvement Targets

| Target | Signal used | Cadence |
|---|---|---|
| LTR ranker | Position-bias-corrected clicks + purchases | Weekly retrain |
| Semantic expansion dictionary | Query reformulation chains, zero-result sequences | Weekly |
| Semantic cluster coherence | Within-cluster click correlation | Monthly re-characterisation |
| Normalisation table | Zero-result queries containing valid attributes | Continuous |
| Image embedding model | Visual search click pairs | Quarterly fine-tune |

#### 9.7.3 Cold Product Problem

Products that are never retrieved get zero feedback and stay invisible. **Monthly catalog coverage audit:** For a random sample of products, construct the most natural query a user would use to find them. Run that query. Check if the product appears in top 50. Products that don't → flagged for re-embedding, re-normalisation, or manual review.

---

## 10. Functional Requirements

### 1. Onboarding & Catalog Ingestion

- **FR1:** A retailer can connect their Shopify store via OAuth and have their product catalog synced without entering any product data manually
- **FR2:** A retailer can upload a product catalog via CSV without developer assistance, with automatic field detection and mapping
- **FR3:** A retailer can see a live search result from their own products within 2 minutes of beginning catalog ingestion, before full sync completes
- **FR4:** A retailer can view the status and progress of their catalog sync in real time
- **FR5:** A retailer can view a Catalog Health Score reflecting product completeness, description quality, image presence, and synonym coverage immediately after onboarding
- **FR6:** A retailer can map their custom product fields to the platform's schema without developer help
- **FR7:** The platform automatically re-syncs the catalog when products are created, updated, or deleted in the connected storefront
- **FR8:** A retailer can trigger a manual full catalog re-sync from the dashboard
- **FR9:** A retailer is notified when catalog sync fails or falls behind a defined lag threshold
- **FR10:** The platform validates uploaded catalog data for quality issues and presents a prioritised fix list to the retailer
- **FR10a:** The catalog brain automatically discovers all meaningful attributes in any product catalog without human schema definition
- **FR10b:** The catalog brain automatically classifies each attribute as binary hard, continuous soft, or preference soft based on its semantic type
- **FR10c:** The catalog brain automatically normalises inconsistent attribute values across suppliers using a three-tier pipeline (lookup, fuzzy, async LLM) with zero manual intervention
- **FR10d:** The catalog brain automatically extracts structured attributes from unstructured product descriptions using LLM at ingest time
- **FR10e:** The catalog brain automatically discovers semantic clusters (e.g., "beach dress", "gaming laptop", "commute headphones") and generates trigger phrases — without human taxonomy definition
- **FR10f:** The catalog brain automatically builds a use-case layer mapping consumer mental models to attribute combinations for any product category
- **FR10g:** The catalog brain builds and maintains price histograms per category per client for constraint-relaxation grounding

### 2. Search Engine Capabilities

- **FR11:** A consumer can search a retailer's product catalog using natural language in English, Hindi (Hinglish), Indian regional languages, and Arabic
- **FR12:** A consumer can search by voice on supported storefronts
- **FR13:** A consumer can search by text chat with appropriate script rendering and layout direction per language
- **FR14:** The platform returns semantically matched results for natural language queries, resolving colloquial expressions, cultural references, and price/attribute intent without requiring exact keyword matches
- **FR15:** For any retailer with indexed products, the platform returns a result for every consumer query — returning closest-matching products with a transparent label when no exact catalog match exists
- **FR16:** A consumer can refine search results using filters based on product attributes available in the retailer's catalog
- **FR17:** The platform resolves follow-up queries using context from the consumer's current browsing session
- **FR18:** A consumer's search session maintains context across interactions within a single browsing visit
- **FR19:** A retailer can enable session-less mode for privacy-sensitive verticals
- **FR20:** The platform logs every zero-result query and makes it available in the retailer's analytics
- **FR21:** Search results respect retailer-configured boost rules, product pins, and exclusion rules
- **FR21a:** A consumer can see query suggestions as they type in the search interface
- **FR21b:** A consumer can navigate beyond the first page of search results
- **FR21c:** The platform recognises queries outside its product search scope and responds with a graceful non-product response
- **FR21d:** The search API executes hybrid BM25 + dense vector retrieval in a single parallel Qdrant call using ACORN filtered HNSW
- **FR21e:** The search API applies hard constraints (binary hard attributes, in-stock, tenant isolation) as ACORN pre-filters inside HNSW traversal — not as post-retrieval filters
- **FR21f:** The search API never applies preference-soft attributes (color, style, occasion) as hard filters — they are baked into the embedding and influence ranking only
- **FR21g:** When a constrained query yields fewer than threshold results, the platform relaxes constraints in a defined order (preference soft first, continuous soft second, binary hard never) grounded in catalog price histograms
- **FR21h:** The search API accepts session context from the caller and merges it with the current query — search API itself is stateless
- **FR21i:** The platform applies a cross-encoder reranker (BGE Reranker v2-M3) to exploratory and bundle queries — not to navigational or attribute queries
- **FR21j:** The query understanding pipeline extracts structured attributes via lookup against the catalog brain registry — not via ML NER at query time
- **FR21k:** The semantic cluster graph and use-case layer are consulted at query time as lookups — returning cluster tags and use-case preferred attributes that bias retrieval without hard-filtering
- **FR21l:** Every search response includes a constraint satisfaction vector and relaxation disclosure indicating which constraints were met, relaxed, or not met

### 3. Recommendations & Personalization

- **FR22:** The platform surfaces cross-sell recommendations (complementary products) contextually during a consumer's search session
- **FR23:** The platform surfaces upsell recommendations (higher-value alternatives) contextually based on query intent
- **FR24:** Recommendations are strictly scoped to the retailer's own catalog
- **FR25:** A retailer can configure product relationship rules via the admin copilot
- **FR26:** The platform upgrades recommendation quality automatically from catalog-structure-based rules to behavioral signals as consumer interaction data accumulates
- **FR27:** A retailer can view which cross-sell and upsell recommendations led to consumer purchases attributed to the platform

### 4. Visual Search (Growth Phase)

- **FR27a:** A consumer can upload an image to search for visually similar products
- **FR27b:** A consumer can combine an image with a text modifier ("something like this but in blue") to refine visual search
- **FR27c:** The platform extracts visual attributes (color in LAB space, material, pattern, style, occasion cues) from product images at ingest time without supplier-provided descriptions
- **FR27d:** The platform stores product image embeddings (CLIP/SigLIP) as a separate searchable vector field alongside text embeddings
- **FR27e:** Color queries ("brick red lipstick") are resolved via perceptual LAB color space distance — not keyword matching — enabling shade discovery across brands that use non-standard color names

### 5. Admin Copilot & Configuration

- **FR28–FR35:** *(as previously defined — retained unchanged)*

### 6. Retailer Analytics & Insights

- **FR36–FR43:** *(as previously defined — retained unchanged)*

### 7. Consumer Privacy & Data Rights

- **FR44–FR47:** *(as previously defined — retained unchanged)*

### 8. Access Control & Team Management

- **FR48–FR53:** *(as previously defined — retained unchanged)*

### 9. Platform Growth & Monetisation

- **FR54–FR59:** *(as previously defined — retained unchanged)*

### 10. Platform Operations *(Internal)*

- **FR60–FR65:** *(as previously defined — retained unchanged)*

### 11. Supplemental

- **FR69–FR71:** *(as previously defined — retained unchanged)*

### 12. Onboarding Wizard *(added 2026-04-05)*

- **FR-OB1:** The onboarding wizard guides a new retailer through 4 steps (workspace setup → connect data → enable features → 2-minute preview ceremony) before reaching the main dashboard
- **FR-OB2:** Step 1 collects: store name, industry, primary region (India / Middle East / both), language preference
- **FR-OB3:** Step 2 presents 4 data source options as selectable cards — Shopify OAuth, CSV/Excel upload, URL crawl, REST API. Only the selected source's sub-panel is visible
- **FR-OB4:** Selecting Shopify initiates simulated OAuth flow; CSV shows drag-drop zone; URL shows URL input; API shows endpoint + key fields
- **FR-OB5:** When the retailer triggers data import, a progress bar and live log stream show catalog discovery milestones (schema detection, attribute mapping, index build, quality score)
- **FR-OB6:** On completion, Step 2 shows a summary tile: products indexed, attributes discovered, data quality score
- **FR-OB7:** Step 3 presents all search features as toggleable cards. Features default to on. A Copilot hint is visible: "Turn everything on — Copilot will suggest optimisations once queries arrive"
- **FR-OB8:** Step 4 (ceremony) shows "Your store is now searchable", a health score ring, a live search box, and 3 sample results from the retailer's catalog
- **FR-OB9:** The wizard step indicator is always visible at the top with completed steps marked
- **FR-OB10:** A retailer can navigate back to any previous step without losing data

### 13. Features Management Screen *(added 2026-04-05)*

- **FR-FEAT1:** The features screen shows all search features as cards with on/off toggle, feature name, description, and current status
- **FR-FEAT2:** Features with configurable parameters expose an inline "Configure" panel showing key-value pairs the retailer can edit (e.g. typeahead: max suggestions, min characters, debounce)
- **FR-FEAT3:** Every feature card has an "Ask Copilot" button that pre-fills the copilot input with a tuning prompt for that feature and navigates to the Copilot view
- **FR-FEAT4:** A separate "Feature flags" section shows experimental / beta features (visual search, conversational follow-up, Arabic RTL widget) with an A/B toggle and a beta badge
- **FR-FEAT5:** Toggling a feature updates its state immediately with visual feedback (border color change); the change is logged in the changelog

### 14. Impact View *(added 2026-04-05)*

- **FR-IMP1:** A dedicated "Impact" dashboard view shows the retailer the total platform-attributed revenue recovered in the current billing period as a hero number
- **FR-IMP2:** The revenue recovery hero breaks down into three sub-metrics: zero-result sessions saved (with average order value), intent-matched conversions that keyword search would have missed, and cross-sell revenue added
- **FR-IMP3:** A "Before vs After" side-by-side panel shows the same query processed by (a) basic keyword search and (b) Nexora semantic search — illustrating what the retailer's customers would have seen without the platform
- **FR-IMP4:** The "Before" side must show the keyword search zero-result state with an explicit message; the "After" side shows matched products with intent tags and match scores
- **FR-IMP5:** A benchmark comparison panel shows 4 metrics (zero-result rate, search→purchase rate, CTR, intent accuracy) as dual progress bars with Before/After values and delta percentages
- **FR-IMP6:** An "Intelligence unlocked" panel shows 4 auto-discovered intelligence items: synonym pairs auto-detected, demand gaps identified (with ₹ opportunity estimate), cross-sell patterns surfaced (with basket lift multiplier), intent clusters mapped
- **FR-IMP7:** A "Demand signals" table shows real queries customers typed this period, whether results were returned, estimated ₹ potential per query, and inline actions (Fix now → routes to Copilot pre-filled; Create bundle → routes to Copilot pre-filled). Zero-result queries are visually highlighted in red
- **FR-IMP8:** An ROI projection footer shows annualised impact (based on current month), ROI multiple vs platform cost, onboarding time, and number of developers required (always 0)
- **FR-IMP9:** A "Share this report" button generates a shareable read-only Impact summary (PDF or link)
- **FR-IMP10:** All monetary values on the Impact view are based on: zero-result count × retailer's average order value (pulled from ingestion metadata or configurable by retailer)
- **FR-IMP11:** Impact numbers are real when the retailer has ≥200 searches/week; below that threshold, the view shows projected estimates clearly labelled as "estimated based on industry benchmarks"

### 15. Debug & Trace Screen *(added 2026-04-05)*

- **FR-DBG1:** The Debug & Trace screen has two tabs: Design-time (test a query interactively) and Runtime (live query log)
- **FR-DBG2 (Design-time):** A retailer or developer can enter any query and click "Run Trace" to see it processed through the full pipeline
- **FR-DBG3:** The design-time trace shows 7 collapsible pipeline stages, each with: stage name, latency in ms, status indicator (ok / warn / error), and expandable I/O detail panel
  - Stage 1 — Tokenization: input string, output token array, language detected
  - Stage 2 — Intent Classification: category path, brand, constraints (hard/soft/preference), model used, token count
  - Stage 3 — Embedding: model name, vector dimensions, sample vector values (truncated)
  - Stage 4 — Hybrid Retrieval: BM25 top-5 with scores, vector top-5 with cosine similarity, blend alpha, candidate count
  - Stage 5 — Constraint Filter: filters applied, products dropped, products remaining
  - Stage 6 — Reranking: model name, position changes, active copilot boost rules applied
  - Stage 7 — Result Assembly: final result count, cross-sell items appended, total pipeline latency
- **FR-DBG4:** Each pipeline stage with a warning or error status shows a "Fix with Copilot →" button that pre-fills the copilot input with a context-aware fix prompt
- **FR-DBG5 (Runtime):** The runtime tab shows a live log of the most recent queries: timestamp, query text, latency, result count, zero-result flag, session ID
- **FR-DBG6:** Clicking any runtime log row expands to show the full 7-stage trace for that query
- **FR-DBG7:** The runtime log supports time-range filters (last 1h / 24h / 7d) and an Export button
- **FR-DBG8:** Zero-result queries in the runtime log are visually distinguished (red result count)
- **FR-DBG9:** The debug view is accessible to Owners, Managers, and Developers; read-only for Analysts
- **FR-DBG10:** Design-time traces are not stored; runtime traces are stored for 7 days by default, 30 days on Starter+

### 16. API & Embed Screen *(added 2026-04-05)*

- **FR-API1:** The API & Embed screen has three sections: API Keys, Widget Embed, and Docs/Usage
- **FR-API2:** A retailer can create, name, type (read-only / read+write), reveal, and revoke API keys from the UI without contacting support
- **FR-API3:** API keys are displayed masked by default; a "Reveal" action shows the full key for 30 seconds and logs the reveal event in the audit log
- **FR-API4:** The embed code section shows a pre-filled `<script>` tag with the retailer's ID and default config, ready to copy
- **FR-API5:** A language selector (JS Widget / React Component / REST API) switches the embed code block to the appropriate format
- **FR-API6:** A "Copy code" button copies the embed snippet to clipboard and provides visual confirmation
- **FR-API7:** The docs section shows API usage stats (calls today, P95 latency, error rate) and links to API Reference, Quickstart guide, and Postman collection
- **FR-API8:** API key creation requires the Owner or Developer role; Managers can view but not create or revoke

### 17. Settings + Changelog Screen *(added 2026-04-05)*

- **FR-SET1:** The settings screen has three tabs: Workspace, Changelog, Notifications
- **FR-SET2 (Workspace):** Editable fields: store name, industry, primary region, language, timezone. A "Save changes" button applies updates
- **FR-SET3 (Workspace):** A "Danger zone" section with Reset index and Delete workspace actions, each requiring confirmation. Only the Owner role sees this section
- **FR-SET4 (Changelog):** The changelog shows every copilot-applied or manually applied change as a table row: date, actor (user name or "Copilot"), action description, scope (SKU count or "Global"), and status (Applied / Reverted / Init)
- **FR-SET5 (Changelog):** Every Applied row has an "Undo" button that reverts the change and updates the row status to "Reverted". Undo is available for 30 days
- **FR-SET6 (Changelog):** A banner at the top of the changelog states: "All copilot changes are reversible within 30 days"
- **FR-SET7 (Notifications):** Toggles for: weekly search digest (email), zero-result alert (email, threshold configurable), WhatsApp digest (India, opt-in), inventory gap alerts, Copilot proactive suggestions
- **FR-SET8:** All settings changes are written to the audit log with timestamp and actor

---

## 11. Non-Functional Requirements

### NFR-P: Performance

- **NFR-P1:** Search API warm path (embedding cache hit): P95 ≤200ms. Cold path (cache miss): ≤800ms launch → ≤300ms month 6.
- **NFR-P2:** Search latency targets by query type: navigational ≤20ms, attribute ≤35ms, exploratory ≤60ms, zero-result with relaxation ≤90ms — all warm path.
- **NFR-P3:** Voice search end-to-end latency: ≤1,500ms on 3G, ≤800ms on 4G/WiFi.
- **NFR-P4:** Chat streaming: first token ≤300ms via SSE. Full response completion ≤2,000ms for 95% of queries.
- **NFR-P5:** Widget JavaScript bundle: ≤50KB gzipped, async-loaded, must not block host page render. CLS ≤0.1.
- **NFR-P6:** Onboarding pipeline: 10,000 SKU catalog ingested, indexed, and search-ready within ≤10 minutes of submission.
- **NFR-P7:** Semantic query cache (Redis): ≥30% hit rate floor, ≥40% target. TTL: 15 minutes. Cache keyed on cleaned semantic core (post-attribute-extraction), not raw query. Invalidated immediately on catalog update.
- **NFR-P8:** LLM inference: minimum 2 GPU instances pre-warmed per region at all times.
- **NFR-P9:** Sarvam AI voice pipeline: ASR timeout ≤800ms. Dual-path ASR race with Google Cloud Speech fallback activates if Sarvam AI does not return within 800ms.
- **NFR-P10:** Cross-encoder reranker: ≤15ms for top-50 candidates on GPU. Skipped for navigational and attribute queries.
- **NFR-P11:** Catalog brain full onboarding job (50k products): ≤8 hours end-to-end including LLM attribute extraction, clustering, and full embedding. Products searchable progressively during pipeline execution.

### NFR-S: Scalability

- **NFR-S1:** Platform must sustain 10,000 concurrent search sessions per region without degradation beyond defined P95/P99 latency thresholds.
- **NFR-S2:** Catalog ingestion pipeline must support up to 5 million SKUs per retailer without architectural change.
- **NFR-S3:** Vector database: shared Qdrant cluster (AWS VPC per region) for Free through Business tiers. Automated migration to dedicated Qdrant cluster triggered when a single tenant reaches 50,000 SKUs. Migration must be zero-downtime.
- **NFR-S4:** Qdrant sharding: category-aware routing (not random hash). Each query routes to the relevant category shard. Shard size: 10–30M vectors per shard per production standard.
- **NFR-S5:** Cross-retailer behavioral intelligence pool is partitioned by region — India/Mumbai pool completely separate from Gulf/Dubai pool.

### NFR-HA: High Availability & Reliability

- **NFR-HA1:** Uptime SLA: 99.95% for Starter, Growth, Business. 99.99% for Enterprise.
- **NFR-HA2:** RTO: ≤4 hours full write recovery after total regional failure. RPO: ≤15 minutes data loss.
- **NFR-HA3:** Catalog change events: Shopify webhooks reflect in search results within ≤5 minutes. Price and stock status: ≤2 minutes. Stock changes: ≤30 seconds (highest priority, never batched).
- **NFR-HA4 (Contingency):** In the event of total regional Qdrant cluster failure, S3-backed catalog snapshot (updated every 15 minutes) enables read-only fallback search within 10 minutes of failure detection.
- **NFR-HA5:** Canary deployment gates: p95 latency regression >15% or error rate >0.5% triggers automatic rollback within ≤1 hour.

### NFR-SEC: Security

*(NFR-SEC1 through NFR-SEC6 as previously defined — retained unchanged)*

### NFR-C: Compliance & Data Governance

*(NFR-C1 through NFR-C6 as previously defined — retained unchanged)*

### NFR-I: Integration & Interoperability

*(NFR-I1 through NFR-I7 as previously defined — retained unchanged)*

### NFR-OB: Observability & Operability

*(NFR-OB1 through NFR-OB5 as previously defined — retained unchanged)*

### NFR-DX: Developer & Retailer Experience

*(NFR-DX1 through NFR-DX4 as previously defined — retained unchanged)*

### NFR-Search: Search-Specific

- **NFR-Search1:** Normalisation consistency: any three surface-form variants of the same attribute value must produce identical query parse output (enforced as CI gate test).
- **NFR-Search2:** Catalog brain delta rebuild time: price histograms ≤1 minute of delta push, semantic clusters ≤weekly rebuild, attribute registry ≤1 hour of schema change.
- **NFR-Search3:** Zero-result rate: ≤8% baseline quality gate. Below this threshold no innovation layer (copilot proactive, cross-retailer intelligence) is surfaced to retailers.
- **NFR-Search4:** Embedding version control: all index builds are version-tagged. Previous version retained for 30 days. Automatic rollback if recall regression >5% detected in canary.
- **NFR-Search5:** Catalog coverage audit: monthly automated check — random sample of products tested against their natural query; products not appearing in top-50 candidates are flagged for re-embedding or re-normalisation.

---

## 12. Technical Architecture

### Microservices — Bounded Contexts

| Service | Core Responsibility | Scaling Profile |
|---|---|---|
| Search Service | Query processing, Qdrant, embedding, ranking, SSE streaming | Highest traffic (1000x others) |
| Onboarding Service | Shopify webhook, CSV ingestion, Catalog Brain pipeline orchestration | Bursty, event-driven |
| Copilot Service | LLM routing via LiteLLM, rule management, auto-config engine | Low-frequency, LLM-heavy |
| Analytics Service | Event aggregation, dashboard queries, digest generation | Batch-heavy |
| Identity Service | Auth, RBAC, API keys, audit log | Consistent, low-latency critical path |
| Notification Service | Email digest, WhatsApp Business API, activation drip | Async, scheduled |

### Full Tech Stack

| Layer | Technology | Notes |
|---|---|---|
| Monorepo | Turborepo + pnpm | Incremental builds, shared packages |
| Backend | NestJS v11 | Search Service uses Fastify adapter for throughput |
| Search HTTP adapter | Fastify | NestJS platform-fastify — highest-traffic service |
| All other HTTP | Express (NestJS default) | — |
| Admin dashboard | Next.js v16 + Tailwind CSS v4 | SSR, App Router |
| Widget | Preact + Vite | ≤15KB gzipped, Shadow DOM |
| Language | TypeScript strict mode | Shared tsconfig.base.json |
| Vector DB | Qdrant (self-hosted, AWS VPC per region) | ACORN filtered HNSW, native sparse vectors |
| Embedding (MVP) | OpenAI text-embedding-3-small | 1536-dim, $0.02/1M tokens |
| Embedding (Growth) | BGE-M3 self-hosted on A10 GPU | Dense + sparse + ColBERT in one pass |
| Reranker | BGE Reranker v2-M3 | Cross-encoder, GPU, top-50 only |
| Visual embedding | CLIP ViT-L/14 → FashionCLIP (fashion) | Growth phase |
| LLM routing | LiteLLM abstraction (OpenAI + Anthropic) | Provider-agnostic from day 1 |
| Operational DB | PostgreSQL per region, RLS multi-tenancy | JSONB for flexible schemas |
| Cache | Redis Cluster | Session store, embedding cache, catalog intelligence structures |
| Message queue | RabbitMQ (self-hosted) | Async jobs: Shopify sync, CSV, digest batch |
| Event streaming | Redis Streams | Behavioral events; Kafka-ready schema from day 1 |
| Auth | AWS Cognito (SMB) → SAML 2.0 (Enterprise) | JWT cached 5-min TTL, in-process validation |
| CDN | CloudFront per region | Versioned URLs, 24h TTL |
| DNS routing | AWS Route 53 geo-routing | Primary routing mechanism per region |
| Testing (unit) | Jest per service | — |
| Testing (E2E) | Playwright in packages/e2e | — |
| Observability | OpenTelemetry distributed tracing | Spans full request path |

### Monorepo Structure

```
karthik-project/
├── apps/
│   ├── search-service/        # NestJS + Fastify (highest traffic)
│   │   ├── catalog-brain/     # World 1: attribute registry, normalisation, clustering
│   │   ├── query-pipeline/    # World 2: query understanding, execution planning
│   │   ├── retrieval/         # Qdrant hybrid search, ACORN, RRF
│   │   ├── ranking/           # Cross-encoder, business rules, LTR
│   │   └── feedback/          # Click logging, LTR training data assembly
│   ├── onboarding-service/    # Shopify, CSV, catalog brain orchestration
│   ├── copilot-service/       # LiteLLM proxy, rule management
│   ├── analytics-service/     # Event aggregation, digest
│   ├── identity-service/      # Auth, RBAC, API keys
│   ├── notification-service/  # Email, WhatsApp
│   ├── admin/                 # Next.js v16
│   └── widget/                # Preact + Vite (≤15KB)
├── packages/
│   ├── typescript-config/
│   ├── eslint-config/
│   ├── ui/                    # Shared component library
│   ├── types/                 # Shared TypeScript contracts
│   ├── auth-middleware/       # In-process JWT validation (zero network hop)
│   └── e2e/                   # Playwright tests
├── infra/                     # AWS CDK / Terraform
└── turbo.json
```

### Inter-Service Communication

| Service | Transport | Reason |
|---|---|---|
| Search Service | HTTP (ALB) | Latency-critical, sync, SSE streaming |
| Copilot Service | HTTP (ALB) | LLM streaming via SSE |
| Identity Service | HTTP (ALB) | Login/RBAC/API key ops (not on hot path) |
| Onboarding Service | AMQP (RabbitMQ) | Bursty webhooks, async job processing |
| Analytics Service | Redis Streams | High-volume behavioral events |
| Notification Service | AMQP (RabbitMQ) | Async email/WhatsApp dispatch |

**Auth pattern:** `packages/auth-middleware` — JWT validation runs in-process in each service. Zero network hop on search critical path (saves 20–40ms per request vs Identity Service HTTP call).

### External Dependencies

| Integration | Direction | Purpose |
|---|---|---|
| Sarvam AI | Outbound | Voice ASR/TTS, India; Google Cloud Speech fallback |
| OpenAI + Anthropic (LiteLLM) | Outbound | LLM inference; PII stripped at gateway |
| Shopify Webhook API | Inbound | Catalog sync, real-time inventory |
| SendGrid / AWS SES | Outbound | Weekly digest, activation drip |
| Route 53 | Infrastructure | DNS geo-routing per region |
| WhatsApp Business API | Outbound | Weekly digest, interactive copilot (Growth) |

---

## 13. UX Design Specification

### Executive UX Summary

**Core UX promise:** "No tech team needed. Ever." (SMB) / "Your merchandising team moves 5x faster." (Enterprise)

**Two interdependent core loops:**

**Retailer Loop — Insight → Action → Proof:**
Analytics surface insight → copilot makes acting effortless → attribution dashboard closes loop with proof. Product earns trust one closed loop at a time.

**Consumer Loop — Intent → Match → Discovery:**
Express intent (voice, text, Arabic) → receive right product immediately → discover something unexpected (cross-sell). Every design decision in the widget serves this moment never failing.

### Target Users

**Retailer-side (B2B):**

| Persona | Who | Primary UX Surface |
|---|---|---|
| Sunita | SMB owner, non-technical, WhatsApp-first | Copilot-first dashboard |
| Ravi | Merchandising manager, catalog-focused | Dashboard-first + copilot drawer |
| Rohan | Enterprise digital director, analyst team | Dashboard-first, copilot as co-pilot |
| Arjun | Developer integrator | API settings |

**Consumer-side (B2C):**

| Persona | Who | Primary UX Surface |
|---|---|---|
| Priya | Indian consumer, Hinglish, mobile 3G/4G | Voice + text widget |
| Fatima | Middle East consumer, Arabic-first, RTL | Arabic chat widget |

### Role-Based Interface Defaults

| Role | Default Landing | Copilot Placement |
|---|---|---|
| Owner (Sunita) | Copilot-first + dashboard panel | Centre-screen, prominent |
| Merchandising Manager (Ravi) | Dashboard-first + copilot drawer | Right-rail |
| Read-Only | Dashboard only | Hidden |
| Developer (Arjun) | API settings | Not present |
| Platform Admin | Health matrix | Not present |
| Enterprise (Rohan) | Dashboard-first | Co-pilot mode — proposal-based |

### Critical Success Moments

| Moment | What Must Happen |
|---|---|
| **The 2-minute preview** | Retailer's own product appears in search before full sync. Full-screen ceremony. *"Your store is now searchable."* This is the sell. |
| **First voice query** | Hinglish understood, results appear in <300ms warm. Voice echo shows what was heard. Zero blank results. |
| **First Arabic search** | RTL renders instantly, results culturally appropriate, cross-sell label in Arabic. |
| **First copilot action** | Command understood, impact preview shown, change applied, confirmation in plain language. Reversible in one command. |
| **First attributed sale** | Dashboard shows query → product → revenue with ceremony. Shareable. |
| **First digest action** | Clicks WhatsApp insight link → lands authenticated in dashboard with copilot pre-loaded. Acts without logging in. |

### Critical UX Patterns

| Pattern | Trigger | Behaviour |
|---|---|---|
| Voice query echo | After every voice search | Display *"You searched for: [query]"* — tappable to correct |
| Copilot impact preview | Before any destructive rule | Rule / Affected SKUs / Duration / Undo path |
| Closest-match disclosure | Zero-result or relaxed result | Transparent label; constraint satisfaction shown |
| Magic-link re-entry | Every digest/drip touchpoint | Opens dashboard authenticated, pre-navigated |
| Threshold progress UI | <100 SKUs or <200 searches/week | Visual progress toward unlock with accelerator actions |
| Widget isolation | All embedded consumer contexts | Shadow DOM, Arabic font bundled, RTL pre-applied |

### UX Principles

| Principle | Expression |
|---|---|
| Invitation over utility | *"Ask your store"* not *"Search"* |
| Ceremony over progress | The 2-minute moment deserves choreography |
| Action over reporting | Every insight has a next-action tap |
| Copilot as entry point | Onboarding, config, and recovery all route through copilot |
| Eliminate empty states | Demo data means retailers never face a blank screen |
| Value before commitment | Show the ROI leak before asking for signup |
| Automation is invisible, control is visible | Platform does things automatically, always tells retailer and lets them undo |

### Make-or-Break User Flows

1. Shopify OAuth → catalog sync → widget embed → preview search (≤10 min end-to-end)
2. Consumer voice search → result → cross-sell → add to cart (≤4 taps, ≤300ms)
3. Digest insight → magic link → copilot action → confirmation (zero login friction)
4. Copilot destructive command → impact preview → confirm/cancel → undo if needed
5. Natural language query → catalog brain attribute lookup → ACORN hybrid retrieval → result (no blank page, ever)
6. Retailer opens Impact view → sees revenue recovered, Before vs After, demand signals → taps "Fix now" on zero-result gap → Copilot pre-filled → one command → applied → changelog entry created *(new — added 2026-04-05)*
7. Developer opens Debug & Trace → enters query → traces 7 pipeline stages → sees reranking anomaly → "Fix with Copilot" → issue resolved without a support ticket *(new — added 2026-04-05)*

---

## 14. Dashboard UI Screens & Prototype

*Added 2026-04-05. Reference implementation: `poc/nexora-full-prototype.html` (single-file HTML prototype, no backend).*

### 14.1 Onboarding Wizard

**Flow:** Login → Step 1 (Workspace) → Step 2 (Connect Data) → Step 3 (Enable Features) → Step 4 (2-minute Ceremony) → Dashboard

**Step 1 — Workspace**
- Fields: Store name, Industry (6 options), Primary region, Language
- Optional: website URL
- Pre-populated example: "LG Electronics India / Electronics & Appliances / India / English"

**Step 2 — Connect Data**
- 4 selectable source cards: Shopify OAuth / CSV upload / URL crawl / REST API
- Only selected source's sub-panel is visible
- Import triggers animated progress bar + streaming log lines (schema detection → attribute mapping → index build)
- Completion summary: products indexed, attributes discovered, data quality score

**Step 3 — Enable Features**
- 8 toggle cards (all on by default except Personalisation which needs data)
- Copilot tip: "Turn everything on — Copilot will suggest optimisations once queries arrive"
- Features: Semantic Search, Typeahead/Autocomplete, Faceted Filtering, Voice Search, AI Recommendations, Synonym Auto-detection, Zero-result Fallback, Personalisation

**Step 4 — Ceremony**
- Full-screen: "Your store is now searchable"
- Health score ring (0–100)
- Live search preview: retailer types a query, sees 3 real results from their catalog
- CTA: "Open Dashboard →"

---

### 14.2 Dashboard (main landing)

**Top bar:** Workspace name · "Evaluation mode" badge · "Go live →" button · User avatar

**Sidebar navigation (in order):**
Overview: Dashboard
Search: Search & Discovery · Features · AI Copilot
Data & Insights: Data Sources · Analytics · **Impact** · Debug & Trace
Platform: API & Embed · Team & Roles · Settings

**Dashboard content:**
- 4 KPI cards: Searches today, Click-through rate, AI-assisted conversions, Revenue influenced
- Live agent activity feed (intent classified, recommendation surfaced, inventory alert, zero-result gap, synonym auto-detected)
- Top search intents bar chart
- Copilot suggestion card with "Review in Copilot →" button
- Recent copilot changes mini-feed (last 3 actions + CTR delta)

---

### 14.3 Search & Discovery

- Search bar with typeahead dropdown (suggestions appear after 2 chars; trending queries highlighted)
- Intent tags strip below search bar (category, sub-category, constraints, AI intent label)
- "Test in Debug →" link top-right
- Left: facet sidebar (auto-generated from catalog attributes — capacity, price range, features for appliances)
- Right: product grid (3 columns) — each card shows emoji thumbnail, badge (Best value/Popular/Smart), name, price, match %

---

### 14.4 Analytics

**Section A — Traffic**
- Search volume bar chart (Mon–Sun, total + WoW delta)
- Traffic by source horizontal bars: JS Widget / REST API / Dashboard Test (% + absolute)
- 3 quality metrics inline: Zero-result rate, Avg click position, Query accuracy

**Section B — Conversion funnel**
- 4-stage funnel: Search → Click result → Add to cart → Purchased (absolute counts + width-proportional bars)

**Section C — Trending queries table**
- Columns: Query, Volume, Trend (↑/→/⚠ zero-result), Action (Boost → pre-fills Copilot / Fix → routes to Copilot for zero-result)

**Section D — LLM Token Usage**
- Total tokens / tier limit with progress bar
- 4 breakdown bars: Query parsing (42%), Reranking (31%), Copilot (18%), Recommendations (9%)
- Paid equivalent cost (shown as "Free during evaluation")
- Avg tokens per query, days remaining in cycle

**Section E — Change Impact table**
- Columns: Change description, Date, SKUs affected, CTR delta, Status

---

### 14.5 AI Copilot

**Layout:** 2-column: chat panel (left, wider) + active state panel (right)

**Chat panel:**
- 3 suggested prompts shown when input is empty (disappear after first message)
- Slash `/` keyboard hint in placeholder
- AI avatar + bubble per message
- GPT-4o badge in header
- "↑" send button

**Right panel:**
- Active adjustments (boost multipliers, sensitivity settings)
- Suggested actions with one-click "Apply" buttons
- Recommendation reasoning breakdown (purchase history / search context / seasonal signals %)

**Impact preview card:** Shown by AI before any destructive action — Rule stated plainly / SKUs affected (red if >50) / Duration / Undo instruction

---

### 14.6 Data Sources

- 6 source cards in 3-col grid: Shopify (connected), Google Merchant (connected), SAP ERP (indexing — with progress bar), BigQuery (idle), CSV/Excel (idle), REST API/Webhook (idle)
- Connected cards show: last sync time, product count, quick action buttons (Sync now / View feed / Settings)
- Pending card shows progress bar + %
- Idle cards show "+ Connect / + Upload / + Configure" button
- Ingestion health bar (5 metrics): Products indexed, Index freshness, Fields mapped %, Data quality score, Active sources

---

### 14.7 Features Management

**Feature cards (8 in a list):**
- Each card: icon, name, description, on/off toggle (border turns green when on)
- Features with configurable params: "Configure" button opens inline panel showing editable key-value rows
- All cards: "Ask Copilot" button → pre-fills copilot with tuning prompt

**Feature flags section (A/B testing):**
- 3 beta/alpha features with badge labels and separate toggle
- Clear "Experimental" section header

**Features list:** Semantic Search · Typeahead/Autocomplete (config: max suggestions, min chars, debounce) · Faceted Filtering (config: max facets, price ranges) · Voice Search · AI Recommendations (config: cross-sell limit, min similarity, exclude out-of-stock) · Synonym Auto-detection · Zero-result Fallback · Personalisation

---

### 14.8 Impact View *(key value-demonstration screen)*

**Design intent:** Answer the retailer's question "What did I actually gain?" before they ask it. Every number is attributable and explainable.

**Hero banner (green gradient):**
- "₹X recovered" as headline (platform-attributed revenue, current billing period)
- 3 sub-tiles: zero-result sessions saved · intent-matched conversions · cross-sell revenue

**Before vs After panel (2-col):**
- Left (red border): Old keyword search — 0 results, session abandoned, tags: "Intent not understood / No fallback / Session abandoned"
- Right (green border): Nexora semantic — matching products with intent tags + match scores, tags: "Intent understood / Semantic match / Conversion possible"
- Same query shown in both panels

**Nexora vs Basic Search benchmarks:**
- 4 metrics with dual overlapping bars (red = before, green = now) + delta %:
  - Zero-result rate: 31% → 4.2% (↓86%)
  - Search→purchase: 8.2% → 18.7% (↑128%)
  - CTR: 21% → 34.2% (↑63%)
  - Intent accuracy: 41% → 96% (↑134%)

**Intelligence unlocked (4 cards):**
- 24 synonym pairs auto-detected (+144 sessions improved)
- 7 demand gaps identified (₹8.3L opportunity)
- 3 cross-sell patterns surfaced (2.1× basket lift)
- 12 intent clusters mapped (auto, zero config)

**Demand signals table:**
- Columns: What customers searched, Times this week, You had results?, ₹ potential, Action
- Zero-result rows: red "No — 0 results" + "Fix now" → Copilot pre-filled
- Handled rows: green "Yes" + "Handled ✓" pill
- Partial rows: amber "Partial" + "Create bundle" → Copilot pre-filled

**ROI projection footer (green tint):**
- Annualised impact (₹), ROI multiple vs platform cost, onboarding time (10 min), developers needed (0)
- "Share this report →" button

---

### 14.9 Debug & Trace

**Two tabs: Design-time | Runtime**

**Design-time:**
- Query input + "Run trace" button + "Fix with Copilot" button (pre-fills copilot with explain-poor-results prompt)
- After run: success banner (result count + total latency) + "View results →"
- 7 pipeline stages as collapsible cards, animated in sequentially (280ms each):

| # | Stage | Key output shown |
|---|---|---|
| 1 | Tokenization | Token array, language |
| 2 | Intent Classification | Category path, brand, constraints (hard/soft/preference), model + token count |
| 3 | Embedding | Model, dimensions, sample vector |
| 4 | Hybrid Retrieval | BM25 top-1 + score, vector top-1 + cosine, blend alpha, candidate count |
| 5 | Constraint Filter | Filters applied, products dropped, remaining |
| 6 | Reranking | Model, position changes, active copilot rules applied |
| 7 | Result Assembly | Final count, cross-sell appended, total latency |

Each stage: collapsible, shows latency ms + status dot (green/amber/red)

**Runtime:**
- Live log table (timestamp, query, latency, result count, zero-result Y/N, session ID)
- Click row → expands inline trace (same 7-stage format)
- Time filters: 1h / 24h / 7d
- Zero-result rows visually red
- Export button

---

### 14.10 API & Embed

**API Keys section:**
- Table: key name, type badge (R / R+W), created date, last used, Reveal + Revoke buttons
- "+ Create new key" opens inline form (name + type select + Generate button)
- Keys displayed masked; Reveal shows full key for 30s, logs the event

**Widget Embed section:**
- Language tabs: JS Widget / React Component / REST API
- Dark code block with syntax highlighting + "Copy" button (confirms with "Copied!")
- JS: `<script src="…" data-retailer-id="…">` embed
- React: `<NexoraSearch retailerId="…" />` component
- REST: `POST /v1/search` with JSON body

**Docs & Usage section:**
- 3 metric cards: API calls today, P95 latency, Error rate
- 3 doc links: API Reference, Quickstart guide, Postman collection

---

### 14.11 Team & Roles

**Members table:**
- Columns: Member (avatar + name), Email, Role (color-coded pill), Last active, Status (Active/Away)
- "+ Invite member" opens inline form (email + role select + Send invite)

**Pending invites section:** Email, role, sent date, Resend button

**Role permissions grid (2×2):**

| Role | Access |
|---|---|
| Owner | Full — billing, team, all settings, copilot, analytics, API keys |
| Manager | Catalog + Copilot + Analytics + Features (no billing/team) |
| Analyst | Read-only Analytics + Dashboard. No copilot or data write |
| Developer | API keys + Embed code + Debug & Trace. No dashboard |

---

### 14.12 Settings + Changelog

**Workspace tab:**
- Editable: store name, industry, region, language, timezone + Save button
- Danger zone (Owner only): Reset index, Delete workspace — both require confirmation modal

**Changelog tab:**
- Info banner: "All copilot changes are reversible within 30 days"
- Table: Date, By (Copilot / user name pill), Action description, Scope, Status, Undo/View button
- Undo button flips status to "Reverted" and disables

**Notifications tab:**
- Weekly digest email (on by default)
- Zero-result alert email (on by default)
- WhatsApp digest — India, opt-in (off by default)
- Inventory gap alerts (on by default)
- Copilot proactive suggestions (on by default)

---

### Design System (binding for implementation)

| Token | Value |
|---|---|
| Primary green | `#1D9E75` |
| Primary light | `#E1F5EE` |
| Primary dark | `#0F6E56` |
| Amber | `#EF9F27` |
| Blue | `#378ADD` |
| Red | `#E05454` |
| Background | `#F8F8F6` |
| Card | `#ffffff` |
| Sidebar | `#F2F1EE` |
| Border | `rgba(0,0,0,0.08)` |
| Body font | DM Sans |
| Display/numbers font | Syne |
| Mono (code/debug) | JetBrains Mono |
| Border radius card | 14px |
| Border radius element | 10px |

**Reference file:** `poc/nexora-full-prototype.html` — single self-contained file, open in browser, no build step required.

---

*Document version: 1.1 — Updated 2026-04-05*
*v1.0 supersedes: prd.md, architecture.md, ux-design-specification.md, plan.md, plan-expanded.md*
*v1.1 adds: Section 14 (UI Screens), FR-OB/FEAT/IMP/DBG/API/SET series, Impact View, Debug & Trace, onboarding wizard, enhanced analytics, updated MVP scope*
*Source inputs: All BMAD planning artifacts + Search Engine deep design + UI prototype session (2026-04-05)*
