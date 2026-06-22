# Nexora - Complete Feature Extraction from UI Prototypes

**Source Files:**
- [poc/frontend/nexora-full-prototype.html](../../poc/frontend/nexora-full-prototype.html) (2,033 lines)
- [poc/frontend/ui.html](../../poc/frontend/ui.html)

**Extraction Date:** June 11, 2026

---

## Design System Tokens

### Colors
```css
/* Primary Palette (Dashboard) */
--t: #1D9E75;    /* Teal - primary brand color */
--td: #177d5d;   /* Teal dark */
--tl: #e8f8f3;   /* Teal light (backgrounds) */
--t2: #bce5d7;   /* Teal subtle border */

--a: #EF9F27;    /* Amber - warning/attention */
--ad: #d18a1f;   /* Amber dark */
--al: #fef3e6;   /* Amber light */

--b: #378ADD;    /* Blue - info/links */
--bd: #2970bb;   /* Blue dark */
--bl: #e6f2ff;   /* Blue light */

--r: #E05454;    /* Red - danger/errors */

--g: #1a8a3c;    /* Green - success */
--gold: #e6a817; /* Gold - ratings */

/* Neutrals */
--bg: #fafbfc;   /* Background */
--border: #e7ebee; /* Borders */
--muted: #6b7785; /* Secondary text */
--hint: #9ca4ae;  /* Tertiary text */
```

### Typography
```css
--display: "Syne", system-ui;        /* Headings, display text */
--body: "DM Sans", sans-serif;       /* Body, UI text */
--mono: "JetBrains Mono", monospace; /* Code, technical */

/* Inter for widget */
font-family: Inter, system-ui;
```

### Spacing & Layout
```css
--radius: 10px;
--radius-lg: 14px;
--sidebar-w: 200px;
--topbar-h: 56px;
```

### Responsive Breakpoints
- Desktop: 960px+
- Tablet: 768px - 960px
- Mobile: <768px

---

## Feature Catalog (All 70+ Features)

### F1: Authentication & Authorization

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F1.1 | Google OAuth Login | Login screen, button with Google logo | Click → Google OAuth → Redirect → JWT | OAuth integration, JWT generation |
| F1.2 | Email/Password Login | Login screen, form fields | Enter credentials → Submit → Dashboard | User table, bcrypt, JWT |
| F1.3 | Signup | Login screen, "Create account" link | Email → Password → Store name → Onboard | User creation, email verification |
| F1.4 | Trust Badges | Login screen, 3 badges below form | Display only | Static content |
| F1.5 | Session Management | Global (every page) | JWT refresh, logout | JWT expiry, refresh tokens |
| F1.6 | "Remember Me" | Login form checkbox | Persist session 30 days | Extended JWT TTL |

### F2: Onboarding Wizard (4 Steps)

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F2.1 | Progress Indicator | Top of onboard screen, 4 circles | Auto-update as steps complete | State tracking: signup → workspace → data → features → ready |
| F2.2 | Step 1: Workspace Form | Onboard panel 1 | Store name, industry dropdown, region/language selectors → Next | Tenant creation, validation |
| F2.3 | Step 2: Shopify Card | Onboard panel 2, card with Shopify logo | Click "Connect Shopify" → OAuth → Webhook setup | Shopify OAuth, product sync job |
| F2.4 | Step 2: CSV Upload | Onboard panel 2, drag-drop zone | Drag CSV → Upload → Progress bar → Preview | File upload, CSV parser, PII scanner |
| F2.5 | Step 2: URL Crawl | Onboard panel 2, input + "Crawl" button | Enter URL → Crawl → Extract products | Web scraper, product extraction |
| F2.6 | Step 2: REST API Config | Onboard panel 2, API endpoint form | Enter endpoint + auth → Test → Sync | Generic REST connector |
| F2.7 | Ingestion Progress | Onboard panel 2, log panel | Live log stream, progress bar 0-100% | Chunked indexing, real-time updates via SSE |
| F2.8 | Step 3: Feature Toggles | Onboard panel 3, 8 toggle cards | Toggle switches → Enable/disable features | Feature flags table |
| F2.9 | Feature Config Panels | Onboard panel 3, expandable sections | Click "Configure" → Adjust settings | Per-feature config storage |
| F2.10 | Step 4: Ceremony Screen | Onboard panel 4, health score + preview | Health score 91/100, live search test, "Open Dashboard" CTA | Catalog health analysis, partial index query |

