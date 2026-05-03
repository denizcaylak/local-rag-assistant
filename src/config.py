import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PEOPLE_DATA_DIR = DATA_DIR / "people"
PLACES_DATA_DIR = DATA_DIR / "places"
DB_DIR = BASE_DIR / "chroma_db"

# Ensure directories exist
PEOPLE_DATA_DIR.mkdir(parents=True, exist_ok=True)
PLACES_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Chunking Configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Model Configuration
LLM_MODEL = "llama3.2:3b"  # Ensure this is pulled via `ollama pull llama3.2:3b`

# Embedding Configuration
EMBEDDING_PROVIDER = "ollama" # "ollama" or "sentence-transformers"
OLLAMA_EMBEDDING_MODEL = "nomic-embed-text" # Ensure pulled via `ollama pull nomic-embed-text`
ST_EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ChromaDB Collection Name
COLLECTION_NAME = "wikipedia_knowledge"
