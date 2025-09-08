from .retriever import RAGRetriever
from .ingest import CorpusIngestor
from ..utils.logger import log_info

class RAGPipeline:
    """
    Simple helper class that wires retriever + ingestor together.
    Useful for running ingestion + querying in one place.
    """

    def __init__(self):
        self.retriever = RAGRetriever()
        self.ingestor = CorpusIngestor(vector_store=self.retriever.vector_store)
        log_info("pipeline_init")

    def ingest_corpus(self) -> int:
        """Ingest documents from corpus folder into vector store."""
        count = self.ingestor.ingest_corpus()
        log_info("pipeline_ingest_done", chunks=count)
        return count

    def query(self, q: str, top_k: int = 3):
        """Query retriever with optional top_k."""
        answer, sources = self.retriever.ask(q, top_k=top_k)
        log_info("pipeline_query", query=q, sources=len(sources))
        return {"answer": answer, "sources": sources}
