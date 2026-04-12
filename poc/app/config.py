"""Nexora configuration — loaded from root .env"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from repo root (Nexora/.env)
_env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(_env_path)

# --- OpenAI ---
OPENAI_API_KEY: str = os.environ["OPENAI_API_KEY"]
EMBEDDING_MODEL = "text-embedding-3-small"
VECTOR_DIM      = 1536
EMBED_BATCH_SIZE = 100           # products per OpenAI batch call

# LLM model tiers (Fix #13 — LLM abstraction)
CHAT_MODEL_FAST  = "gpt-4o-mini"  # filter extraction, attribute extraction
CHAT_MODEL_SMART = "gpt-4o"       # schema discovery, bundle rules

# --- Qdrant ---
QDRANT_URL      = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION_NAME = "lg_products"

# Hybrid search: dense + sparse (TF-IDF BM25-approx) with RRF fusion (ADR-005, Fix #1)
# Requires: pip install scikit-learn  AND  python ingest.py --reset
# Set False to use dense-only (no sklearn required, backward compatible with existing collection)
HYBRID_SEARCH = True

# Where the fitted TF-IDF vectorizer is saved for query-time sparse encoding
TFIDF_PATH = Path(__file__).parent / "tfidf_vectorizer.pkl"

# --- Multi-tenancy (Fix #7) ---
# POC: single tenant hardcoded. Production: extract from JWT/API key per retailer.
CLIENT_ID = "lg_electronics"

# --- Data ---
LG_CSV_PATH = Path(__file__).parent.parent / "data" / "LG_SampleData.csv"  # poc/data/
