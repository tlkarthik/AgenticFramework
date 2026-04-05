---
stepsCompleted: [1, 2, 3]
inputDocuments:
  - '_bmad-output/planning-artifacts/prd.md'
  - '_bmad-output/planning-artifacts/ux-design-specification.md'
  - '_bmad-output/planning-artifacts/research/market-retail-order-lifecycle-research-2026-03-29.md'
  - '_bmad-output/planning-artifacts/research/domain-search-recommendations-crosssell-upsell-research-2026-03-29.md'
workflowType: 'architecture'
project_name: 'Karthik-Project'
user_name: 'karthik'
date: '2026-04-01'
---

# Architecture Decision Document

_This document builds collaboratively through step-by-step discovery. Sections are appended as we work through each architectural decision together._

## Project Context Analysis

### Requirements Overview

**Functional Requirements:**

| Category | Key Requirements |
|---|---|
| Onboarding | Shopify webhook, CSV upload, auto-embed + auto-index, ≤10 min end-to-end |
| Search & Discovery | Natural language semantic search, faceted filtering, out-of-catalog fallback, variant-aware, cross-lingual (Hinglish↔English↔Arabic) |
| Voice & Chat | Sarvam AI voice (Hinglish + regional), Arabic NLP + RTL chat, anonymous 30-min sessions, SSE streaming |
| Recommendations | In-session cross-sell/upsell, copilot-defined product relationship rules, strict retailer isolation |
| Copilot Config | Plain English + Arabic admin NLP, auto-config engine, catalog health score, undo/approve flow |
| Analytics | Real-time dashboard, demo-mode (day 1), zero-result capture, attribution tracking, weekly AI digest |
| Multi-tenancy | RBAC (Owner/Manager/Read-Only), team invites, audit log, retailer isolation enforced at API layer |
| Developer / API | REST API, API key management, JS widget embed, OpenAPI docs, developer sandbox, field mapping |
| Platform Admin | Retailer health matrix, churn signals, sync monitoring, CRM upgrade-intent flagging |
| PLG Growth | Referral link generation, social proof landing page, referral tracking |

**Non-Functional Requirements:**

| NFR | Target |
|---|---|
| First token (warm/cached) | ≤300ms |
| First token (cold) | ≤800ms launch → ≤300ms month 6 |
| Voice E2E (4G+) | ≤800ms |
| Voice E2E (3G) | ≤1,500ms |
| Text search (3G) | ≤600ms |
| Uptime | 99.9% |
| Onboarding time | ≤10 minutes (QA-validated on 3 real retailers) |
| Out-of-catalog handling | 100% queries return a result |
| Free tier infra cost | ≤$20/retailer/month |
| Semantic cache hit rate | 30–40% target |
| Data residency | 100% jurisdiction-compliant, zero cross-border leakage |
| Shopify sync latency | ≤1 hour (webhook) |
| CSV batch latency | ≤24 hours |

**Scale & Complexity:**

- Primary domain: Full-stack AI SaaS platform (embedded widget + REST API + admin dashboard)
- Complexity level: **Enterprise / High** — RAG-native, multi-region, multi-jurisdiction, multilingual, voice + chat + API channels
- Estimated architectural components: 6 microservices + shared infrastructure layer

### Technical Constraints & Dependencies

**Pre-decided ADRs (from PRD):**
- **ADR-001:** Qdrant self-hosted in AWS VPC per region (compliance + performance over Pinecone/pgvector)
- **ADR-002:** OpenAI + Anthropic via LiteLLM abstraction (provider resilience; PII stripped at gateway before external LLM call)
- **ADR-003:** Route 53 DNS geo-routing + jurisdiction header verification (90% traffic at infra level; edge cases caught by header)

**Hard constraints:**
- AWS infrastructure per region (Mumbai, Dubai, Riyadh) — no shared cross-region data plane
- TLS 1.3 (transit) + AES-256 (at rest) — mandatory
- SSE for chat streaming, WebSocket for voice audio pipeline only
- Redis for session store + product metadata cache
- Pre-warmed GPU pool: minimum 2 always-hot EC2 instances per active region
- Semantic query cache: 15-min TTL
- RBAC enforced at API layer (not just UI)
- Prompt injection defense mandatory: all retailer content sanitized before LLM context injection

**External dependencies:**

| Integration | Direction | Purpose |
|---|---|---|
| Sarvam AI | Outbound | Voice ASR/TTS, India; Google Cloud Speech-to-Text as fallback |
| OpenAI + Anthropic (LiteLLM) | Outbound | LLM inference; PII stripped at gateway |
| Shopify Webhook API | Inbound | Catalog sync, real-time inventory |
| SendGrid / AWS SES | Outbound | Weekly digest, activation drip, notifications |
| Route 53 | Infrastructure | DNS geo-routing per region |

