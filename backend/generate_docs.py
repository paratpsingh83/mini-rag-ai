import os
from pathlib import Path

# Corpus directory
corpus_dir = Path("docs/corpus")
corpus_dir.mkdir(parents=True, exist_ok=True)

topics = [
    "Artificial Intelligence", "Machine Learning", "Deep Learning", "Cloud Computing",
    "Azure Cloud", "AWS", "Google Cloud", "Kubernetes", "Docker", "DevOps",
    "Microservices", "Spring Boot", "Banking Systems", "Healthcare IT", "Cybersecurity",
    "Data Science", "Big Data", "ETL Pipelines", "APIs", "GraphQL",
    "Python Development", "Java Programming", "C# .NET", "Frontend Development", "ReactJS",
    "Node.js", "Express.js", "FastAPI", "Databases", "SQL vs NoSQL",
    "PostgreSQL", "MongoDB", "Redis", "Message Queues", "Kafka",
    "System Design", "Architecture Patterns", "CQRS", "Event Sourcing", "Design Patterns",
    "Testing", "Unit Tests", "Integration Tests", "CI/CD", "GitHub Actions",
    "Agile Methodology", "Scrum", "Kanban", "Project Management", "Software Engineering Best Practices"
]

for i in range(1, 51):
    topic = topics[i-1]
    content = f"""# {topic}
This is a dummy document about {topic}.
It is part of the Mini RAG Assistant corpus.
The goal is to test ingestion and retrieval using FAISS and OpenAI embeddings.

Key points:
- {topic} is important in modern software engineering.
- This document is auto-generated for testing purposes.
- Document number: {i}.
"""
    ext = ".txt" if i % 2 == 0 else ".md"
    file_path = corpus_dir / f"doc_{i}{ext}"
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

print("✅ 50 dummy docs generated in docs/corpus/")