### F3: App Shell & Navigation

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F3.1 | Sidebar Navigation | Left side, 15 nav items | Click item → View switches | React Router / Next.js navigation |
| F3.2 | Topbar | Top, workspace name + "Evaluation Mode" badge | Show tenant name, status badge, "Go Live" button | Tenant state query |
| F3.3 | "Go Live" Button | Topbar, right side | Click → Modal → Confirm → Switch to production mode | Tenant status update: trial → active |
| F3.4 | User Avatar Menu | Topbar, top-right | Click → Dropdown (Settings, Team, Logout) | Auth state |
| F3.5 | Workspace Switcher | Topbar dropdown (multi-tenant users) | Click workspace name → Switch tenant | Team member multi-tenant access |
| F3.6 | View Transitions | Main content area | Smooth fade between views | Frontend state management |

### F4: Dashboard View

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F4.1 | KPI Cards (4x) | Dashboard top, grid | Display: Searches, Sessions, CTR, Revenue with delta | Analytics aggregation |
| F4.2 | Live Agent Feed | Dashboard, left column | Real-time search events, animated stream | WebSocket or SSE |
| F4.3 | Top Search Intents | Dashboard, right column | Top 5 queries with count + trend arrows | Top queries aggregation |
| F4.4 | Copilot Suggestions | Dashboard bottom, 3 cards | AI-generated insights with "Apply" buttons | LLM-generated suggestions |
| F4.5 | "Ask Copilot" Quick Action | Dashboard, floating button | Click → Switch to Copilot view | Navigation |

### F5: Search View (Test Interface)

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F5.1 | Search Bar | Search view top, input with icon | Type query → Submit → Results update | Search API integration |
| F5.2 | Typeahead Dropdown | Search bar, appears on typing | Type 2+ chars → Show suggestions → Click to select | Prefix matching API |
| F5.3 | Faceted Filters | Search view left, collapsible sections | Click filter option → Results re-fetch | Qdrant payload filtering |
| F5.4 | Active Filters Pills | Below search bar | Show applied filters, "X" to remove | Frontend filter state |
| F5.5 | Product Cards Grid | Search view main, 3-column grid | Display image, category, title, price, rating, relevance score | Search results rendering |
| F5.6 | Relevance Score Indicator | Product card, top-right corner | Visual bar showing match score | Qdrant similarity score |
| F5.7 | "Add to Test Cart" Button | Product card, bottom | Click → Add to test cart (not real cart) | Frontend cart state |
| F5.8 | Zero-Result Fallback Message | Search view, when results = 0 | "No exact matches. Here are alternatives..." | Fallback recommendation API |

### F6: Analytics View

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F6.1 | Traffic Chart | Analytics top, line chart | 7-day/30-day/custom period selector → Chart updates | Time-series aggregation |
| F6.2 | Period Selector | Analytics top-right, tabs | Click: 7d, 30d, Custom | Query parameter |
| F6.3 | Conversion Funnel | Analytics, funnel viz | Display: Search → Click → Purchase with drop-offs | Funnel calculation |
| F6.4 | LLM Token Usage | Analytics, area chart | Show token consumption over time | Token tracking per request |
| F6.5 | Cost Estimate | Analytics, below token chart | "~$12.40 this month" | Token count × cost per 1K |
| F6.6 | Top Queries Table | Analytics, sortable table | Columns: Query, Count, CTR, Conv Rate | Top queries with joins |
| F6.7 | Zero-Result Queries | Analytics, table with red highlights | Query, Count, "Fix" button → Opens Copilot | Zero-result detection |
| F6.8 | Trending Products | Analytics, list with arrows | Product name, search count, trend direction (↑↓) | Product search frequency |
| F6.9 | Export Analytics | Analytics top, "Export" button | Click → Download CSV | CSV generation |

