import os, json, uuid
from typing import List, Dict, Optional
from .embeddings import Embeddings
from .vector_store import VectorStore
from .generator import Generator
from .cache import SimpleCache
from ..utils.logger import log_info
from ..utils.config import Config

class RAGRetriever:
    """
    Main RAG class:
    - Handles Q&A persistence
    - Vector DB search
    - ChatGPT fallback if no context
    """

    def __init__(self, embedding_model="text-embedding-3-small", llm_model="gpt-4o-mini"):
        self.emb = Embeddings(model=embedding_model)
        self.vector_store = VectorStore()
        self.gen = Generator(model=llm_model)
        self.cache = SimpleCache(ttl_seconds=Config.CACHE_TTL_SECONDS)

        self.qa_dir = Config.QA_STORE_DIR
        os.makedirs(self.qa_dir, exist_ok=True)
        log_info("retriever_init", embedding_model=embedding_model, llm_model=llm_model)

    # ---------------- Internal helpers ----------------
    def _qa_path(self, qa_id: str) -> str:
        return os.path.join(self.qa_dir, f"{qa_id}.json")

    def _save_qa_file(self, qa_id: str, query: str, answer: str):
        path = self._qa_path(qa_id)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"id": qa_id, "query": query, "answer": answer}, f, ensure_ascii=False, indent=2)
        log_info("qa_saved", file=path)

    def _load_all_qas(self) -> List[Dict]:
        files = [f for f in os.listdir(self.qa_dir) if f.endswith(".json")]
        items = []
        for f in files:
            try:
                with open(os.path.join(self.qa_dir, f), "r", encoding="utf-8") as fh:
                    items.append(json.load(fh))
            except Exception:
                pass
        items.sort(key=lambda x: x.get("id", ""))
        return items

    # ---------------- CRUD for QA ----------------
    def list_qa(self) -> List[Dict]:
        return self._load_all_qas()

    def search_qa(self, query: str, top_k: int = 10) -> List[Dict]:
        qvec = self.emb.embed(query)
        hits = self.vector_store.search(qvec, top_k=top_k)
        out = []
        for h in hits:
            meta = h.get("meta") or {}
            if meta.get("type") == "qa":
                out.append({
                    "id": meta.get("qa_id", ""),
                    "query": meta.get("query", ""),
                    "answer": h["text"],
                })
        return out

    def delete_qa(self, qa_id: str):
        path = self._qa_path(qa_id)
        if os.path.exists(path):
            os.remove(path)
        log_info("qa_deleted", id=qa_id)

    def update_qa(self, qa_id: str, new_query: Optional[str], new_answer: Optional[str]):
        items = {i["id"]: i for i in self._load_all_qas()}
        if qa_id not in items:
            raise ValueError("QA not found")

        item = items[qa_id]
        if new_query: item["query"] = new_query
        if new_answer: item["answer"] = new_answer

        self._save_qa_file(qa_id, item["query"], item["answer"])

        text = f"Q: {item['query']}\nA: {item['answer']}"
        vec = self.emb.embed(text)
        meta = {"type": "qa", "qa_id": qa_id, "query": item["query"]}
        self.vector_store.add([vec], [item["answer"]], metadatas=[meta], ids=[qa_id])
        return item

    def export_qa(self):
        return self._load_all_qas()

    def import_qa(self, items: List[Dict]):
        for it in items:
            qa_id = it.get("id") or str(uuid.uuid4())
            query = it.get("query", "")
            answer = it.get("answer", "")
            self._save_qa_file(qa_id, query, answer)
            text = f"Q: {query}\nA: {answer}"
            vec = self.emb.embed(text)
            meta = {"type": "qa", "qa_id": qa_id, "query": query}
            self.vector_store.add([vec], [answer], metadatas=[meta], ids=[qa_id])

    # ---------------- Core Ask ----------------
    def ask(self, query: str, top_k: int = 3):
        cached = self.cache.get(query)
        if cached:
            log_info("cache_hit", query=query)
            return cached

        qvec = self.emb.embed(query)
        results = self.vector_store.search(qvec, top_k=top_k)
        context = "\n\n".join([r["text"] for r in results]) if results else ""

        answer = self.gen.generate(query, context)
        sources = [r["text"] for r in results]

        # if no good answer, fallback to ChatGPT fresh response
        if "i don't know" in answer.lower() or not results:
            fresh = self.gen.generate(query, "")
            answer = fresh
            qa_id = str(uuid.uuid4())
            self._save_qa_file(qa_id, query, fresh)
            text = f"Q: {query}\nA: {fresh}"
            vec = self.emb.embed(text)
            meta = {"type": "qa", "qa_id": qa_id, "query": query}
            self.vector_store.add([vec], [fresh], metadatas=[meta], ids=[qa_id])
            sources.append("New answer saved to corpus")

        self.cache.set(query, (answer, sources))
        log_info("retriever_done", query=query, sources_count=len(sources))
        return answer, sources

    # ---------------- Live config update ----------------
    def apply_config(self, cfg) -> Dict:
        applied = {}
        if cfg.embedding_model:
            self.emb = Embeddings(model=cfg.embedding_model)
            applied["embedding_model"] = cfg.embedding_model
        if cfg.llm_model:
            self.gen = Generator(model=cfg.llm_model)
            applied["llm_model"] = cfg.llm_model
        if cfg.chunk_size:
            applied["chunk_size"] = cfg.chunk_size
        if cfg.chunk_overlap:
            applied["chunk_overlap"] = cfg.chunk_overlap
        return applied
