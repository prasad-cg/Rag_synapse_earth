from tqdm import tqdm
from embeddings.embedder import load_embedder
from utils.tsv_loader import stream_table
from vectorstore.qdrant_store import init_collection, upsert_batch
from utils.config import load_settings

def build_embedding_text(row: dict) -> str:
    fields = [
        row.get("scientificName", ""),
        row.get("vernacularName", ""),
        row.get("kingdom", ""),
        row.get("phylum", ""),
        row.get("class", ""),
        row.get("order", ""),
        row.get("family", ""),
        row.get("genus", ""),
        row.get("country", ""),
        row.get("eventDate", ""),
        row.get("basisOfRecord", ""),
        row.get("datasetKey", ""),
    ]
    return " | ".join([f for f in fields if f])

def main():
    cfg = load_settings()
    model = load_embedder(cfg["embedding_model"])

    # Create/recreate collection (local mode if QDRANT_PATH is set)
    init_collection(cfg)

    total = 0
    for batch in stream_table(
        cfg["data"]["tsv_path"],
        delimiter=cfg["data"]["delimiter"],       # manual override if set
        batch_size=cfg["data"]["chunk_size"]
    ):
        texts = [build_embedding_text(r) for r in batch]
        vectors = model.encode(
            texts,
            batch_size=256,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        upsert_batch(batch, vectors, cfg)
        total += len(batch)
        tqdm.write(f"Upserted {total} rows...")

    print(f"Done. Total upserted: {total}")

if __name__ == "__main__":
    main()