### F7: Copilot Interface

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F7.1 | Chat Input | Copilot bottom, text area | Type message → Send → AI streams response | LLM chat API |
| F7.2 | Suggested Prompts | Copilot below input, 3 chips | Click chip → Auto-fill input | Curated prompts |
| F7.3 | Chat History | Copilot main, scrollable | Display user messages + AI responses | Conversation persistence |
| F7.4 | AI Avatar | Copilot, each AI message | Animated Nexora logo | Frontend animation |
| F7.5 | Impact Preview Card | Copilot, before applying rule | Show: "89 SKUs affected, ~2-4% CTR lift" | Rule simulation engine |
| F7.6 | "Apply" Button | Impact preview card | Click → Apply rule → Show confirmation | Rule creation API |
| F7.7 | Active Adjustments List | Copilot right panel | Show applied rules with "Undo" buttons | Rule state management |
| F7.8 | Rule Duration Selector | Apply rule modal | 1 day, 1 week, 1 month, Permanent | Rule scheduling |
| F7.9 | Copilot Reasoning | Copilot, expandable section | "Why I suggested this..." with data citations | LLM explainability |
| F7.10 | Undo Rule | Active adjustments, "Undo" button | Click → Confirm → Revert rule | Rule deletion API |

**Copilot Intents (from prototype + PRD):**
1. Add/remove synonym
2. Boost/demote product by SKU
3. Boost/demote category
4. Set cultural mapping (e.g., "calm colors" = taupe, dusty rose for Arabic)
5. Pin product to query
6. Exclude product from results
7. Handle zero-result gap (suggest alternatives)
8. Create bundle recommendation
9. Analyze opportunity (conversions, demand gaps)
10. Suppress discontinued SKUs

### F8: Data Sources View

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F8.1 | Shopify Connection Card | Sources view, grid | Show: Status, last sync time, products synced | Shopify connection state |
| F8.2 | "Sync Now" Button | Shopify card | Click → Trigger manual sync → Show progress | Shopify sync job queue |
| F8.3 | Shopify Health Check | Shopify card, status dot | Green = healthy, Red = webhook failed | Webhook health check |
| F8.4 | Google Merchant Card | Sources view, grid | "Connect" button → OAuth flow | Google Merchant API |
| F8.5 | SAP ERP Card | Sources view, grid | Config form (credentials, endpoint) | SAP connector |
| F8.6 | BigQuery Card | Sources view, grid | Config form (project ID, dataset) | BigQuery client |
| F8.7 | CSV Upload History | Sources view, table | List of uploaded files with status, date | Upload tracking table |
| F8.8 | REST API Connection | Sources view, card | Endpoint, auth method, last activity | API usage logging |

### F9: Features Management

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F9.1 | Feature Toggle Cards | Features view, 8 cards | Toggle switch → Enable/disable | Feature flags table |
| F9.2 | Feature Config Panels | Features view, expandable | Click "Configure" → Adjust settings (e.g., max suggestions: 6) | Feature-specific config |
| F9.3 | "Ask Copilot" Button | Each feature card | Click → Open Copilot with pre-filled query | Navigation + context |
| F9.4 | A/B Test Toggle | Features view, special flag | Enable A/B test → Traffic split slider | A/B testing framework |
| F9.5 | Feature Usage Metrics | Features view, below toggle | "Used in 1,247 searches this week" | Usage tracking |

**8 Features from prototype:**
1. **Semantic Search** — Natural language intent understanding
2. **Typeahead / Autocomplete** — Query suggestions as user types
3. **Faceted Filtering** — Auto-generated filters (price, brand, etc.)
4. **Voice Search (Hinglish)** — Sarvam AI-powered, understands regional languages
5. **AI Recommendations** — Cross-sell/upsell based on context
6. **Synonym Auto-detection** — Detects fridge=refrigerator from zero-result patterns
7. **Zero-result Fallback** — Always returns closest alternatives
8. **Personalisation** — Adapts to session history (requires ≥100 sessions)

### F10: Impact & Attribution View

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F10.1 | Revenue Hero Card | Impact top, large card | Display: ₹2.34L revenue recovered, 22× ROI | Revenue attribution calculation |
| F10.2 | Before/After Comparison | Impact, 3 metrics | Search sessions, CTR, Intent accuracy with % change | A/B test results |
| F10.3 | Intelligence Unlocked | Impact, 4 cards | Synonym pairs, demand gaps, cross-sell patterns, intent clusters | Catalog brain insights |
| F10.4 | Demand Signals Table | Impact, bottom | Queries customers typed, potential value, action buttons | Zero-result query tracking |
| F10.5 | ROI Projection | Impact bottom, teal banner | Projected annual impact, time to onboard, developers needed | Annualized revenue calculation |
| F10.6 | "Share Report" Button | Impact, bottom-right | Click → Generate PDF → Email | PDF generation |

