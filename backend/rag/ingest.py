# backend/rag/ingest.py
import os, glob
from typing import List
from pypdf import PdfReader
from docx import Document
from ..utils.logger import log_info
from .embeddings import Embeddings
from .vector_store import VectorStore

class CorpusIngestor:
    """
    Reads files from corpus folder, chunks them, embeds, and stores in vector DB.
    Supports: .pdf, .txt, .md, .docx
    """

    def __init__(self, vector_store: VectorStore, chunk_size: int = 700, overlap: int = 120, docs_path: str = "docs/corpus"):
        self.vector_store = vector_store
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.docs_path = docs_path
        self.emb = Embeddings()

    def _read_file(self, path: str) -> str:
        """Read text from supported file formats."""
        if path.lower().endswith(".pdf"):
            reader = PdfReader(path)
            return "\n".join([page.extract_text() or "" for page in reader.pages])
        elif path.lower().endswith(".docx"):
            doc = Document(path)
            return "\n".join([p.text for p in doc.paragraphs])
        elif path.lower().endswith((".txt", ".md")):
            with open(path, "r", encoding="utf-8", errors="ignore") as fh:
                return fh.read()
        else:
            raise ValueError(f"Unsupported file type: {path}")

    def _chunk_text(self, text: str) -> List[str]:
        """Split long text into overlapping chunks."""
        chunks = []
        n = len(text)
        i = 0
        while i < n:
            j = min(i + self.chunk_size, n)
            chunk = text[i:j]
            chunks.append(chunk)
            if j == n:
                break
            i = j - self.overlap if j - self.overlap > i else j
        return chunks

    def ingest_corpus(self) -> int:
        """Process entire corpus folder and add chunks to vector DB."""
        filepaths = glob.glob(os.path.join(self.docs_path, "*"))
        if not filepaths:
            log_info("ingest_no_files", path=self.docs_path)
            return 0

        all_chunks, metadatas = [], []
        for p in filepaths:
            try:
                txt = self._read_file(p)
                chunks = self._chunk_text(txt)
                for c in chunks:
                    all_chunks.append(c)
                    metadatas.append({"source_file": os.path.basename(p), "type": "doc"})
                log_info("ingest_file", file=p, chunks=len(chunks))
            except Exception as e:
                log_info("ingest_error", file=p, error=str(e))

        if not all_chunks:
            return 0

        vectors = [self.emb.embed(c) for c in all_chunks]
        self.vector_store.add(vectors, all_chunks, metadatas=metadatas)
        return len(all_chunks)

    def ingest_file(self, path: str) -> int:
        """Ingest a single new file (e.g., ChatGPT fallback Q/A)."""
        try:
            txt = self._read_file(path)
            chunks = self._chunk_text(txt)
            if not chunks:
                return 0

            vectors = [self.emb.embed(c) for c in chunks]
            metadatas = [{"source_file": os.path.basename(path), "type": "qa"}] * len(chunks)

            self.vector_store.add(vectors, chunks, metadatas=metadatas)
            log_info("ingest_file", file=path, chunks=len(chunks))
            return len(chunks)
        except Exception as e:
            log_info("ingest_error", file=path, error=str(e))
            return 0
