Put your seed documents here (TXT or PDF).
Then call POST /ingest to index them.

# Gen AI Evaluation Project: **Build a Mini RAG-Powered Assistant**

## 📌 Objective

Design and implement a **Retrieval-Augmented Generation (RAG)** assistant that can answer questions based on a **custom document corpus**. The assistant integrates **Large Language Models (LLMs)** with **vector search** to provide contextual, accurate, and explainable answers.

This project demonstrates understanding of:

- **Gen AI fundamentals** (LLMs, embeddings, retrieval pipelines).
- **Cloud deployment best practices**.
- **Integration logic** for real-world applications.

---

## 🚀 Project Requirements & Implementation

### 1️⃣ Corpus Preparation

- Selected **50 dummy documents** (mix of `.md` and `.txt` files).
- Preprocessed documents with:
  - **Cleaning** (removing extra spaces, hidden characters).
  - **Chunking** (split into smaller sections for efficient retrieval).
- Stored inside:
  ```bash
  backend/docs/corpus/
  ```

### 2️⃣ Embedding & Vector Store

- **Embedding model**: `text-embedding-3-small` (OpenAI).
- **Vector database**: `ChromaDB` (local persistent store).
- Vector storage path:
  ```bash
  data/chroma_db/
  ```
- Features:
  - Fast similarity search (cosine similarity).
  - Auto-ingestion of new documents.

### 3️⃣ Query Handling

- **User query** received via `/ask` endpoint (REST API).
- Pipeline:

  1. Convert query → embedding.
  2. Perform similarity search in vector DB.
  3. Retrieve top relevant chunks.
  4. Pass context + query → **LLM (`gpt-4o-mini`)**.
  5. Generate final structured response.

- Example:
  ```json
  POST http://127.0.0.1:8000/ask
  {
    "query": "What is in doc_30.txt"
  }
  ```

### 4️⃣ Cloud Deployment

- Preferred: **Azure App Service** or **Azure Container Apps**.
- Containerized with **Docker** for portability.
- GitHub Actions for **CI/CD pipeline**.

### 5️⃣ Documentation

- Detailed **README.md** (this file).
- Auto-generated **Swagger UI** docs at:
  ```
  http://127.0.0.1:8000/docs
  ```
- Alternative API docs (ReDoc):
  ```
  http://127.0.0.1:8000/redoc
  ```

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User Query] --> B[FastAPI Backend]
    B --> C[Embedding Model]
    B --> D[Vector DB - Chroma]
    D --> E[Relevant Chunks]
    C --> F[LLM - gpt-4o-mini]
    E --> F
    F --> G[Final Answer + Sources]
```

---

## ⚡ Tech Stack

- **Backend**: Python, FastAPI, Uvicorn
- **Embeddings**: OpenAI `text-embedding-3-small`
- **Vector Store**: ChromaDB (local persistent storage)
- **LLM**: OpenAI `gpt-4o-mini`
- **Frontend (Optional)**: Basic Node.js / React app (future scope)
- **Deployment**: Azure / Docker
- **Version Control**: GitHub

---

## 🔑 API Endpoints

### 1. Health Check

```http
GET /health
```

**Response**:

```json
{ "status": "ok", "version": "1.1.0" }
```

### 2. Ask Query

```http
POST /ask
```

**Request**:

```json
{ "query": "What is in doc_49.txt" }
```

**Response**:

```json
{
  "answer": "This is dummy text file number 49.",
  "sources": ["doc_49.txt"]
}
```

### 3. Swagger & ReDoc

- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 🛠️ Setup Instructions

### 1. Clone Repository

```bash
git clone https://github.com/your-repo/mini-rag-assistant.git
cd mini-rag-assistant
```

### 2. Create Virtual Environment

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate # Windows
source venv/bin/activate  # Linux/Mac
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Server

```bash
python -m uvicorn backend.api.main:app --reload --host 127.0.0.1 --port 8000
```

### 5. Access APIs

- Swagger: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

---

## 📊 Challenges & Solutions

### 1. **Vector DB Lock Issue**

- ❌ Problem: `chroma_db` files were locked while server was running.
- ✅ Solution: Stop FastAPI server → delete `data/chroma_db` → restart server.

### 2. **Duplicate Data Ingestion**

- ❌ Problem: Corpus files were ingested multiple times.
- ✅ Solution: Added **auto-ingestion check** + manual DB cleanup before each run.

### 3. **File Update Not Reflected**

- ❌ Problem: Updating corpus files didn’t reflect in responses (due to cache).
- ✅ Solution: Added **manual re-ingestion endpoint** (future scope) + restart workflow.

### 4. **Dependency Errors**

- ❌ Problem: Missing libraries like `python-docx`, `pypdf`.
- ✅ Solution: Updated `requirements.txt` and reinstalled in virtual environment.

---

## 📖 Learnings

- Understood **RAG pipeline** end-to-end (documents → embeddings → retrieval → LLM response).
- Learned challenges of **persistent vector DBs** (locks, cleanup).
- Improved **FastAPI skills** with Swagger, modular routing, and logging.
- Hands-on with **cloud deployment** strategies.

---

## 🎯 Future Enhancements

- Add **frontend UI** (React or Streamlit).
- Implement **re-ingestion endpoint** to refresh vector DB without restart.
- Add support for **multi-format docs** (PDF, DOCX, HTML).
- Deploy with **Docker + Azure App Service** for production readiness.

---

## 👨‍💻 Author

**Pratap Singh**

📧 Email: pratapsingh839399@gmail.com