### F11: Debug & Trace View

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F11.1 | Trace Tabs | Debug top, 2 tabs | Switch: Design-time trace, Runtime log | Tab state |
| F11.2 | Query Input + "Run Trace" | Design-time tab | Enter query → Click "Run trace" → See pipeline stages | Full pipeline instrumentation |
| F11.3 | Expandable Trace Stages | Design-time tab, accordion | Click stage → Show: Latency, input/output, model used | Detailed request logging |
| F11.4 | 7-Stage Pipeline Trace | Design-time result | Tokenization, Intent, Embedding, Retrieval, Filter, Rerank, Assembly | Full trace with metrics |
| F11.5 | Runtime Log Table | Runtime tab, live table | Timestamp, query, latency, results, zero-result flag, session | Real-time log streaming |
| F11.6 | Expandable Log Row | Runtime table | Click row → Show: Intent, embedding model, BM25/vector scores | Contextual details |
| F11.7 | Time Filter | Runtime tab, buttons | 1h, 24h, 7d → Filter logs | Query parameter |
| F11.8 | "Export" Button | Runtime tab | Download logs as CSV | CSV generation |
| F11.9 | Live Indicator | Runtime tab, green dot | "Live" — auto-updates every 5s | SSE or WebSocket |

### F12: API & Embed View

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F12.1 | API Keys Table | API view top | List keys: Name, key (redacted), created date, last used | API keys table |
| F12.2 | "Create New Key" Button | API view, top-right | Click → Form (name, type) → Generate → Copy key | Key generation (UUID + hash) |
| F12.3 | "Reveal" Button | API key row | Click → Show full key (one-time) | Key retrieval |
| F12.4 | "Revoke" Button | API key row | Click → Confirm → Delete key | Soft delete key |
| F12.5 | Widget Embed Code | API view, code block | Display `<script>` tag with tenant API key | Template substitution |
| F12.6 | Language Tabs | Embed section, 3 tabs | JS Widget, React, REST API → Show code | Frontend tabs |
| F12.7 | "Copy" Button | Code block, top-right | Click → Copy to clipboard → Toast "Copied!" | Frontend clipboard API |
| F12.8 | API Usage Metrics | API view bottom, 3 cards | API calls today, P95 latency, error rate | API analytics |
| F12.9 | Docs Links | API view bottom, 3 cards | API Reference, Quickstart, Postman collection | External links |

### F13: Team & Roles View

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F13.1 | Team Members Table | Team view, table | Display: Avatar, name, email, role, last active, status | Team members table |
| F13.2 | "Invite Member" Button | Team view, top-right | Click → Form (email, role) → Send invite | Email invite generation |
| F13.3 | Invite Form | Team view, expandable form | Enter email, select role → Send → Invite pending | Invite token creation |
| F13.4 | Pending Invites List | Team view, separate table | Show sent invites with "Resend" button | Invite state tracking |
| F13.5 | Role Pills | Team table, role column | Color-coded: Owner (teal), Manager (blue), Analyst (amber), Developer (purple) | Visual role display |
| F13.6 | Remove Member Button | Team table, action column (implied) | Click → Confirm → Soft delete | Team member deletion |
| F13.7 | Role Descriptions | Team view bottom, 4 cards | Explain permissions for each role | Static content |

**4 Roles:**
1. **Owner** — Full access (billing, team, all settings)
2. **Manager** — Catalog + Copilot + Analytics (no team/billing)
3. **Analyst** — Read-only Analytics + Dashboard (no Copilot)
4. **Developer** — API keys + Embed + Debug (no dashboard)

