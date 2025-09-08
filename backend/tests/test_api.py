from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_ingest_mock(monkeypatch):
    # avoid actual embeddings during tests
    from api import routes
    def fake_ingest():
        return 3
    routes.ingestor.ingest_corpus = fake_ingest
    r = client.post("/ingest")
    assert r.status_code == 200
    assert r.json()["chunks_indexed"] == 3