### Architecture Decisions — Initial Set

The following decisions were established through multi-persona architectural debate and user-confirmed trade-off analysis:

| Decision | Choice | Key Trade-off Resolved |
|---|---|---|
| **Service architecture** | **Microservices** (6 bounded services) | Distinct scaling profiles justify the boundary; team has experience to operate them |
| **Compute** | **EC2 Reserved Instances** + EC2 GPU pool | 40–60% cheaper than Fargate for sustained workloads; GPU pool already EC2, keeps stack homogeneous |
| **Operational DB** | **PostgreSQL per region, RLS multi-tenancy** | Relational integrity + row-level security as second isolation layer; JSONB for flexible schemas |
| **Behavioral event pipeline** | **Redis Streams** (uses existing Redis) | Zero additional infra; durable pub/sub with consumer groups; Kafka migration path defined |
| **Async job queues** | **RabbitMQ** (self-hosted, lightweight) | Task queues (Shopify sync, CSV, digest batch) — RabbitMQ fit vs event streaming |
| **Analytics query layer** | **PostgreSQL materialized views (MVP) → ClickHouse** | Operational simplicity now; migration trigger: dashboard P95 > 2s at sustained load |
| **Widget frontend** | **Preact** (3KB, React-compatible) | React DX + shared component library with dashboard; widget stays ≤15KB gzipped |
| **Admin dashboard** | **Next.js** on EC2 | SSR fast initial load; Cognito (SMB) → SAML (Enterprise) auth |
| **Widget delivery** | **CloudFront CDN per region** | Versioned URLs for instant cache-busting; 24h TTL; async load, never blocks retailer page |

**Microservices — Bounded Contexts:**

| Service | Core Responsibility | Scaling Profile |
|---|---|---|
| Search Service | Query processing, Qdrant, embedding, ranking, SSE streaming | Highest traffic (1000x others) |
| Onboarding Service | Shopify webhook, CSV ingestion, catalog indexing | Bursty, event-driven |
| Copilot Service | LLM routing via LiteLLM, rule management, auto-config engine | Low-frequency, LLM-heavy |
| Analytics Service | Event aggregation, dashboard queries, digest generation | Batch-heavy, low latency tolerance |
| Identity Service | Auth, RBAC, API keys, audit log | Consistent, low-latency critical path |
| Notification Service | Email digest, WhatsApp Business API, activation drip | Async, scheduled |

### Cross-Cutting Concerns Identified

1. **Multi-tenancy & retailer isolation** — All data, search indexes, analytics, and copilot rules scoped per-retailer. API layer enforces isolation; PostgreSQL RLS provides second line of defense. Cross-retailer product leakage architecturally impossible in consumer-facing results.
2. **Multi-region data residency** — Three physically isolated AWS deployments (Mumbai → Dubai → Riyadh). Separate PostgreSQL, Qdrant, Redis, and S3 per region. No cross-region replication of consumer data. Routing compliance test automated on every deploy.
3. **Multilingual NLP** — Cross-lingual embeddings required (Hinglish query → English product match). Arabic RTL pre-applied via CSS `dir="rtl"` before JS loads. Sarvam AI voice round-trip within latency budget (target 650ms, ceiling 900ms).
4. **Security** — RBAC at API layer, PII scanner on CSV upload, prompt injection defense, API key lifecycle management, audit log, GitHub API key leak detection, penetration test before enterprise launch.
5. **Cost control** — Semantic cache (30–40% hit target), token budget + daily cost cap, LLM anomaly detection, EC2 reserved pricing, free tier economics validated at ≤$20/retailer/month.
6. **Observability** — Search event logging via Redis Streams, retailer health signals, zero-result capture within 24h, sync health monitoring, cold-start detection, distributed tracing via OpenTelemetry across all 6 services.
7. **Streaming architecture** — SSE/WebSocket + Redis Streams now; Kafka-ready event schema from day 1 (Growth: real-time proactive copilot, live competitive intelligence).
8. **Compliance** — DPDP consent UI in widget (config-updatable without redeploy), DSR workflow documented and tested, automated cross-region routing compliance test, Saudi NDMO audit readiness checklist.

## Starter Template Evaluation

### Primary Technology Domain

Full-stack TypeScript monorepo — NestJS microservices + Next.js admin dashboard + Preact widget

### Stack Selected

| Layer | Technology | Version |
|---|---|---|
| Monorepo | Turborepo | Latest |
| Package manager | pnpm | Latest |
| Backend microservices | NestJS | v11.1.17 |
| Search Service HTTP adapter | **Fastify** (NestJS platform-fastify) | Latest |
| All other services HTTP adapter | Express (NestJS default) | — |
| Admin dashboard | Next.js | v16.2.1 |
| Widget | Preact + Vite | v10.x |
| Language | TypeScript | v5.x (strict mode) |
| Testing (unit) | Jest (NestJS default) | — |
| Testing (E2E) | Playwright | Latest |
| Linting | ESLint + Prettier (shared via Turborepo) | — |
| LiteLLM gateway | Docker sidecar proxy (OpenAI-compatible HTTP API) | Latest |