### F14: Settings View

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F14.1 | Settings Tabs | Settings top, 3 tabs | Workspace, Changelog, Notifications | Tab state |
| F14.2 | Workspace Settings Form | Workspace tab | Update: Store name, industry, region, language, timezone → Save | Tenant update API |
| F14.3 | Notification Toggles | Notifications tab, 5 switches | Enable/disable: Weekly digest, Zero-result alerts, WhatsApp, Inventory gaps, Copilot suggestions | Notification prefs table |
| F14.4 | Changelog Display | Changelog tab, table | Show: Date, actor (Copilot/User), action, scope, status, "Undo" button | Action history table |
| F14.5 | Undo Action | Changelog row, "Undo" button | Click → Revert copilot change within 30 days | Rule reversion |
| F14.6 | Danger Zone | Workspace tab bottom, red border | Reset index, delete workspace buttons | Destructive actions |
| F14.7 | "Delete Workspace" | Danger zone | Click → Confirm → Schedule deletion (30 days) | Account deletion workflow |

### F15: Consumer Widget (from ui.html)

| ID | Feature | UI Location | User Flow | Backend Requirement |
|----|---------|-------------|-----------|---------------------|
| F15.1 | Search Bar | Widget top, input with icon | Type or speak → Submit → Results | Search API integration |
| F15.2 | Voice Button | Search bar right, mic icon | Tap → Record audio → Transcribe → Search | Sarvam AI integration |
| F15.3 | Quick Tags | Below search bar, 5 chips | Pre-filled popular queries, click to search | Curated query templates |
| F15.4 | Product Grid | Widget main, 3-column responsive | Display: Image, category, title, rating, price, CTA | Search results rendering |
| F15.5 | Product Card Scoring | Product card, visual indicator | Show relevance score as bar | Qdrant score visualization |
| F15.6 | "Add to Cart" Button | Product card bottom | Click → Add to retailer's cart (Shopify Buy SDK) | Cart API integration |
| F15.7 | Wishlist Heart Icon | Product card top-right | Click → Save to wishlist → Fill heart | Wishlist storage (localStorage) |
| F15.8 | Recommendations Tabs | Widget, below results | Upsell, Cross-Sell tabs | Crosssell API |
| F15.9 | Analytics Dashboard (collapsible) | Widget, collapsible panel | Show: KPIs, top queries, zero-result gaps, trending | Analytics API (read-only) |
| F15.10 | AI Assist Panel | Widget right, chat-style | AI typing animation, recommendations | LLM streaming |
| F15.11 | Toast Notifications | Widget top-right, pop-up | Success, error, info messages | Frontend notification system |
| F15.12 | DPDP Consent Banner | Widget bottom, modal | Show on first visit → Accept → Hide → Store consent | Consent state (localStorage + backend) |
| F15.13 | Arabic RTL Support | Widget root, `dir="rtl"` | Detect language → Apply RTL layout + Arabic fonts | CSS direction, font loading |
| F15.14 | Shadow DOM Isolation | Widget container | Encapsulate CSS to prevent leakage | Shadow DOM API |
| F15.15 | Debug Bar | Widget bottom (dev mode only) | Show: Latency, query ID, tenant ID, version | Debug info display |

---

## API Contracts (Extracted from UI Flows)

### Authentication APIs

```typescript
POST /auth/signup
Request:
  { email: string, password: string, store_name: string }
Response:
  { user_id: uuid, tenant_id: uuid, token: jwt, onboarding_state: string }

POST /auth/login
Request:
  { email: string, password: string }
Response:
  { token: jwt, tenant: { id: uuid, slug: string, tier: string }, role: string }

GET /auth/oauth/google
  → Redirects to Google OAuth

GET /auth/oauth/google/callback
Query:
  code: string, state: string
Response:
  → Redirects to dashboard with JWT cookie

POST /auth/logout
  → Invalidates JWT, clears session
```

### Onboarding APIs

```typescript
POST /onboard/workspace
Request:
  { store_name: string, industry: enum, region: enum, language: enum }
Response:
  { tenant_id: uuid, onboarding_state: "workspace" }

POST /onboard/shopify/connect
Request:
  { shop_domain: string }
Response:
  → Redirects to Shopify OAuth

POST /onboard/shopify/callback
Query:
  code: string, shop: string, state: string
Response:
  { connection_id: uuid, sync_status: "pending" }
  → Triggers background sync job

POST /onboard/catalog/csv
Request:
  FormData: { file: File }
Response:
  { job_id: uuid, progress_url: string }

GET /onboard/progress/{job_id}
Response:
  { progress: number, status: enum, log: string[], products_indexed: number }
```

### Dashboard APIs

