# Nexora Production - Multi-Tenant SaaS Platform

This is the **production-ready** multi-tenant SaaS version of Nexora.

## ⚠️ Important

- **POC code** is in `../poc/` — **DO NOT MODIFY**
- **Production code** is here — built from scratch for multi-tenancy
- **UI reference** is `../poc/frontend/nexora-full-prototype.html`

## Project Structure

```
production/
├── backend/          # FastAPI multi-tenant backend
├── dashboard/        # Next.js admin dashboard
├── widget/           # Preact consumer widget
└── infrastructure/   # Docker, CI/CD
```

## What We're Building

**50+ features extracted from UI prototypes:**
- Authentication (Google OAuth + email/password)
- Onboarding wizard (4 steps)
- Dashboard (11 views)
- Copilot (10 intents + conversational interface)
- Search API (multi-tenant, isolated)
- Analytics (real-time + historical)
- Team management (RBAC: Owner, Manager, Read-Only)
- Integrations (Shopify, CSV, API)
- Consumer widget (voice + text + Arabic RTL)

## Implementation Approach

**Agent Harness:** Every feature gets reviewed by 4 specialized agents:
1. **Architect** → Design approach
2. **Implementer** → Build code
3. **Tester** → Write tests, verify isolation
4. **Security** → Check for vulnerabilities, DPDP compliance

## Timeline

- **Week 1:** Feature extraction + architecture
- **Weeks 2-5:** Backend implementation
- **Weeks 6-9:** Frontend conversion (HTML → Next.js/Preact)
- **Weeks 10-12:** Testing, security audit, launch

## Tech Stack

**Backend:**
- FastAPI (Python)
- PostgreSQL (multi-tenant with RLS)
- Redis (caching + sessions)
- Qdrant (vector search, per-tenant collections)
- OpenAI + Anthropic (via LiteLLM)

**Frontend:**
- Next.js 15 (dashboard)
- Preact (widget, ≤15KB)
- Tailwind CSS
- Radix UI (headless components)

**Infrastructure:**
- Docker + Docker Compose
- AWS (Mumbai, Dubai, Riyadh)
- GitHub Actions (CI/CD)

## Getting Started

```bash
# 1. Install dependencies
cd backend && pip install -r requirements.txt
cd dashboard && npm install
cd widget && npm install

# 2. Start services
docker-compose up -d  # PostgreSQL, Redis, Qdrant

# 3. Run migrations
cd backend && alembic upgrade head

# 4. Start development servers
cd backend && uvicorn app.main:app --reload --port 8000
cd dashboard && npm run dev  # Port 3000
cd widget && npm run dev     # Port 3001
```

## Current Status

🚧 **In Development** — Starting with feature extraction and architecture design.

See the [implementation plan](../.claude/plans/now-i-want-to-linked-penguin.md) for details.
