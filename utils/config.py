import os, yaml
from dotenv import load_dotenv

def load_settings(config_path="config/config.yaml"):
    load_dotenv(override=False)  # load .env first

    cfg = {}
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}

    # env > yaml fallback
    settings = {
        "azure": {
            "endpoint": os.getenv("AZURE_OPENAI_ENDPOINT", cfg.get("azure", {}).get("endpoint")),
            "api_key": os.getenv("AZURE_OPENAI_API_KEY", cfg.get("azure", {}).get("api_key")),
            "deployment": os.getenv("AZURE_OPENAI_DEPLOYMENT", cfg.get("azure", {}).get("deployment", "gpt-4o-mini")),
            "api_version": os.getenv("AZURE_OPENAI_API_VERSION", cfg.get("azure", {}).get("api_version", "2024-02-15-preview")),
        },
        "embedding_model": os.getenv("EMBEDDING_MODEL", cfg.get("embedding_model", "sentence-transformers/all-MiniLM-L6-v2")),
        "qdrant": {
            # If QDRANT_PATH is set -> use local embedded mode; else use URL
            "path": os.getenv("QDRANT_PATH", cfg.get("qdrant", {}).get("path")),
            "url": os.getenv("QDRANT_URL",  cfg.get("qdrant", {}).get("url", "http://localhost:6333")),
            "collection": os.getenv("QDRANT_COLLECTION", cfg.get("qdrant", {}).get("collection", "gbif_species")),
            "vector_dim": int(os.getenv("QDRANT_VECTOR_DIM", cfg.get("qdrant", {}).get("vector_dim", 384))),
            "recreate": os.getenv("RECREATE_COLLECTION", str(cfg.get("qdrant", {}).get("recreate", "true"))).lower() == "true",
        },
        "data": {
            "tsv_path": os.getenv("TSV_PATH", cfg.get("data", {}).get("tsv_path", "data/gbif_species.tsv")),
            "chunk_size": int(os.getenv("TSV_BATCH_SIZE", cfg.get("data", {}).get("chunk_size", 50000))),
            # Optional manual override ("," or "\t")
            "delimiter": os.getenv("CSV_DELIMITER", cfg.get("data", {}).get("delimiter")),
        },
    }
    return settings