### Initialization Commands

**Step 1 — Monorepo scaffold:**
```bash
bunx create-turbo@latest karthik-project
cd karthik-project
```

**Step 2 — NestJS services:**
```bash
npm install -g @nestjs/cli
nest new apps/search-service
nest new apps/onboarding-service
nest new apps/copilot-service
nest new apps/analytics-service
nest new apps/identity-service
nest new apps/notification-service
```

**Step 3 — Microservices transport adapters:**
```bash
npm install @nestjs/microservices amqplib amqp-connection-manager redis @qdrant/js-client-rest
# Search Service only — Fastify adapter for high-throughput:
npm install @nestjs/platform-fastify
```

**Step 4 — Admin dashboard:**
```bash
pnpm create next-app@latest apps/admin --typescript --tailwind --app --eslint
```

**Step 5 — Widget:**
```bash
pnpm create vite apps/widget --template preact-ts
```

### Monorepo Structure

```
karthik-project/
├── apps/
│   ├── search-service/        # NestJS + Fastify adapter (highest traffic)
│   ├── onboarding-service/    # NestJS + Express (Shopify, CSV)
│   ├── copilot-service/       # NestJS + Express (LiteLLM proxy)
│   ├── analytics-service/     # NestJS + Express (events, digest)
│   ├── identity-service/      # NestJS + Express (auth, RBAC)
│   ├── notification-service/  # NestJS + Express (email, WhatsApp)
│   ├── admin/                 # Next.js v16 (Tailwind, App Router)
│   └── widget/                # Preact + Vite (≤15KB gzipped)
├── packages/
│   ├── typescript-config/     # Shared tsconfig.base.json
│   ├── eslint-config/         # Shared ESLint + Prettier rules
│   ├── ui/                    # Shared component library (admin + widget)
│   ├── types/                 # Shared TypeScript contracts across services
│   ├── auth-middleware/       # Shared JWT validation + RBAC guard (in-process, no network hop)
│   └── e2e/                   # Playwright tests
├── infra/                     # AWS CDK / Terraform
└── turbo.json
```

### API Gateway & Inter-Service Communication

**External routing:** AWS ALB (Application Load Balancer) — SSL termination, health checks, path-based routing to services. No custom API gateway service needed at MVP.

**Auth pattern:** `packages/auth-middleware` shared NestJS library — JWT validation runs **in-process** in each service. Zero network hop on the search critical path (saves 20–40ms per request vs calling Identity Service over HTTP).

**Communication rules per service:**

| Service | Inbound transport | Reason |
|---|---|---|
| Search Service | HTTP (ALB) | Latency-critical, sync response, SSE streaming |
| Copilot Service | HTTP (ALB) | LLM streaming via SSE, sync |
| Identity Service | HTTP (ALB) | Login/RBAC/API key ops only (not on hot path) |
| Onboarding Service | AMQP (RabbitMQ) | Bursty Shopify webhooks, async job processing |
| Analytics Service | Redis Streams | High-volume behavioral events, stream processing |
| Notification Service | AMQP (RabbitMQ) | Async email/WhatsApp dispatch |

**Search Service — Fastify adapter:**
```typescript
// apps/search-service/src/main.ts
import { NestFactory } from '@nestjs/core';
import { FastifyAdapter, NestFastifyApplication } from '@nestjs/platform-fastify';

const app = await NestFactory.create<NestFastifyApplication>(
  AppModule,
  new FastifyAdapter()
);
```

### Architectural Decisions Established by Starter

**Language & Runtime:** TypeScript strict mode across all services and apps. Shared `tsconfig.base.json` via `packages/typescript-config`.

**Styling:**
- Admin dashboard: Tailwind CSS v4 (Next.js 16 default)
- Widget: CSS Modules (zero-runtime, widget bundle stays ≤15KB gzipped)

**Build Tooling:** Turborepo incremental builds + remote caching. NestJS services use SWC compiler. Widget uses Vite.

**Testing:** Jest per service (unit), Playwright in `packages/e2e` (integration + E2E), Supertest for HTTP endpoint testing within NestJS.

**Development Experience:**
- `turbo dev` — starts all services + dashboard in parallel with hot reload
- `turbo build` — incremental, skips unchanged services
- `turbo test` — parallel test runs across all workspaces

**Note:** Project initialization using these commands should be the first implementation story (Epic 0 / Story 0.1).
