from langchain_community.vectorstores import Qdrant
from langchain_community.embeddings import HuggingFaceEmbeddings
from qdrant_client import QdrantClient
from utils.config import load_settings

def get_retriever():
    cfg = load_settings()
    embeddings = HuggingFaceEmbeddings(model_name=cfg["embedding_model"])

    if cfg["qdrant"].get("path"):
        client = QdrantClient(path=cfg["qdrant"]["path"])
    else:
        client = QdrantClient(url=cfg["qdrant"]["url"])

    vs = Qdrant(
        client=client,
        collection_name=cfg["qdrant"]["collection"],
        embeddings=embeddings,
    )

    return vs.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 5, "fetch_k": 20, "lambda_mult": 0.3}
    )