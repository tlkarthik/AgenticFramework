# Nexora — AI-Powered Retail Search

Semantic product search API built on OpenAI embeddings + Qdrant vector database.
POC built with LG Electronics product catalog data.

## Stack
- **API**: FastAPI + Uvicorn
- **Search**: OpenAI `text-embedding-3-small` + Qdrant (hybrid dense + TF-IDF sparse)
- **LLM**: GPT-4o / GPT-4o-mini for query understanding
- **Analytics**: SQLite
- **Vector DB**: Qdrant (Docker)

## Project Structure
```
nexora/
├── app/          — FastAPI application (search, ingest, analytics, API)
├── tests/        — Test suite (pytest)
├── frontend/     — HTML UI prototypes
├── data/         — Product catalog CSV
├── docs/         — Architecture, PRD, UX specs, design artifacts
└── .venv/        — Python virtual environment
```

## Quick Start

### 1. Prerequisites
- Python 3.14+
- Docker (for Qdrant)
- OpenAI API key

### 2. Start Qdrant
```bash
docker run -p 6333:6333 qdrant/qdrant
```

### 3. Configure environment
```bash
cp .env.example .env   # then fill in OPENAI_API_KEY
```

### 4. Install dependencies
```bash
source .venv/Scripts/activate   # Windows bash
pip install -r app/requirements.txt
```

### 5. Ingest data
```bash
cd app && python ingest.py --reset
```

### 6. Run the API
```bash
cd app && python run.py
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

## API Endpoints
| Method | Path | Description |
|--------|------|-------------|
| POST | `/v1/search` | AI-powered product search |
| POST | `/v1/click` | Log click event |
| GET | `/v1/health` | Health check + index stats |
| GET | `/v1/analytics` | Analytics dashboard |
| GET | `/v1/catalog` | Category + attribute registry |
| GET | `/docs` | Interactive OpenAPI UI |