```typescript
GET /dashboard/overview
Response:
  {
    kpis: { searches: number, sessions: number, ctr: number, revenue: number },
    recent_searches: { timestamp: datetime, query: string, results: number }[],
    top_intents: { query: string, count: number, trend: number }[],
    copilot_suggestions: { id: uuid, title: string, impact: string, action_url: string }[]
  }
```

### Search APIs (Consumer Widget)

```typescript
POST /v1/search
Headers:
  X-API-Key: string
  X-Consent-Token: string (required)
Request:
  { query: string, top_k: number, language: enum, session_id: uuid, filters?: object }
Response:
  {
    results: { sku: string, title: string, price: number, image_url: string, score: number }[],
    recommendations: { type: enum, products: Product[] }[],
    query_understanding: { intent: string, category: string, constraints: object }
  }

POST /v1/voice/search
Headers:
  X-API-Key: string
Request:
  { audio_data: base64, language: enum }
Response:
  { transcript: string, results: Product[], recommendations: Recommendation[] }

POST /v1/click
Headers:
  X-API-Key: string
Request:
  { session_id: uuid, query: string, clicked_sku: string, rank: number }
Response:
  { success: boolean }
```

### Analytics APIs

```typescript
GET /analytics/traffic
Query:
  start_date: date, end_date: date, granularity: enum
Response:
  { timeseries: { timestamp: datetime, searches: number, sessions: number }[] }

GET /analytics/top-queries
Query:
  limit: number, period: enum
Response:
  { queries: { query: string, count: number, ctr: number, conv_rate: number }[] }

GET /analytics/funnel
Response:
  { search_count: number, click_count: number, conversion_count: number, rates: { search_to_click: number, click_to_conversion: number } }
```

### Copilot APIs

```typescript
POST /copilot/chat
Request:
  { message: string, context: { tenant_id: uuid, recent_queries: string[] } }
Response:
  { response: string, intent: enum, impact_preview?: { affected_skus: number, estimated_lift: string }, suggested_actions: Action[] }

POST /copilot/apply-rule
Request:
  { rule_type: enum, parameters: object, duration: number }
Response:
  { rule_id: uuid, affected_skus: string[], confirmation: string }

GET /copilot/active-adjustments
Response:
  { adjustments: { id: uuid, type: string, parameters: object, created_at: datetime, expires_at: datetime }[] }

POST /copilot/undo
Request:
  { rule_id: uuid }
Response:
  { success: boolean }
```

### Data Sources APIs

```typescript
GET /sources/list
Response:
  { shopify?: { shop_domain: string, status: enum, last_sync_at: datetime }, csv: Upload[], api_connections: Connection[] }

POST /sources/shopify/sync
Response:
  { job_id: uuid }

POST /sources/csv/upload
Request:
  FormData: { file: File }
Response:
  { job_id: uuid, validation_report: { total_rows: number, valid_rows: number, errors: Error[] } }
```

### Team APIs

```typescript
GET /team/members
Response:
  { members: { id: uuid, email: string, role: enum, last_login_at: datetime }[], pending_invites: Invite[] }

POST /team/invite
Request:
  { email: string, role: enum }
Response:
  { invite_token: string, invite_url: string }

PATCH /team/member/{id}/role
Request:
  { role: enum }
Response:
  { success: boolean }

DELETE /team/member/{id}
Response:
  { success: boolean }
```

### API Keys & Settings APIs

```typescript
GET /api-keys/list
Response:
  { keys: { id: uuid, key_prefix: string, scope: enum, created_at: datetime, last_used_at: datetime }[] }

POST /api-keys/create
Request:
  { scope: enum, name: string }
Response:
  { key: string, key_prefix: string } // Full key shown only once

DELETE /api-keys/{id}
Response:
  { success: boolean }

GET /settings/widget-embed
Response:
  { embed_code: string, api_key: string, instructions: string }

PATCH /settings/workspace
Request:
  { store_name?: string, industry?: enum, region?: enum, language?: enum }
Response:
  { success: boolean }
```

---

## Component Inventory (Design Reference)

### Buttons
```css
.btn               /* Base button */
.btn-primary       /* Teal background */
.btn-secondary     /* Gray background */
.btn-ghost         /* Transparent, border only */
.btn-danger        /* Red background */
.btn-sm            /* 32px height */
.btn-xs            /* 24px height */
```

