import os, uuid
import chromadb
from ..utils.logger import log_info
from ..utils.config import Config

class VectorStore:
    """
    Wrapper around Chroma DB (persistent).
    Stores embeddings + docs, supports add/search/delete/update.
    """

    def __init__(self, collection_name: str | None = None):
        self.path = Config.CHROMA_PATH
        os.makedirs(self.path, exist_ok=True)
        self.client = chromadb.PersistentClient(path=self.path)
        self.collection_name = collection_name or Config.CHROMA_COLLECTION
        self.collection = self.client.get_or_create_collection(self.collection_name)
        log_info("vectorstore_init", collection=self.collection_name, path=self.path)

    def add(self, vectors: list[list[float]], docs: list[str], metadatas: list[dict] | None = None, ids: list[str] | None = None):
        if ids is None:
            ids = [str(uuid.uuid4()) for _ in docs]
        self.collection.add(
            embeddings=vectors,
            documents=docs,
            metadatas=metadatas,
            ids=ids
        )
        log_info("vector_add", added=len(docs))

    def search(self, query_vector: list[float], top_k: int = 3):
        results = self.collection.query(query_embeddings=[query_vector], n_results=top_k)
        docs = results.get("documents", [[]])[0]
        scores = results.get("distances", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        ids = results.get("ids", [[]])[0]

        ret = []
        for doc, score, meta, _id in zip(docs, scores, metas, ids):
            ret.append({
                "id": _id,
                "text": doc,
                "score": float(score),
                "meta": meta or {}
            })
        return ret

    def delete(self, ids: list[str]):
        self.collection.delete(ids=ids)
        log_info("vector_delete", count=len(ids))

    def update(self, id: str, vector: list[float] | None, doc: str | None, metadata: dict | None):
        """Emulate update = delete + add with same id."""
        self.collection.delete(ids=[id])
        self.collection.add(
            ids=[id],
            embeddings=[vector] if vector else None,
            documents=[doc] if doc else None,
            metadatas=[metadata] if metadata else None,
        )
        log_info("vector_update", id=id)
