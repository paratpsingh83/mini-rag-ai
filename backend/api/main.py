# backend/main.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import os, datetime
import openai

from .routes import router
from ..utils.monitoring import init_monitoring
from ..utils.logger import log_info
from ..utils.config import Config
from ..rag.retriever import RAGRetriever
from ..rag.ingest import CorpusIngestor

openai.api_key = Config.OPENAI_API_KEY

app = FastAPI(
    title=Config.API_TITLE,
    description=Config.API_DESC,
    version=Config.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in prod restrict
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(router)

# Monitoring
init_monitoring()


@app.get("/")
async def root():
    return {
        "message": "🚀 Mini RAG Assistant is running!",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
async def health():
    return {"status": "ok", "service": "backend", "version": Config.API_VERSION}


@app.post("/ask")
async def ask(request: Request):
    """
    Query flow:
    1. Try retriever from vector DB
    2. If weak → fallback to ChatGPT
    3. Save Q/A → file in qa_store
    4. Re-ingest that file into vector DB
    """
    body = await request.json()
    query = body.get("query", "")
    top_k = body.get("top_k", 3)

    retriever = RAGRetriever(Config.EMBEDDING_MODEL, Config.LLM_MODEL)
    results = retriever.search(query, top_k=top_k)

    if results and results[0]["score"] >= Config.DISTANCE_FALLBACK_THRESHOLD:
        log_info("ask_retriever", query=query, answer=results[0]["text"])
        return {"answer": results[0]["text"], "source": "retriever"}

    # fallback to ChatGPT
    log_info("ask_fallback", query=query)
    completion = openai.ChatCompletion.create(
        model=Config.LLM_MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": query},
        ],
        max_tokens=300,
    )
    answer = completion["choices"][0]["message"]["content"]

    # Save Q/A into qa_store
    os.makedirs(Config.QA_STORE_DIR, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(Config.QA_STORE_DIR, f"qa_{timestamp}.txt")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(f"Q: {query}\nA: {answer}\n")

    # Re-ingest file into vector DB
    ingestor = CorpusIngestor(
        vector_store=retriever.vector_store,
        chunk_size=Config.CHUNK_SIZE,
        overlap=Config.CHUNK_OVERLAP,
        docs_path=Config.QA_STORE_DIR,
    )
    ingestor.ingest_file(file_path)

    log_info("ask_fallback_answer", query=query, answer=answer, file=file_path)
    return {"answer": answer, "source": "chatgpt"}


@app.on_event("startup")
async def on_startup():
    """Auto-ingest docs on boot"""
    log_info("backend_startup", version=Config.API_VERSION)
    if Config.AUTO_INGEST_ON_STARTUP:
        retriever = RAGRetriever(Config.EMBEDDING_MODEL, Config.LLM_MODEL)
        ingestor = CorpusIngestor(
            vector_store=retriever.vector_store,
            chunk_size=Config.CHUNK_SIZE,
            overlap=Config.CHUNK_OVERLAP,
            docs_path=Config.DOCS_PATH,
        )
        chunks = ingestor.ingest_corpus()
        log_info("auto_ingest_complete", count=chunks, path=Config.DOCS_PATH)
