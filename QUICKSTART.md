# Nexora - Quick Start Guide

## Prerequisites
- Python 3.10+
- Docker Desktop
- OpenAI API key

## One-Time Setup

### 1. Start Qdrant
```bash
docker run -d -p 6333:6333 -p 6334:6334 --name qdrant qdrant/qdrant
```

### 2. Configure Environment
```bash
cd e:/Nexrora/Nexora/poc
cp ../.env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### 3. Install Dependencies
```bash
cd e:/Nexrora/Nexora/poc/app
pip install -r requirements.txt
```

### 4. Load Product Data
```bash
cd e:/Nexrora/Nexora/poc/app

# Ingest products into Qdrant (~5-10 min, costs ~$0.50-1.00)
python ingest.py --reset

# Generate catalog intelligence (~2-3 min, costs ~$0.20-0.40)
python catalog_brain.py --schema-only

# Generate cross-sell rules (~1-2 min, costs ~$0.10-0.20)
python crosssell.py --rules-only

# (Optional) Seed demo analytics
python analytics.py --seed --reset
```

## Daily Usage

### Start the Server
```bash
cd e:/Nexrora/Nexora/poc/app
python run.py
```

Server runs at: **http://localhost:8000**

### Test It

**Interactive CLI:**
```bash
python search.py
```

**API Documentation:**
Open browser: http://localhost:8000/docs

**Frontend UI:**
- Simple: `e:/Nexrora/Nexora/poc/frontend/ui.html`
- Full: `e:/Nexrora/Nexora/poc/frontend/nexora-full-prototype.html`

**API Test:**
```bash
curl -X POST "http://localhost:8000/v1/search" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: lg-demo-key-poc" \
  -d '{"query": "OLED TV under 2000", "top_k": 5}'
```

### View Analytics Dashboard
```bash
cd e:/Nexrora/Nexora/poc/app
python analytics.py
```

## Available Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/search` | POST | Search products + recommendations |
| `/v1/click` | POST | Log click analytics |
| `/v1/health` | GET | System health check |
| `/v1/analytics` | GET | Analytics dashboard data |
| `/v1/catalog` | GET | Categories + attributes |
| `/docs` | GET | Interactive API docs |

## Example Queries

Try these in the CLI or API:
- `OLED 55 inch TV under 2000`
- `energy efficient washing machine`
- `dishwasher for small family`
- `refrigerator with water dispenser`
- `smart TV with 4K`
- `front load washer 8kg`

## Troubleshooting

**Qdrant not running?**
```bash
docker ps | grep qdrant
# If not running:
docker start qdrant
```

**Port 8000 already in use?**
```bash
# Use a different port:
uvicorn api:app --reload --port 8001
```

**Missing OpenAI API key?**
- Check `.env` file in `poc/` directory
- Get key from: https://platform.openai.com/api-keys

**Embedding errors?**
- Ensure you have OpenAI credits (~$2-5 for testing)
- Check API key is valid

**Import errors?**
```bash
pip install -r requirements.txt --upgrade
```

## Cost Breakdown (First Run)

| Task | Estimated Cost |
|------|----------------|
| Initial ingestion (921 products) | $0.50 - $1.00 |
| Catalog brain analysis | $0.20 - $0.40 |
| Cross-sell rules | $0.10 - $0.20 |
| **Total First Setup** | **~$1-2** |
| Per search query (cached) | ~$0.0001 |
| Per search query (uncached) | ~$0.0002-0.0005 |

## Project Structure

```
Nexora/
├── poc/
│   ├── app/                    # Main application
│   │   ├── api.py             # FastAPI server
│   │   ├── search.py          # Search engine
│   │   ├── ingest.py          # Data ingestion
│   │   ├── catalog_brain.py   # Catalog intelligence
│   │   ├── crosssell.py       # Recommendations
│   │   ├── analytics.py       # Analytics dashboard
│   │   └── requirements.txt   # Dependencies
│   ├── data/                   # Product catalogs
│   │   └── LG_SampleData.csv
│   └── frontend/              # HTML UIs
│       ├── ui.html
│       └── nexora-full-prototype.html
├── docs/                      # Documentation
│   ├── prd.md                 # Product Requirements
│   ├── architecture.md        # Architecture design
│   └── POC_ARCHITECTURE.md    # POC details
└── README.md                  # Project overview
```

## Next Steps

1. ✅ Get it running with LG sample data
2. 📝 Try your own product CSV
3. 🔧 Customize for your use case
4. 🚀 Deploy to production

## Support

- GitHub Issues: https://github.com/anthropics/claude-code/issues
- Documentation: See `docs/` folder
- API Docs: http://localhost:8000/docs (when running)
