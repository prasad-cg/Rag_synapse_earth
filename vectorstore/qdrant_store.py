import uuid
from typing import List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct

def _get_client(cfg) -> QdrantClient:
    # Local embedded mode if path is provided, otherwise HTTP URL
    if cfg["qdrant"].get("path"):
        return QdrantClient(path=cfg["qdrant"]["path"])
    return QdrantClient(url=cfg["qdrant"]["url"])

def init_collection(cfg):
    client = _get_client(cfg)
    collection = cfg["qdrant"]["collection"]
    dim = cfg["qdrant"]["vector_dim"]
    if cfg["qdrant"]["recreate"]:
        client.recreate_collection(
            collection_name=collection,
            vectors_config=VectorParams(size=dim, distance=Distance.COSINE)
        )
    else:
        # Create if missing
        if collection not in [c.name for c in client.get_collections().collections]:
            client.create_collection(
                collection_name=collection,
                vectors_config=VectorParams(size=dim, distance=Distance.COSINE)
            )
    return client

def upsert_batch(rows: List[Dict[str, Any]], vectors, cfg):
    client = _get_client(cfg)
    collection = cfg["qdrant"]["collection"]
    points = [
        PointStruct(id=str(uuid.uuid4()), vector=vec.tolist(), payload=row)
        for row, vec in zip(rows, vectors)
    ]
    client.upsert(collection_name=collection, points=points, wait=True)