### Cards
```css
.card              /* White background, border-radius, padding 20px */
.metric-card       /* KPI display: label, value, delta */
.feat-card         /* Feature toggle card */
.role-desc-card    /* Role permission description */
```

### Pills & Badges
```css
.pill              /* Rounded tag, 8px padding */
.pill-t            /* Teal (Owner, Applied) */
.pill-b            /* Blue (Manager) */
.pill-a            /* Amber (Analyst) */
.pill-r            /* Red (Error, Reverted) */
.pill-g            /* Green (Success) */
```

### Forms
```css
.form-input        /* Text input, 40px height */
.form-select       /* Dropdown select */
.input-label       /* Label, 11px, uppercase, muted */
.toggle-wrap       /* Toggle switch container */
.toggle-track      /* Toggle switch track */
```

### Tables
```css
.tbl               /* Data table with borders */
.member-row        /* Team member row */
.changelog-row     /* Changelog row */
.rt-log-row        /* Runtime log row */
```

### Modals & Overlays
```css
.modal             /* Fullscreen overlay */
.modal-content     /* Centered card 600px max */
.invite-form       /* Expandable invite form */
.trace-stage       /* Debug trace stage (expandable) */
```

### Special Components
```css
.avatar            /* 32px circle with initial */
.live-dot          /* Green pulsing indicator */
.code-block        /* Code display with copy button */
.lang-tabs         /* Code language switcher */
.notif-row         /* Notification preference row */
```

---

## User Flows (Step-by-Step)

### Flow 1: New Retailer Onboarding (Happy Path)

1. **Landing** → Click "Sign up with Google"
2. **Google OAuth** → Authorize → Return to app
3. **Onboarding Step 1** → Enter "Sunita Sarees", industry "Fashion", region "Mumbai", language "Hindi" → Next
4. **Onboarding Step 2** → Select "Shopify" → Connect → OAuth → Webhook setup → Sync starts (2 min)
5. **Watch Progress** → Live log: "Connected to Shopify... 1,247 products found... Building hybrid index..."
6. **Onboarding Step 3** → Enable all features except Personalization (needs 100+ sessions) → Next
7. **Onboarding Step 4 (Ceremony)** → Health score 91/100 → Test search "red saree" → See results → Click "Open Dashboard"
8. **Dashboard** → See demo data → KPI cards (0 searches, waiting for real traffic)
9. **Settings → API & Embed** → Copy widget embed code
10. **Paste in Website** → `<div id="nexora-widget" data-api-key="..."></div>`
11. **First Consumer Search** → Customer types "wedding saree under 5000" → Results appear
12. **Analytics Dashboard** → Real data replaces demo → 1 search, 0 clicks yet

**Result:** Onboarded in 10 minutes, live on production site.

---

### Flow 2: Manager Uses Copilot to Boost Seasonal Products

1. **Dashboard** → Click "AI Copilot" in sidebar
2. **Copilot View** → See suggested prompts: "What should I improve?"
3. **Type:** "Boost Diwali gift items for next 30 days"
4. **AI Response:** "Got it — analyzing your catalog. Found 44 products tagged 'gift' or 'festive'. I'll boost their ranking by 1.3× for 30 days. Expected impact: +8-12% CTR. Apply now?"
5. **Impact Preview Card:** "44 SKUs affected · Expires Dec 1 · Estimated +₹18,400 revenue"
6. **Click "Apply"** → Confirmation: "Rule applied. I'll monitor performance and alert you if CTR drops."
7. **Active Adjustments Panel** → Shows: "Diwali gift boost (30 days) · 44 SKUs · Undo"
8. **Analytics (Next Day)** → See CTR increase from 18% → 23% for affected products

---

### Flow 3: Analyst Investigates Zero-Result Query

1. **Dashboard** → See alert: "12 searches for 'LG soundbar HDMI ARC' — 0 results"
2. **Click Alert** → Navigates to Analytics → Zero-Result Queries table
3. **See Row:** "LG soundbar HDMI ARC · 12 searches · ₹24,000 potential value · Fix now"
4. **Click "Fix now"** → Navigates to Copilot, pre-filled: "Handle zero-result gap: LG soundbar HDMI ARC"
5. **AI Response:** "You don't have this exact product. Closest match: 'LG SK5Y 360W Soundbar' (HDMI capable). Should I surface this as a fallback?"
6. **Click "Yes, Apply"** → Rule created: "Zero-result fallback: LG soundbar HDMI ARC → SK5Y"
7. **Next Customer Search** → Types "LG soundbar HDMI ARC" → Sees SK5Y with note: "We don't have the exact model, but this is similar"
8. **Analytics (Next Week)** → Zero-result queries for this term → 0

