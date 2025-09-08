import os
from fastapi import APIRouter, HTTPException, Header, UploadFile, File, Query
from pydantic import BaseModel
from typing import List, Optional
from ..rag.retriever import RAGRetriever
from ..rag.ingest import CorpusIngestor
from ..utils.logger import log_info, log_error
from ..utils.config import Config
from .auth import _check_api_key

router = APIRouter()

# init retriever + ingestor
retriever = RAGRetriever(
    embedding_model=Config.EMBEDDING_MODEL,
    llm_model=Config.LLM_MODEL,
)
ingestor = CorpusIngestor(
    vector_store=retriever.vector_store,
    chunk_size=Config.CHUNK_SIZE,
    overlap=Config.CHUNK_OVERLAP,
    docs_path=Config.DOCS_PATH,
)

# Schemas
class QueryRequest(BaseModel):
    query: str
    top_k: int = 3

class QueryResponse(BaseModel):
    answer: str
    sources: List[str]

class IngestResponse(BaseModel):
    status: str
    chunks_indexed: int

class QAItem(BaseModel):
    id: str
    query: str
    answer: str

class QAUpdate(BaseModel):
    query: Optional[str] = None
    answer: Optional[str] = None

# Endpoints
@router.post("/ask", response_model=QueryResponse)
async def ask(req: QueryRequest, x_api_key: Optional[str] = Header(default=None)):
    _check_api_key(x_api_key)
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query must not be empty")
    try:
        log_info("ask_called", query=req.query)
        answer, sources = retriever.ask(req.query, top_k=req.top_k)
        return QueryResponse(answer=answer, sources=sources)
    except Exception as e:
        log_error("ask_failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Ask failed: {e}")

@router.post("/ingest", response_model=IngestResponse)
async def ingest(x_api_key: Optional[str] = Header(default=None)):
    _check_api_key(x_api_key)
    try:
        chunks = ingestor.ingest_corpus()
        return IngestResponse(status="ok", chunks_indexed=chunks)
    except Exception as e:
        log_error("ingest_failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Ingest failed: {e}")

@router.post("/upload")
async def upload(files: List[UploadFile] = File(...), x_api_key: Optional[str] = Header(default=None)):
    _check_api_key(x_api_key)
    saved = 0
    os.makedirs(Config.DOCS_PATH, exist_ok=True)
    for f in files:
        dest = os.path.join(Config.DOCS_PATH, f.filename)
        with open(dest, "wb") as out:
            out.write(await f.read())
        saved += 1
    chunks = ingestor.ingest_corpus()
    return {"saved_files": saved, "chunks_indexed": chunks}

@router.get("/qa", response_model=List[QAItem])
async def list_qas(skip: int = 0, limit: int = 50, x_api_key: Optional[str] = Header(default=None)):
    _check_api_key(x_api_key)
    return retriever.list_qa()[skip: skip+limit]

@router.get("/qa/search", response_model=List[QAItem])
async def search_qas(query: str = Query(..., min_length=1), top_k: int = 10, x_api_key: Optional[str] = Header(default=None)):
    _check_api_key(x_api_key)
    return retriever.search_qa(query, top_k=top_k)

@router.put("/qa/{qa_id}", response_model=QAItem)
async def update_qa(qa_id: str, patch: QAUpdate, x_api_key: Optional[str] = Header(default=None)):
    _check_api_key(x_api_key)
    return retriever.update_qa(qa_id, patch.query, patch.answer)

@router.delete("/qa/{qa_id}")
async def delete_qa(qa_id: str, x_api_key: Optional[str] = Header(default=None)):
    _check_api_key(x_api_key)
    retriever.delete_qa(qa_id)
    return {"status": "deleted", "id": qa_id}

@router.post("/qa/export")
async def export_qa(x_api_key: Optional[str] = Header(default=None)):
    _check_api_key(x_api_key)
    return retriever.export_qa()

@router.post("/qa/import")
async def import_qa(items: List[QAItem], x_api_key: Optional[str] = Header(default=None)):
    _check_api_key(x_api_key)
    retriever.import_qa([i.dict() for i in items])
    return {"status": "ok", "imported": len(items)}

@router.get("/metrics")
async def metrics():
    return {
        "qa_count": len(retriever.list_qa()),
        "collection": retriever.vector_store.collection_name,
        "model_embed": retriever.emb.model,
        "model_llm": retriever.gen.model,
    }