---

### Flow 4: Developer Integrates Widget on Custom Site

1. **Dashboard → API & Embed** → Click "Widget Embed"
2. **Copy JS Widget Code:** `<script src="https://cdn.nexora.ai/widget.js" data-api-key="..."></script>`
3. **Paste in HTML** → Before `</body>` tag
4. **Reload Page** → Widget appears (Shadow DOM, isolated CSS)
5. **Test Search** → Type "laptop under 50000" → Results appear
6. **Debug Bar (Dev Mode)** → Shows: Latency 187ms, Query ID, Tenant ID
7. **Check Analytics Dashboard** → See search logged
8. **Customize Widget** → Add `data-theme="dark"` attribute → Widget switches to dark mode
9. **Deploy to Production** → Widget live on retailer's site

---

## Critical Implementation Notes

### 1. Multi-Tenant Isolation (Security Critical)

**Every API endpoint MUST:**
- Extract tenant from JWT or API key
- Pass tenant_id/tenant_slug through entire pipeline
- Filter all database queries by tenant_id
- Use per-tenant Qdrant collections (`{tenant_slug}_products`)
- Scope Redis cache keys by tenant (`embed:{tenant_slug}:{query}`)

**Test:** Create two tenants, upload distinct catalogs. Tenant A search MUST NEVER return tenant B products.

### 2. DPDP Consent Enforcement

**Widget MUST:**
- Show consent banner on first visit (localStorage check)
- Block search API calls until consent accepted
- Send `X-Consent-Token` header with timestamp
- Store consent date for audit (3 years retention)

**Backend MUST:**
- Return 451 status if no consent token
- Log consent acceptance in audit_logs table

### 3. Performance Targets

| Metric | Target | Measurement |
|--------|--------|-------------|
| Warm search (cached embedding) | ≤200ms | P95 latency |
| Cold search (uncached embedding) | ≤800ms | P95 latency |
| Widget bundle size | ≤15KB gzipped | Webpack bundle analysis |
| Dashboard initial load | ≤1.5s | Lighthouse performance score |
| Onboarding to first search | ≤10 minutes | User testing |

### 4. Onboarding State Machine

```
signup → workspace → data_connecting → catalog_syncing → 
catalog_synced → widget_embedded → analytics_active → production
```

**State transitions trigger:**
- `catalog_synced`: Activation email Day 1
- `widget_embedded`: Demo data replaced with placeholder
- `analytics_active`: Demo data replaced with real data
- `production`: "Evaluation Mode" badge removed

### 5. Design System Adherence

**Next.js Dashboard:**
- Use Radix UI primitives (no MUI or Ant Design)
- Import exact colors from prototype CSS variables
- Use Syne for headings, DM Sans for body
- Match button styles exactly (border-radius: 8px, padding: 10px 20px)

**Preact Widget:**
- Shadow DOM required (CSS scoping)
- Arabic RTL via `dir="rtl"` attribute
- Load Inter font (Latin + Arabic subsets)
- Match LG red (#A50034) for consumer branding

---

## Next Steps

1. **Backend:** Implement all 60+ API endpoints with tenant isolation
2. **Dashboard:** Convert HTML prototype to Next.js (exact component matching)
3. **Widget:** Build Preact widget with Shadow DOM + DPDP consent
4. **Testing:** Write tenant isolation tests (CI/CD gate)
5. **Agent Orchestration:** For each feature:
   - Architect Agent → Design approach
   - Implementation Agent → Build code
   - Test Agent → Write tests
   - Security Agent → DPDP compliance check
   - Code Review Agent → Quality gate

---

**Total Features Extracted:** 70+ features across 15 views
**API Endpoints Required:** 60+ endpoints
**Component Library:** 30+ reusable components
**User Flows Documented:** 4 critical flows

This document is the **single source of truth** for what the production platform must deliver. Every feature listed here has a corresponding UI element in the prototype that must be matched exactly.
